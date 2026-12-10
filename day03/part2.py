import sys
from pathlib import Path


def solve(text: str) -> int:
    trees = [[cell == "#" for cell in row] for row in text.splitlines()]
    height = len(trees)
    width = len(trees[0])
    total = 0

    def has_tree(x: int, y: int) -> bool:
        return 0 <= x < width and 0 <= y < height and trees[y][x]

    for row in range(height):
        for column in range(width):
            top_left_x = column
            top_left_y = row
            if not trees[top_left_y][top_left_x]:
                continue
            for top_right_y in range(top_left_y, height):
                for top_right_x in range(top_left_x + 1, width):
                    if not trees[top_right_y][top_right_x]:
                        continue

                    dx = top_right_x - top_left_x
                    dy = top_right_y - top_left_y

                    bottom_right_x = top_right_x - dy
                    bottom_right_y = top_right_y + dx

                    if not has_tree(bottom_right_x, bottom_right_y):
                        continue

                    bottom_left_x = top_left_x - dy
                    bottom_left_y = top_left_y + dx

                    if not has_tree(bottom_left_x, bottom_left_y):
                        continue

                    total += 1

    return total


if __name__ == "__main__":
    input_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name("input.txt")
    print(solve(input_path.read_text()))
