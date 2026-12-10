"""Apply part 1's v2 algorithm to the single combined barcode.

On the real part 2 input, v2 finished in about 0.09 seconds; v1 did not
finish within 30 seconds and was stopped at that limit.
"""

import sys
from pathlib import Path

from part1_v2 import minimum_instructions


def solve(text: str) -> int:
    return minimum_instructions("".join(text.splitlines()))


if __name__ == "__main__":
    input_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name("input.txt")
    print(solve(input_path.read_text()))
