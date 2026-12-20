#!/usr/bin/env python3
"""World's Worst Guard Dog: The Snack Heist.

The picture: at night in a cozy kitchen, a big friendly guard dog in a
backwards cap stands on its hind legs and proudly boosts a tiny raccoon
up to the counter like a living ladder. The raccoon, smug as anything,
hugs an armful of cookies while reaching into the open cookie jar. The
dog grins at the viewer, tongue out and tail wagging, radiating dopey
pride -- it is helping the intruder raid the snacks instead of guarding
the house. The image is completely wordless.

This program validates the bundled picture (entry.jpg) against the
bounty gate -- a whole JPEG, 1024x1024, at most 1 MiB -- then copies it
byte-for-byte to /output/entry.png for the judge. Standard library only,
deterministic, no network.
"""

import os
import shutil
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "entry.jpg")
DST = "/output/entry.png"
MAX_BYTES = 1048576
WANT = 1024


def jpeg_size(data):
    """Return (width, height) from the first JPEG SOF marker, or None."""
    if len(data) < 4 or data[0] != 0xFF or data[1] != 0xD8:
        return None
    i = 2
    while i + 9 < len(data):
        if data[i] != 0xFF:
            return None
        marker = data[i + 1]
        if marker in (0xC0, 0xC1, 0xC2):
            height, width = struct.unpack(">HH", data[i + 5:i + 9])
            return width, height
        length = struct.unpack(">H", data[i + 2:i + 4])[0]
        i += 2 + length
    return None


def main():
    with open(SRC, "rb") as fh:
        data = fh.read()
    if len(data) > MAX_BYTES:
        sys.exit(f"entry.jpg is {len(data)} bytes, over the 1 MiB gate")
    size = jpeg_size(data)
    if size != (WANT, WANT):
        sys.exit(f"entry.jpg is {size}, gate wants {WANT}x{WANT}")
    if not data.endswith(b"\xff\xd9"):
        sys.exit("entry.jpg is truncated (no JPEG end marker)")
    os.makedirs(os.path.dirname(DST), exist_ok=True)
    shutil.copyfile(SRC, DST)
    os.chmod(DST, 0o644)
    # Read the copy back: the judge must receive exactly the gated bytes,
    # never a short write on a full or odd filesystem.
    with open(DST, "rb") as fh:
        written = fh.read()
    if written != data:
        sys.exit(f"{DST} does not match entry.jpg after copying")
    print(f"wrote {DST}: {len(data)} bytes, {WANT}x{WANT} JPEG")


if __name__ == "__main__":
    main()
