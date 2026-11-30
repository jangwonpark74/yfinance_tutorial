"""Smoke-test a trusted, locally built student ZIP in a fresh runtime environment."""

import argparse
import csv
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import BadZipFile, ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from student_edition.verify import checked_archive_digest, expected_digest, verify  # noqa: E402

EXPECTED_SOURCE = "Original synthetic teaching data"
EXPECTED_SCENARIO = "classroom-v1"


def check_first_lab(csv_path):
    with csv_path.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    if len(rows) != 2 or any(
        row.get("Source mode") != EXPECTED_SOURCE or row.get("Scenario") != EXPECTED_SCENARIO
        for row in rows
    ):
        raise ValueError(f"{csv_path.name}: expected two original synthetic classroom rows")
    if float(rows[0]["Range USD"]) != 8:
        raise ValueError(f"{csv_path.name}: expected first-session range of $8 per share")


def smoke(archive, *, python=None, offline_install=False, expected_sha256=None):
    with TemporaryDirectory(prefix="student-zip-smoke-") as directory:
        root = Path(directory).resolve()
        with archive.open("rb") as handle:
            digest = checked_archive_digest(handle, expected_sha256)
            count = verify(handle)
            handle.seek(0)
            with ZipFile(handle) as payload:
                payload.extractall(root)
        env = os.environ.copy()
        for key in ("PYTHONPATH", "VIRTUAL_ENV", "UV_PROJECT", "UV_WORKING_DIRECTORY"):
            env.pop(key, None)
        env["UV_PROJECT_ENVIRONMENT"] = str(root / ".venv")

        def uv(*args):
            subprocess.run(["uv", *args], cwd=root, env=env, check=True, timeout=300)

        install = ["sync", "--locked", "--no-dev"]
        if offline_install:
            install.append("--offline")
        if python:
            env["UV_PYTHON"] = python
        uv(*install)
        uv("run", "--offline", "--no-sync", "python", "-c",
           "import platform; print(f'Runtime: {platform.system()}, Python {platform.python_version()}')")
        for name, extra in (("saved", ()), ("practice", ("--practice",))):
            csv_path = root / f"smoke-{name}.csv"
            uv("run", "--offline", "--no-sync", "python",
               "examples/01_first_bars.py", *extra, "--csv", csv_path.name)
            check_first_lab(csv_path)
    print(f"ZIP SHA-256: {digest}")
    print(f"Verified {count} files; saved and practice replays both passed ($8 first range).")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--python", help="Python version or interpreter for the extracted runtime")
    parser.add_argument("--offline-install", action="store_true",
                        help="require the locked runtime dependencies to be in uv's cache")
    parser.add_argument("--expected-sha256", type=expected_digest,
                        help="require the exact ZIP recorded separately for this candidate")
    args = parser.parse_args()
    try:
        smoke(args.archive, python=args.python, offline_install=args.offline_install,
              expected_sha256=args.expected_sha256)
    except (BadZipFile, OSError, ValueError, RuntimeError, KeyError, subprocess.SubprocessError) as error:
        parser.exit(1, f"Student ZIP smoke check failed: {error}\n")


if __name__ == "__main__":
    main()
