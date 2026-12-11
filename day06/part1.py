import sys
from collections import deque
from math import isqrt
from pathlib import Path


def parse_neighbors(text: str) -> dict[int, set[int]]:
    neighbors: dict[int, set[int]] = {}
    for line in text.splitlines():
        if not line.strip():
            continue
        source_text, targets_text = line.split("-")
        source = int(source_text)
        neighbors.setdefault(source, set())
        for target_text in targets_text.split(","):
            target = int(target_text)
            neighbors[source].add(target)
            neighbors.setdefault(target, set()).add(source)
    return neighbors


def solve(text: str) -> int:
    neighbors = parse_neighbors(text)
    side_length = isqrt(len(neighbors))
    corners = [node for node, adjacent in neighbors.items() if len(adjacent) == 2]
    distances = dict.fromkeys(corners, 0)
    open_nodes = deque(corners)

    while open_nodes:
        node = open_nodes.popleft()
        distance = distances[node]
        for neighbor in neighbors[node]:
            if neighbor not in distances:
                distances[neighbor] = distance + 1
                open_nodes.append(neighbor)
        if distance == side_length - 1:
            return node

    raise ValueError(f"Traversal exhausted without finding a node at distance {side_length - 1}")


if __name__ == "__main__":
    input_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name("input.txt")
    print(solve(input_path.read_text()))
