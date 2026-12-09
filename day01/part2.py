import sys
from pathlib import Path


def solve(text: str) -> int:
    counts: dict[int, int] = {}
    for line in text.splitlines():
        container_id = int(line)
        counts[container_id] = counts.get(container_id, 0) + 1

    selected_counts = [float("inf"), float("inf"), float("inf")]
    selected_ids = [0, 0, 0]
    for container_id in counts:
        count = counts[container_id]
        candidate_id = container_id
        for index in range(3):
            if count < selected_counts[index]:
                selected_counts[index], count = count, selected_counts[index]
                selected_ids[index], candidate_id = candidate_id, selected_ids[index]

    return selected_ids[0] * selected_ids[1] * selected_ids[2]


if __name__ == "__main__":
    input_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name("input.txt")
    print(solve(input_path.read_text()))
