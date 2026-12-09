import sys
from pathlib import Path


WAYPOINTS = "roygbv"
POSITIONS = {color: index for index, color in enumerate(WAYPOINTS)}


def solve(text: str) -> int:
    current = POSITIONS["r"]
    total = 0
    for color in text.strip():
        destination = POSITIONS[color]
        distance = (destination - current) % len(WAYPOINTS)
        if distance == 0:
            distance = len(WAYPOINTS)
        total += distance
        current = destination
    return total


if __name__ == "__main__":
    input_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name("input.txt")
    print(solve(input_path.read_text()))
