#!/usr/bin/env python3
"""Entry for make.fun bounty "Sum up 3 December's world news in one image"
(news-image-20261203).

The image is a 1024x1024 newspaper front page built with Pillow at build
time (see tools/build_image.py) from headlines verified against live
reporting on 3 December 2026: Warren Buffett dies at 96; Russian strikes
kill 24 across Ukraine and damage the German embassy in Kyiv; Xi and Kim
draw closer; the US Senate passes the Epstein files bill; the US clears
military aid to Syria; Ford recalls 704,000 vehicles.

This program is deliberately stdlib-only: it copies the finished image the
repository holds to the output directory, byte for byte. No network, no
fonts and no third-party packages are needed at grading time, so the two
runs the harness performs always write identical bytes.

Output: <MAKEFUN_OUTPUT_DIR or /output>/entry.png (1024x1024 PNG, <1 MiB).
"""

import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "entry.png")


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, "entry.png")
    # Byte-for-byte copy: the two grading runs must produce identical output.
    shutil.copyfile(SOURCE, target)
    size = os.path.getsize(target)
    print("wrote", target, size, "bytes")
    if size > 1024 * 1024:
        print("error: entry.png exceeds the 1 MiB cap", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
