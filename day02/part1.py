import sys
from pathlib import Path


WAYPOINTS = "roygbv"
DISTANCE_ROWS = (
    (6, 1, 2, 3, 4, 5),
    (5, 6, 1, 2, 3, 4),
    (4, 5, 6, 1, 2, 3),
    (3, 4, 5, 6, 1, 2),
    (2, 3, 4, 5, 6, 1),
    (1, 2, 3, 4, 5, 6),
)
DISTANCES = {
    (start, destination): distance
    for start, row in zip(WAYPOINTS, DISTANCE_ROWS)
    for destination, distance in zip(WAYPOINTS, row)
}


def solve(text: str) -> int:
    current = "r"
    total = 0
    for destination in text.strip():
        total += DISTANCES[current, destination]
        current = destination
    return total


if __name__ == "__main__":
    input_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name("input.txt")
    print(solve(input_path.read_text()))
