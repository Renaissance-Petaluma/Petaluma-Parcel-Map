#!/usr/bin/env python3
"""Prepare the Parcel Atlas static deployment asset."""

import hashlib
import os
from pathlib import Path
import sys
import tempfile


ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "Assessor-parcel-map-2026-11-24.html"
PUBLIC = ROOT / "public"
INDEX = PUBLIC / "index.html"


def main():
    try:
        if not SOURCE.is_file():
            raise ValueError(f"Authoritative map is missing: {SOURCE}")
        if PUBLIC.is_symlink():
            raise ValueError(f"Deployment directory must not be a symlink: {PUBLIC}")
        PUBLIC.mkdir(exist_ok=True)
        unexpected = sorted(
            entry.name for entry in PUBLIC.iterdir()
            if entry != INDEX or entry.is_symlink() or not entry.is_file()
        )
        if unexpected:
            names = ", ".join(repr(name) for name in unexpected)
            raise ValueError(f"Unexpected entries in {PUBLIC}: {names}")

        data = SOURCE.read_bytes()
        # Stage outside public/ so the deployment directory contains only complete assets.
        with tempfile.TemporaryDirectory(prefix="parcel-assets-", dir=ROOT) as staging:
            staged_index = Path(staging) / INDEX.name
            staged_index.write_bytes(data)
            os.replace(staged_index, INDEX)

        print(f"Prepared {INDEX.relative_to(ROOT)} from {SOURCE.name}")
        print(f"Size: {len(data):,} bytes")
        print(f"SHA-256: {hashlib.sha256(data).hexdigest()}")
    except (OSError, ValueError) as error:
        print(f"Asset preparation failed: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
