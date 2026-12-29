#!/usr/bin/env python3
"""Write the wordless cat-and-sofa entry image to /output/entry.png.

The entry is a single 1024x1024 PNG with no text and no collage:
an orange cat sitting innocently in the foreground beside a torn
teal sofa, with stuffing and paw prints trailing across the rug.
The program copies the bundled entry.png byte-for-byte, so the
output is deterministic on every run. Standard library only.
"""

import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "entry.png")
OUTPUT_DIR = os.environ.get("OUTPUT_DIR", "/output")
OUTPUT = os.path.join(OUTPUT_DIR, "entry.png")


PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1024 * 1024  # kit limit: PNG/JPEG at most 1 MiB
EXPECTED_SIZE = (1024, 1024)


def validate(path: str) -> None:
    """Fail loudly if the bundled image breaks the kit format rules."""
    size = os.path.getsize(path)
    if size > MAX_BYTES:
        raise ValueError(f"entry.png is {size} bytes, over the 1 MiB kit limit")
    with open(path, "rb") as fh:
        header = fh.read(24)
    if not header.startswith(PNG_SIGNATURE):
        raise ValueError("entry.png is not a PNG file")
    # IHDR width/height are big-endian uint32 at bytes 16..24.
    width = int.from_bytes(header[16:20], "big")
    height = int.from_bytes(header[20:24], "big")
    if (width, height) != EXPECTED_SIZE:
        raise ValueError(f"entry.png is {width}x{height}, expected 1024x1024")


def main() -> int:
    if not os.path.isfile(SOURCE):
        print(f"missing bundled image: {SOURCE}", file=sys.stderr)
        return 1
    try:
        validate(SOURCE)
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 1
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    shutil.copyfile(SOURCE, OUTPUT)
    print(f"wrote {OUTPUT} ({os.path.getsize(OUTPUT)} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
