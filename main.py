#!/usr/bin/env python3
"""Copy the bundled news infographic to the output directory.

The entry ships one pre-rendered image, entry.png, sitting next to this
script. Running the entry copies it to <output>/entry.png, where <output>
comes from the MAKEFUN_OUTPUT_DIR environment variable, or /output when
that variable is unset. The copy goes ahead even if the image breaks one
of the competition's gate limits; every broken limit is reported on
stderr instead.
"""

import os
import shutil
import struct
import sys

MAX_BYTES = 1_048_576
MAX_WIDTH = 1024
MAX_HEIGHT = 1024

SOURCE_NAME = "entry.png"
OUTPUT_NAME = "entry.png"


def png_dimensions(path):
    """Return (width, height) read from a PNG file's IHDR chunk."""
    with open(path, "rb") as handle:
        header = handle.read(33)
    if len(header) < 33 or header[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError(f"{path} is not a PNG file")
    if header[12:16] != b"IHDR":
        raise ValueError(f"{path} has no IHDR chunk where one was expected")
    width, height = struct.unpack(">II", header[16:24])
    return width, height


def check_gates(path):
    """Print every violated gate limit to stderr.

    Returns True when the image passes every limit, False otherwise.
    A failure here never stops the copy; it is only a report.
    """
    passed = True

    size = os.path.getsize(path)
    if size > MAX_BYTES:
        print(
            f"gate violated: {path} is {size} bytes, "
            f"over the {MAX_BYTES}-byte limit",
            file=sys.stderr,
        )
        passed = False

    try:
        width, height = png_dimensions(path)
    except (OSError, ValueError) as exc:
        print(
            f"gate violated: cannot read image dimensions from {path}: {exc}",
            file=sys.stderr,
        )
        return False
    if width > MAX_WIDTH:
        print(
            f"gate violated: image is {width} px wide, "
            f"over the {MAX_WIDTH} px limit",
            file=sys.stderr,
        )
        passed = False
    if height > MAX_HEIGHT:
        print(
            f"gate violated: image is {height} px tall, "
            f"over the {MAX_HEIGHT} px limit",
            file=sys.stderr,
        )
        passed = False

    return passed


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, SOURCE_NAME)

    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(output_dir, exist_ok=True)
    destination = os.path.join(output_dir, OUTPUT_NAME)

    check_gates(source)
    shutil.copyfile(source, destination)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
