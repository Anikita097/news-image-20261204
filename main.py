#!/usr/bin/env python3
"""news-image-20261204 entrypoint.

Ships the finished front page (entry.png, built by build_frontpage.py)
to the grader's output directory. The gate is at most 1 MiB and at most
1024x1024 pixels; the program checks both before copying, then checks
the copy byte for byte so the two grading runs see identical bytes.
Standard library only: the image size is read from the PNG IHDR bytes,
never through Pillow, because the grader installs nothing.
"""

import shutil
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "entry.png"

BYTE_LIMIT = 1_048_576
SIDE_LIMIT = 1024

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def png_dimensions(data):
    """Read width/height from a PNG's IHDR chunk (stdlib only).

    The grader runs with the standard library alone, so no Pillow here:
    bytes 16..24 of a PNG are the IHDR width and height, big-endian.
    """
    if len(data) < 24 or data[:8] != PNG_SIGNATURE:
        raise SystemExit("entry.png is not a PNG file")
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def check_gate():
    """Fail loudly if the front page breaks the size gate."""
    data = SOURCE.read_bytes()
    size = len(data)
    if size > BYTE_LIMIT:
        raise SystemExit("entry.png is %d bytes, over the %d byte gate"
                         % (size, BYTE_LIMIT))
    width, height = png_dimensions(data)
    if width > SIDE_LIMIT or height > SIDE_LIMIT:
        raise SystemExit("entry.png is %dx%d, over the %dx%d gate"
                         % (width, height, SIDE_LIMIT, SIDE_LIMIT))
    return size


def copy_entry():
    """Copy entry.png to the output directory and verify the copy."""
    out_dir = Path(__import__("os").environ.get("MAKEFUN_OUTPUT_DIR",
                                                "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    dest = out_dir / "entry.png"
    shutil.copyfile(SOURCE, dest)
    dest.chmod(0o644)
    if dest.read_bytes() != SOURCE.read_bytes():
        raise SystemExit("copied entry.png differs from the original")
    return dest


def main():
    size = check_gate()
    dest = copy_entry()
    print("wrote %s (%d bytes)" % (dest, size))
    return 0


if __name__ == "__main__":
    sys.exit(main())
