"""Copy the built front page to the grading output directory.

Reads entry.png from the directory this file lives in and writes it to
$MAKEFUN_OUTPUT_DIR/entry.png (default /output/entry.png). Pure standard
library, byte-for-byte copy, so two runs always produce identical output.
"""
import os
import shutil
from pathlib import Path


def main():
    here = Path(__file__).resolve().parent
    src = here / "entry.png"
    if not src.is_file():
        raise SystemExit("entry.png not found next to main.py")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    out = Path(out_dir) / "entry.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src, out)
    print("Wrote %s (%d bytes)" % (out, out.stat().st_size))


if __name__ == "__main__":
    main()
