import sys
from pathlib import Path


def solve(text: str) -> int:
    counts = {color: 0 for color in "roygbv"}
    for color in text.strip():
        counts[color] += 1

    total = counts["r"] * 6
    for color in "vbgyo":
        if counts[color] > 0:
            total += (counts[color] - 1) * 6
    order = "rvbgyo"
    for index, color in enumerate(order):
        if color != "r" and counts[color] == 0:
            continue
        for offset, destination in enumerate(order[index + 1:], start=1):
            if counts[destination] > 0:
                total += 6 - offset
                break
    return total


if __name__ == "__main__":
    input_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name("input.txt")
    print(solve(input_path.read_text()))
