"""Verify a locally built student ZIP against the manifest inside it."""

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path
from zipfile import BadZipFile, ZipFile

MANIFEST = "CONTENTS.sha256.json"
MAX_MANIFEST_BYTES = 256 * 1024


def unique_entries(pairs):
    items = {}
    for name, value in pairs:
        if name in items:
            raise ValueError(f"duplicate manifest entry: {name}")
        items[name] = value
    return items


def verify(path):
    """Check internal consistency without extracting anything; not authentication."""
    with ZipFile(path) as archive:
        names = archive.namelist()
        if len(names) != len(set(names)):
            raise ValueError("duplicate ZIP member names")
        if MANIFEST not in names or archive.getinfo(MANIFEST).file_size > MAX_MANIFEST_BYTES:
            raise ValueError("missing or oversized content manifest")
        manifest = json.loads(archive.read(MANIFEST), object_pairs_hook=unique_entries)
        if not isinstance(manifest, dict) or not manifest:
            raise ValueError("expected a nonempty member-to-digest mapping")
        payload = set(names) - {MANIFEST}
        if set(manifest) != payload:
            raise ValueError("manifest and ZIP member lists differ")
        for name, digest in manifest.items():
            if not isinstance(digest, str) or not re.fullmatch(r"[0-9a-f]{64}", digest):
                raise ValueError(f"invalid SHA-256 digest: {name}")
            with archive.open(name) as member:
                actual = hashlib.file_digest(member, "sha256").hexdigest()
            if actual != digest:
                raise ValueError(f"content digest mismatch: {name}")
        return len(payload)


def expected_digest(text):
    digest = text.lower()
    if not re.fullmatch(r"[0-9a-f]{64}", digest):
        raise argparse.ArgumentTypeError("expected 64 hexadecimal digits for SHA-256")
    return digest


def checked_archive_digest(handle, expected=None):
    """Measure an open binary archive and rewind it for manifest verification."""
    digest = hashlib.file_digest(handle, "sha256").hexdigest()
    if expected is not None and digest != expected:
        raise ValueError("ZIP SHA-256 does not match the expected digest")
    handle.seek(0)
    return digest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--expected-sha256", type=expected_digest,
                        help="compare with a ZIP digest obtained separately from a trusted record")
    args = parser.parse_args()
    try:
        with args.archive.open("rb") as handle:
            digest = checked_archive_digest(handle, args.expected_sha256)
            count = verify(handle)
    except (OSError, ValueError, BadZipFile, RuntimeError) as error:
        parser.exit(1, f"Verification failed: {error}\n")
    print(f"Verified internal manifest for {count} files (not a signature).")
    print(f"ZIP SHA-256: {digest}")
    if args.expected_sha256:
        print("ZIP matches the separately supplied digest.")


if __name__ == "__main__":
    main()
