#!/usr/bin/env python3
"""Copy entry.png into $MAKEFUN_OUTPUT_DIR and verify it byte-for-byte.

Reads no clock, uses no network and no randomness. Exits non-zero if
the copy's sha256 does not match the source.
"""

import hashlib
import os
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE / "entry.png"

CHUNK_SIZE = 65536


def digest_file(path):
    """Hex sha256 digest of a file's bytes, read in fixed-size chunks."""
    hasher = hashlib.sha256()
    with path.open("rb") as handle:
        while True:
            chunk = handle.read(CHUNK_SIZE)
            if not chunk:
                break
            hasher.update(chunk)
    return hasher.hexdigest()


def copy_entry(out_dir):
    """Copy entry.png into out_dir, creating it first; return the dest path."""
    out_dir.mkdir(parents=True, exist_ok=True)
    dest = out_dir / "entry.png"
    shutil.copyfile(SRC, dest)
    return dest


def verify_copy(dest):
    """Compare sha256 of source and copy; return (ok, src_hash, dst_hash)."""
    src_hash = digest_file(SRC)
    dst_hash = digest_file(dest)
    return src_hash == dst_hash, src_hash, dst_hash


def main():
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    dest = copy_entry(out_dir)
    ok, src_hash, dst_hash = verify_copy(dest)
    if not ok:
        print("MISMATCH: %s != %s" % (src_hash, dst_hash), file=sys.stderr)
        return 1
    print("OK: entry.png copied to %s (sha256 %s)" % (dest, dst_hash))
    return 0


if __name__ == "__main__":
    sys.exit(main())
