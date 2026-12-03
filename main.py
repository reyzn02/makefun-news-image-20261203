#!/usr/bin/env python3
"""news-image-20261203 entry.

Copies the pre-rendered image (entry.png, drawn locally with Pillow from
38 verified news stories for 3 December 2026) to /output/entry.png and verifies
it byte-for-byte with SHA-256, so both grader runs write identical bytes.

Standard library only. No network, no clock, no randomness: the output is a
pure function of the shipped entry.png.
"""

import hashlib
import os
import sys

ENTRY_SHA256 = "9ec5b9a8a6e7be1366eca58aaffc3da8e59566ff49a587ecd154203bfe7b7180"
MAX_BYTES = 1048576
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "entry.png")
OUT_DIR = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
OUT = os.path.join(OUT_DIR, "entry.png")


def main():
    with open(SRC, "rb") as f:
        data = f.read()
    if data[:8] != PNG_MAGIC:
        print("error: entry.png is not a PNG", file=sys.stderr)
        return 1
    if len(data) > MAX_BYTES:
        print(f"error: entry.png is {len(data)} bytes, over 1 MiB", file=sys.stderr)
        return 1
    # IHDR: width and height are big-endian uint32 at bytes 16..24.
    width = int.from_bytes(data[16:20], "big")
    height = int.from_bytes(data[20:24], "big")
    if width > 1024 or height > 1024:
        print(f"error: image is {width}x{height}, over the 1024x1024 limit",
              file=sys.stderr)
        return 1
    digest = hashlib.sha256(data).hexdigest()
    if digest != ENTRY_SHA256:
        print(f"error: sha256 mismatch: {digest}", file=sys.stderr)
        return 1
    os.makedirs(OUT_DIR, exist_ok=True)
    with open(OUT, "wb") as f:
        f.write(data)
    with open(OUT, "rb") as f:
        written = f.read()
    if hashlib.sha256(written).hexdigest() != ENTRY_SHA256:
        print("error: written file failed verification", file=sys.stderr)
        return 1
    print(f"wrote {OUT} ({len(written)} bytes) sha256={ENTRY_SHA256}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
