#!/usr/bin/env python3
"""news-image-20261204: sum up Friday 4 December 2026's world news in one image.

The entry is a newspaper front page composed from four editorial
illustrations drawn for the day's stories (see build_frontpage.py):
Iran vows to break the US naval blockade on its oil in the Strait of
Hormuz; a Russian strike hits a Kyiv shopping mall, killing four; Kim
Jong Un ends his state visit to China; Nvidia's Jensen Huang is grilled
by the US Senate over China chip-export rules. A ticker carries more
stories of the day. The finished image ships in this repository as
entry.png; this program copies it, byte for byte, to the output
directory, so both runs write identical bytes. Standard library only,
no network.
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "entry.png")

# The gate allows at most 1 MiB (1048576 bytes) and 1024x1024 pixels.
MAX_BYTES = 1048576
MAX_DIM = 1024


def main():
    size = os.path.getsize(SOURCE)
    if size > MAX_BYTES:
        print(f"entry.png is {size} bytes, over the {MAX_BYTES} byte gate limit",
              file=sys.stderr)
        return 1
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    dest = os.path.join(out_dir, "entry.png")
    shutil.copyfile(SOURCE, dest)
    os.chmod(dest, 0o644)
    size = os.path.getsize(dest)
    print(f"wrote {dest} ({size} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
