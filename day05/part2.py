import sys
from pathlib import Path

from part1 import parse_buttons


def solve(text: str) -> int:
    buttons = parse_buttons(text)
    visited: set[int] = set()
    open_numbers = {0}

    while open_numbers:
        value = next(iter(open_numbers))
        for button in buttons:
            result = button.press(value)
            if result <= 9999 and result not in visited:
                open_numbers.add(result)
        visited.add(value)
        open_numbers.remove(value)

    return sum(visited)


if __name__ == "__main__":
    input_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name("input.txt")
    print(solve(input_path.read_text()))
