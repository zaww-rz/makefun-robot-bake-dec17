#!/usr/bin/env python3
"""Write the entry picture to /output/entry.png.

The bounty rules ask for one square 1024x1024 picture at
/output/entry.png, a whole PNG or JPEG of at most 1 MiB. The shipped
asset entry.jpg is that picture (JPEG bytes, 1024x1024); this program
copies it byte-for-byte to the output path, so two runs always produce
identical output.
"""

import os
import shutil
import sys


def output_path() -> str:
    # The grader sets MAKEFUN_OUTPUT_DIR=/output; fall back to /output.
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    return os.path.join(out_dir, "entry.png")


def main() -> int:
    here = os.path.dirname(os.path.abspath(__file__))
    asset = os.path.join(here, "entry.jpg")
    dest = output_path()
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    # Write fresh bytes (never copy file mode: the repo is read-only in
    # the grader sandbox, and a copied mode would make the output
    # read-only too).
    with open(asset, "rb") as src, open(dest, "wb") as dst:
        shutil.copyfileobj(src, dst)
    return 0


if __name__ == "__main__":
    sys.exit(main())
