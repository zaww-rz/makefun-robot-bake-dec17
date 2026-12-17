"""Verify the entry picture and that main.py writes it correctly.

Stdlib only: parses the JPEG header for dimensions instead of relying
on an image library, so CI needs no installs.
"""

import os
import struct
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ASSET = os.path.join(HERE, "entry.jpg")
MAX_BYTES = 1_048_576  # 1 MiB, per the bounty rules


def jpeg_size(data: bytes) -> tuple[int, int]:
    """Return (width, height) from a JPEG's SOF0/SOF2 segment."""
    assert data[:2] == b"\xff\xd8", "not a JPEG (missing SOI marker)"
    i = 2
    while i < len(data) - 9:
        assert data[i] == 0xFF, f"bad JPEG marker at {i}"
        marker = data[i + 1]
        if marker in (0xC0, 0xC2):  # SOF0 / SOF2 carry the dimensions
            height, width = struct.unpack(">HH", data[i + 5 : i + 9])
            return width, height
        seg_len = struct.unpack(">H", data[i + 2 : i + 4])[0]
        i += 2 + seg_len
    raise AssertionError("no SOF segment found in JPEG")


def test_asset_is_valid_entry_picture() -> None:
    data = open(ASSET, "rb").read()
    assert 0 < len(data) <= MAX_BYTES, f"asset is {len(data)} bytes"
    assert jpeg_size(data) == (1024, 1024), jpeg_size(data)
    assert data[-2:] == b"\xff\xd9", "JPEG is truncated (missing EOI)"


def test_main_writes_entry_png() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        env = dict(os.environ, MAKEFUN_OUTPUT_DIR=tmp)
        subprocess.run(
            [sys.executable, os.path.join(HERE, "main.py")],
            check=True,
            env=env,
            cwd="/",
        )
        written = open(os.path.join(tmp, "entry.png"), "rb").read()
    assert written == open(ASSET, "rb").read(), "output differs from asset"
    assert jpeg_size(written) == (1024, 1024)


if __name__ == "__main__":
    test_asset_is_valid_entry_picture()
    test_main_writes_entry_png()
    print("ok: entry.jpg is a whole 1024x1024 JPEG under 1 MiB; "
          "main.py writes it to entry.png byte-for-byte")
