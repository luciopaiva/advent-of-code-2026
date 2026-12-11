"""Reconstruct the light grid using distances from two adjacent corners."""

import argparse
from collections import deque
from math import isqrt
from pathlib import Path


def parse(text: str) -> dict[int, set[int]]:
    graph: dict[int, set[int]] = {}
    for line in text.splitlines():
        if not line.strip():
            continue
        source, destinations = line.split("-")
        source = int(source)
        graph.setdefault(source, set())
        for destination in map(int, destinations.split(",")):
            graph[source].add(destination)
            graph.setdefault(destination, set()).add(source)
    return graph


def distances(graph: dict[int, set[int]], start: int) -> dict[int, int]:
    result = {start: 0}
    queue = deque([start])
    while queue:
        node = queue.popleft()
        for neighbor in graph[node]:
            if neighbor not in result:
                result[neighbor] = result[node] + 1
                queue.append(neighbor)
    return result


def locate(
    text: str, target: int, anchors: dict[int, tuple[int, int]]
) -> tuple[int, int]:
    graph = parse(text)
    side = isqrt(len(graph))
    if side * side != len(graph) or side < 2:
        raise ValueError("Expected a square grid with at least two lights per side")
    corners = sorted(node for node in graph if len(graph[node]) == 2)
    first = corners[0]
    from_first = distances(graph, first)
    second = next(node for node in corners if from_first[node] == side - 1)
    from_second = distances(graph, second)

    # Distances from adjacent corners are x + y and (side - 1 - x) + y.
    coordinates = {}
    for node in graph:
        x = (from_first[node] - from_second[node] + side - 1) // 2
        coordinates[node] = (x, from_first[node] - x)

    anchor = next(iter(anchors))
    for swap in (False, True):
        for x_sign in (-1, 1):
            for y_sign in (-1, 1):
                def transform(node: int) -> tuple[int, int]:
                    x, y = coordinates[node]
                    if swap:
                        x, y = y, x
                    return x_sign * x, y_sign * y

                x, y = transform(anchor)
                offset_x = anchors[anchor][0] - x
                offset_y = anchors[anchor][1] - y
                if all(
                    (transform(node)[0] + offset_x, transform(node)[1] + offset_y)
                    == expected
                    for node, expected in anchors.items()
                ):
                    x, y = transform(target)
                    return x + offset_x, y + offset_y
    raise ValueError("No grid orientation matches the anchor coordinates")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", nargs="?", type=Path)
    parser.add_argument("--example", action="store_true", help="Use example anchors and target 7")
    parser.add_argument("--target", type=int, help="Override the target light ID")
    args = parser.parse_args()
    if args.example:
        filename = "example.txt"
        anchors = {1: (11, 20), 2: (10, 22), 3: (12, 20)}
        target = 7
    else:
        filename = "input.txt"
        anchors = {1: (47, 30), 2: (29, 59), 3: (56, 35)}
        target = 2026
    path = args.input if args.input is not None else Path(__file__).with_name(filename)
    if args.target is not None:
        target = args.target
    x, y = locate(path.read_text(), target, anchors)
    print(f"{x},{y}")


if __name__ == "__main__":
    main()
