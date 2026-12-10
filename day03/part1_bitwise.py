import sys
from pathlib import Path


def solve(text: str) -> int:
    lines = text.splitlines()
    rows = [int(line.replace("#", "1").replace(".", "0"), 2) for line in lines]
    height = len(rows)
    width = len(lines[0])
    total = 0

    for distance in range(1, min(height, width)):
        for top in range(height - distance):
            # A set bit marks a column with a tree in both rows.
            shared = rows[top] & rows[top + distance]
            # Match pairs of those columns separated by the square's side length.
            squares = shared & (shared >> distance)
            total += bin(squares).count("1")

    return total


if __name__ == "__main__":
    input_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name("input.txt")
    print(solve(input_path.read_text()))
