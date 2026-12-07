"""Check rebuilt historical guide text against the Git index."""

import re
import subprocess
import sys
from pathlib import Path

GUIDE_PATHS = (
    "index.html",
    "capabilities.html",
    "lessons/",
    "guides/",
    "docs/financial-lab-review.md",
)
# Matplotlib can emit different SVG bytes for equivalent charts on other CPUs.
# Keep the image tag, alt text and source type; ignore only the inline SVG payload.
SVG_PAYLOAD = re.compile(rb'(?<=src="data:image/svg\+xml;base64,)[A-Za-z0-9+/=]+(?=")')


def git(*args):
    return subprocess.run(["git", *args], check=True, stdout=subprocess.PIPE).stdout


def paths(*args):
    return [
        p.decode("utf-8")
        for p in git(*args, "-z", "--", *GUIDE_PATHS).split(b"\0")
        if p
    ]


def main():
    mismatched = set(paths("ls-files", "--others", "--exclude-standard"))
    for name in paths("diff", "--name-only"):
        path = Path(name)
        if path.suffix == ".html" and path.is_file():
            committed = git("show", f":{name}")
            if SVG_PAYLOAD.sub(b"", committed) == SVG_PAYLOAD.sub(
                b"", path.read_bytes()
            ):
                continue
        mismatched.add(name)
    if mismatched:
        print(
            "Generated guide text differs from the Git index. "
            "Rebuild with make guide and stage the listed files.",
            file=sys.stderr,
        )
        print(*sorted(mismatched), sep="\n", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
