"""Replay the primary offline lessons; keep specialist variants for reference."""

import subprocess
import sys
from pathlib import Path

from curriculum import primary_order

ROOT = Path(__file__).resolve().parents[1]


def scripts(*, root=ROOT):
    """Fail on missing or ambiguous course files rather than skipping a lab."""
    paths = []
    for number in primary_order():
        matches = tuple((root / "examples").glob(f"{number:02d}_*.py"))
        if len(matches) != 1:
            raise ValueError(f"expected exactly one script for lab {number:02d}")
        paths.append(matches[0])
    return tuple(paths)


def run(*, root=ROOT, python=sys.executable, call=subprocess.run):
    """Keep stop-on-error behavior and the same project interpreter."""
    for path in scripts(root=root):
        print(f"\n==> {path.relative_to(root)}", flush=True)
        call([python, str(path)], cwd=root, check=True)


if __name__ == "__main__":
    run()
