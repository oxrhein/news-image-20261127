#!/usr/bin/env python3
"""Entry point for news-image-20261127.

Copies the pre-rendered image.png shipped in this repository to
$MAKEFUN_OUTPUT_DIR/entry.png, then reads the copy back and checks it is
byte-identical to the source. Standard library only: the grader's minimal
Python has no Pillow, so this file must never import it (and never import
build_image at run time).

It never writes into the repository folder (read-only on the grader) and
never deletes anything: the output directory is created if needed and
otherwise left alone.
"""
import os
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main():
    src = HERE / "image.png"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if out_dir:
        dest_dir = Path(out_dir)
    else:
        dest_dir = Path(os.environ.get("TMPDIR", "/tmp")) / "makefun-out"
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest = dest_dir / "entry.png"
    shutil.copyfile(src, dest)
    copied = dest.read_bytes()
    if copied != src.read_bytes():
        raise SystemExit("entry.png does not match image.png")
    # The gate refuses any file over 1 MiB, so fail loudly here instead
    # of shipping an entry the scorer would list as invalid.
    if len(copied) > 1048576:
        raise SystemExit("entry.png exceeds the 1 MiB gate limit")
    print(str(dest))


if __name__ == "__main__":
    main()
