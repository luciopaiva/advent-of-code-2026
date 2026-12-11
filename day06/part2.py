from __future__ import annotations

import sys
from collections import deque
from math import isqrt
from pathlib import Path


EXAMPLE_QUERY_ID = 7
EXAMPLE_ID_1_COORDINATES = [11, 20]
EXAMPLE_ID_2_COORDINATES = [10, 22]
EXAMPLE_ID_3_COORDINATES = [12, 20]

ACTUAL_QUERY_ID = 2026
ACTUAL_ID_1_COORDINATES = [47,30]
ACTUAL_ID_2_COORDINATES = [29,59]
ACTUAL_ID_3_COORDINATES = [56,35]

QUERY_ID = ACTUAL_QUERY_ID
ID_1_COORDINATES = ACTUAL_ID_1_COORDINATES
ID_2_COORDINATES = ACTUAL_ID_2_COORDINATES
ID_3_COORDINATES = ACTUAL_ID_3_COORDINATES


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


def coordinate_of(matrix: list[list[int]], query_id: int) -> tuple[int, int]:
    for i, row in enumerate(matrix):
        for j, value in enumerate(row):
            if value == query_id:
                return (i, j)
    raise ValueError(f"Query ID {query_id} not found in matrix")


def check_matrix(matrix: list[list[int]], neighbors: dict[int, set[int]], side_length: int) -> list[int] | None:
    id_1_coordinates = coordinate_of(matrix, 1)
    dx = id_1_coordinates[0] - ID_1_COORDINATES[0]
    dy = id_1_coordinates[1] - ID_1_COORDINATES[1]

    id_2_coordinates = coordinate_of(matrix, 2)
    if (id_2_coordinates[0] - ID_2_COORDINATES[0], id_2_coordinates[1] - ID_2_COORDINATES[1]) != (dx, dy):
        return None

    id_3_coordinates = coordinate_of(matrix, 3)
    if (id_3_coordinates[0] - ID_3_COORDINATES[0], id_3_coordinates[1] - ID_3_COORDINATES[1]) != (dx, dy):
        return None

    result = list(coordinate_of(matrix, QUERY_ID))
    result[0] -= dx
    result[1] -= dy

    return result


def get_node_degree(node_id: int, neighbors: dict[int, set[int]]) -> int:
    return len(neighbors[node_id])


def get_next_edge_neighbor(cur_id: int, prev_id: int, neighbors: dict[int, set[int]]) -> tuple[int, bool]:
    for neighbor in neighbors[cur_id]:
        if neighbor != prev_id:
            degree = get_node_degree(neighbor, neighbors)
            if degree == 2:
                return neighbor, False
            elif degree == 3:
                return neighbor, True
    raise ValueError(f"No next edge neighbor found for {cur_id} with previous {prev_id}")


def fill_in_matrix_row(matrix: list[list[int]], row: int, initial_column: int, side_length: int) -> None:
    for col in range(initial_column, side_length):
        left_id = matrix[col - 1][row] if col > 0 else None
        top_id = matrix[col][row - 1] if row > 0 else None


def set_matrix_position(matrix: list[list[int]], row: int, col: int, neighbors: dict[int, set[int]], visited: set[int]) -> None:
    left_id = matrix[row][col - 1] if col > 0 else None
    top_id = matrix[row - 1][col] if row > 0 else None

    print(f"Setting matrix position at ({row}, {col}) with left_id {left_id} and top_id {top_id}")

    if top_id is None:
        # this is an edge position, we take only the neighbors of the left_id that have degree 2 and were not visited yet
        for neighbor in neighbors[left_id]:
            if neighbor not in visited and get_node_degree(neighbor, neighbors) <= 3:
                matrix[row][col] = neighbor
                visited.add(neighbor)
                return
        raise ValueError(f"No suitable neighbor found for edge position at ({row}, {col})")

    if left_id is None:
        # this is an edge position, we take only the neighbors of the top_id that have degree 2 and were not visited yet
        for neighbor in neighbors[top_id]:
            if neighbor not in visited and get_node_degree(neighbor, neighbors) <= 3:
                matrix[row][col] = neighbor
                visited.add(neighbor)
                return
        raise ValueError(f"No suitable neighbor found for edge position at ({row}, {col})")

    # if both left and top exist, we take the intersection of their neighbors that were not visited yet, which should be just one
    possible_ids = neighbors[left_id] & neighbors[top_id]
    possible_ids = [pid for pid in possible_ids if pid not in visited]
    if len(possible_ids) != 1:
        raise ValueError(f"No suitable neighbor found for position at ({row}, {col})")
    id = possible_ids[0]
    matrix[row][col] = id
    visited.add(id)



def populate_matrix(corner_id: int, neighbor_right: int, neighbors: dict[int, set[int]], side_length: int) -> list[list[int]]:
    matrix = [[None for _ in range(side_length)] for _ in range(side_length)]
    visited = set()
    matrix[0][0] = corner_id
    visited.add(corner_id)
    matrix[0][1] = neighbor_right
    visited.add(neighbor_right)
    column_index = 2

    for row in range(side_length):
        for col in range(column_index, side_length):
            set_matrix_position(matrix, row, col, neighbors, visited)
        column_index = 0

    print("Matrix done")

    # px = 0
    # py = 1
    # dx = 0
    # dy = 1

    # cur_id = neighbor_right
    # prev_id = corner_id

    # while True:
    #     next_id, is_it_corner = get_next_edge_neighbor(cur_id, prev_id, neighbors)
    #     matrix[px + dx][py + dy] = next_id
    #     px += dx
    #     py += dy
    #     if is_it_corner:
    #         if dx == 0 and dy == 1:
    #             dx = 1
    #             dy = 0
    #         elif dx == 1 and dy == 0:
    #             dx = 0
    #             dy = -1
    #         elif dx == 0 and dy == -1:
    #             dx = -1
    #             dy = 0
    #         elif dx == -1 and dy == 0:
    #             # is this the center of the matrix? if so, we are done
    #             if px == side_length // 2 and py == side_length // 2:
    #                 break
    #             # otherwise, continue to the next inner layer
    #             dx = 0
    #             dy = 1
    #             px += 1
    #             py += 1
    #     prev_id = cur_id
    #     cur_id = next_id

    # look for holes, fail if found
    for i in range(side_length):
        for j in range(side_length):
            if matrix[i][j] is None:
                raise ValueError(f"Hole found at position ({i}, {j})")

    return matrix


def solve(text: str) -> int:
    neighbors = parse_neighbors(text)
    side_length = isqrt(len(neighbors))
    corner_ids = [node for node, adjacent in neighbors.items() if len(adjacent) == 2]

    for corner_id in corner_ids:
        n1, n2 = list(neighbors[corner_id])

        print(f"Trying corner_id {corner_id} with neighbor {n1}")
        candidate = populate_matrix(corner_id, n1, neighbors, side_length)
        result = check_matrix(candidate, neighbors, side_length)
        if result:
            return result

        print(f"Trying corner_id {corner_id} with neighbor {n2}")
        candidate = populate_matrix(corner_id, n2, neighbors, side_length)
        result = check_matrix(candidate, neighbors, side_length)
        if result:
            return result

    # if we got here, it means we couldn't find a valid matrix configuration with any corner and its neighbors
    raise ValueError("No valid matrix configuration found")


if __name__ == "__main__":
    input_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name("input.txt")
    print(solve(input_path.read_text()))
