"""Check every Python source and grandfather only unchanged legacy violations."""

import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

BASELINE = "python-style-baseline.json"


def python_files(root):
    listed = subprocess.check_output(
        [
            "git",
            "ls-files",
            "--cached",
            "--others",
            "--exclude-standard",
            "-z",
            "--",
            "*.py",
        ],
        cwd=root,
    )
    return sorted(
        {
            Path(item.decode())
            for item in listed.split(b"\0")
            if item and (root / item.decode()).is_file()
        }
    )


def file_digest(path):
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def run_check(root, module, args, paths):
    result = subprocess.run(
        [sys.executable, "-m", module, *args, "--", *map(str, paths)],
        cwd=root,
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode not in (0, 1):
        raise ValueError(f"{module} did not finish: {result.stderr.strip()}")
    return result


def inspect(root, paths):
    # Tool diagnostics use physical paths, including macOS /private/var.
    root = root.resolve()
    problems = {}

    def flag(filename, tool, message):
        path = (root / filename).resolve().relative_to(root).as_posix()
        problems.setdefault(path, {}).setdefault(tool, []).append(message)

    config = str(root / "pyproject.toml")
    ruff = run_check(
        root, "ruff", ["check", "--config", config, "--output-format=json"], paths
    )
    diagnostics = json.loads(ruff.stdout)
    if (ruff.returncode == 1) != bool(diagnostics):
        raise ValueError(f"could not read Ruff's check result: {ruff.stderr.strip()}")
    for item in diagnostics:
        flag(
            item["filename"],
            "ruff",
            f'{item["location"]["row"]}: {item["code"]} {item["message"]}',
        )

    black = run_check(
        root, "black", ["--config", config, "--check", "--workers", "2"], paths
    )
    prefix = "would reformat "
    reformats = [
        line[len(prefix) :]
        for line in black.stderr.splitlines()
        if line.startswith(prefix)
    ]
    if (black.returncode == 1) != bool(reformats):
        raise ValueError(f"could not read Black's check result: {black.stderr.strip()}")
    for filename in reformats:
        flag(filename, "black", "would reformat")
    return problems


def report(root, problems, baseline, *, strict):
    allowed = 0
    blocked = 0
    for path, tools in sorted(problems.items()):
        entry = baseline.get(path)
        if (
            not strict
            and entry
            and tools.keys() <= set(entry["tools"])
            and file_digest(root / path) == entry["sha256"]
            and not any("invalid-syntax" in item for item in tools.get("ruff", []))
        ):
            allowed += 1
            continue
        blocked += 1
        for name, details in sorted(tools.items()):
            for detail in details:
                print(f"{path}: {name}: {detail}", file=sys.stderr)
    return allowed, blocked


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--strict", action="store_true", help="include legacy violations"
    )
    args = parser.parse_args()
    root = Path(__file__).resolve().parent
    paths = python_files(root)
    problems = inspect(root, paths)
    baseline = json.loads((root / BASELINE).read_text(encoding="utf-8"))
    allowed, blocked = report(root, problems, baseline, strict=args.strict)
    print(
        f"Ruff and Black checked {len(paths)} Python files: "
        f"{allowed} unchanged baseline files, {blocked} failing files."
    )
    return int(blocked > 0)


if __name__ == "__main__":
    sys.exit(main())
