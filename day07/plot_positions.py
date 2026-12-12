from __future__ import annotations

import struct
import sys
import zlib
from pathlib import Path

from part1 import Point
from part2 import collect_positions


def png_chunk(kind: bytes, data: bytes) -> bytes:
    return (
        struct.pack(">I", len(data))
        + kind
        + data
        + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    )


def plot_positions(positions: set[Point], output_path: Path) -> None:
    if not positions:
        raise ValueError("No positions to plot")
    if any(value.denominator != 1 for point in positions for value in point):
        raise ValueError("One pixel per coordinate requires integer coordinates")

    min_x = int(min(x for x, y in positions))
    max_x = int(max(x for x, y in positions))
    min_y = int(min(y for x, y in positions))
    max_y = int(max(y for x, y in positions))
    width = max_x - min_x + 1
    height = max_y - min_y + 1
    # Each grayscale row begins with a PNG filter byte of zero.
    stride = width + 1
    pixels = bytearray(stride * height)
    for x, y in positions:
        pixels[(int(y) - min_y) * stride + 1 + int(x) - min_x] = 255

    header = struct.pack(">IIBBBBB", width, height, 8, 0, 0, 0, 0)
    output_path.write_bytes(
        b"\x89PNG\r\n\x1a\n"
        + png_chunk(b"IHDR", header)
        + png_chunk(b"IDAT", zlib.compress(pixels))
        + png_chunk(b"IEND", b"")
    )
    print(f"Saved {output_path}: {width} x {height}, {len(positions)} white pixels")
    print(f"Top-left coordinate: {min_x},{min_y}; x increases right, y increases down")


if __name__ == "__main__":
    input_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name("input.txt")
    output_path = Path(sys.argv[2]) if len(sys.argv) > 2 else input_path.with_name("positions.png")
    plot_positions(collect_positions(input_path.read_text()), output_path)
