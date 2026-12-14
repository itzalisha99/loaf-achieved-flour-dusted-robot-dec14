#!/usr/bin/env python3
"""Loaf Achieved: a flour-dusted robot's first sourdough.

Writes the single judged picture to /output/entry.png. The picture is a
pre-rendered 1024x1024 PNG shipped in assets/; this program validates it
against the bounty gate (whole PNG, at most 1024x1024, at most 1 MiB)
using only the standard library, then copies it out byte for byte, so
every run produces identical output.
"""

import hashlib
import os
import struct
import sys

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1_048_576
MAX_DIMENSION = 1024


def png_dimensions(data):
    """Return (width, height) from the IHDR chunk, or raise ValueError."""
    if len(data) < 33 or not data.startswith(PNG_SIGNATURE):
        raise ValueError("asset is not a PNG file")
    ihdr_length = struct.unpack(">I", data[8:12])[0]
    if data[12:16] != b"IHDR" or ihdr_length != 13:
        raise ValueError("asset PNG has no valid IHDR chunk")
    width, height = struct.unpack(">II", data[16:24])
    if b"IEND" not in data[-16:]:
        raise ValueError("asset PNG is truncated (no IEND chunk)")
    return width, height


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "assets", "entry.png")
    with open(source, "rb") as handle:
        data = handle.read()

    if len(data) > MAX_BYTES:
        raise ValueError(f"entry.png is {len(data)} bytes, over the 1 MiB gate")
    width, height = png_dimensions(data)
    if width > MAX_DIMENSION or height > MAX_DIMENSION:
        raise ValueError(f"entry.png is {width}x{height}, over the 1024 gate")

    destination = os.environ.get("OUTPUT_PATH", "/output/entry.png")
    parent = os.path.dirname(destination)
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(destination, "wb") as handle:
        handle.write(data)
    os.chmod(destination, 0o644)

    # Read the copy back and prove it is byte-identical to the asset, so a
    # short write can never hand the judge a damaged picture.
    with open(destination, "rb") as handle:
        written = handle.read()
    if hashlib.sha256(written).digest() != hashlib.sha256(data).digest():
        raise ValueError("written entry.png does not match the asset bytes")
    print(f"wrote {destination}: {width}x{height} PNG, {len(data)} bytes")
    print(f"sha256 {hashlib.sha256(data).hexdigest()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
