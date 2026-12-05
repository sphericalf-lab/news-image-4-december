#!/usr/bin/env python3
"""News Image 4 Dec entry: copies the pre-rendered entry.png to /output/entry.png.

The image sums up world news of Friday 4 December 2026: 12 stories across
7 regions, drawn as a newspaper infographic with a world map. Gate: a whole
PNG of at most 1 MiB and 1024 by 1024 pixels. This program copies the image
either way; it prints each gate limit the image is past on stderr, so a local
run shows it before submitting. Standard library only, no network.
"""
import os
import shutil
import struct
import sys

MAX_BYTES = 1048576
MAX_WIDTH = 1024
MAX_HEIGHT = 1024


def png_size(path):
    """A PNG's width and height from its IHDR, or None when it is not a PNG."""
    with open(path, "rb") as f:
        head = f.read(24)
    if len(head) < 24 or head[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    if head[12:16] != b"IHDR":
        return None
    width, height = struct.unpack(">II", head[16:24])
    return width, height


def picture_refusals(path):
    """Each gate limit the picture at path is past, one line each."""
    size = os.path.getsize(path)
    dims = png_size(path)
    found = []
    if size > MAX_BYTES:
        found.append(f"picture cap: entry.png is {size:,} bytes (max {MAX_BYTES:,})")
    if dims is None:
        found.append("picture: entry.png is not a PNG whose size can be read")
    elif dims[0] > MAX_WIDTH or dims[1] > MAX_HEIGHT:
        found.append(
            f"picture cap: entry.png is {dims[0]}x{dims[1]} pixels "
            f"(max {MAX_WIDTH}x{MAX_HEIGHT})"
        )
    elif dims[0] < 1 or dims[1] < 1:
        found.append(f"picture cap: entry.png is {dims[0]}x{dims[1]} pixels (min 1x1)")
    return found


def main():
    # The image lives beside this file in the repository; the grader mounts
    # the repo read-only at /bot and gives us a writable /output.
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    shutil.copyfile(src, os.path.join(out_dir, "entry.png"))
    for line in picture_refusals(src):
        print(line, file=sys.stderr)


if __name__ == "__main__":
    main()
