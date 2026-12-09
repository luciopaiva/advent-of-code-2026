import sys
from pathlib import Path


def solve(text: str) -> int:
    trees = [[cell == "#" for cell in row] for row in text.splitlines()]
    height = len(trees)
    width = len(trees[0])
    total = 0

    for row in range(height):
        for column in range(width):
            if not trees[row][column]:
                continue
            for right in range(column + 1, width):
                if not trees[row][right]:
                    continue
                distance = right - column
                bottom = row + distance
                if bottom >= height:
                    continue
                if trees[bottom][column] and trees[bottom][right]:
                    total += 1

    return total


if __name__ == "__main__":
    input_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name("input.txt")
    print(solve(input_path.read_text()))
