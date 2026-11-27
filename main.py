#!/usr/bin/env python3
"""Copy the pre-rendered front page to the grader output directory.

Standard library only. It never writes into the repository and never
deletes the output directory: it only writes entry.png inside
$MAKEFUN_OUTPUT_DIR, reads it back, and fails hard unless the copy is
byte-identical to image.png and under the 1 MiB gate limit.
"""

import hashlib
import os
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "image.png"
MAX_BYTES = 1048576


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not out_dir:
        raise SystemExit("MAKEFUN_OUTPUT_DIR is not set")
    dest = Path(out_dir) / "entry.png"
    dest.parent.mkdir(parents=True, exist_ok=True)
    data = SOURCE.read_bytes()
    if len(data) > MAX_BYTES:
        raise SystemExit(
            f"image.png is {len(data)} bytes, over the 1 MiB limit")
    dest.write_bytes(data)
    back = dest.read_bytes()
    if back != data:
        raise SystemExit("read-back mismatch: entry.png differs from image.png")
    digest = hashlib.sha256(back).hexdigest()
    print(f"wrote {dest} ({len(data)} bytes, sha256 {digest}, "
          "verified byte-identical)")


if __name__ == "__main__":
    main()
