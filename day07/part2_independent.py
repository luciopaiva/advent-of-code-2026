from fractions import Fraction as F
from pathlib import Path
import re
import sys

basis = {}


def reduce(row, rhs):
    while row and (pivot := min(row)) in basis:
        other, values = basis[pivot]
        factor = row[pivot]
        for name, value in other.items():
            row[name] = row.get(name, 0) - factor * value
            if not row[name]:
                del row[name]
        rhs = [a - factor * b for a, b in zip(rhs, values)]
    return row, rhs


path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name("input.txt")
for line in path.read_text().splitlines():
    if not line.strip():
        continue
    names = re.findall(r"[A-Z]+", line)
    terms = [(names[0], 1)]
    rhs = list(map(F, re.findall(r"[+-]?\d+", line))) or [F(0), F(0)]
    if "between" in line:
        terms = [(names[0], 2), (names[1], -1), (names[2], -1)]
    elif "from" in line:
        terms.append((names[1], -1))
    row = {}
    for name, value in terms:
        row[name] = row.get(name, F(0)) + value
    row, rhs = reduce({k: v for k, v in row.items() if v}, rhs)
    if row:
        pivot = min(row)
        scale = row[pivot]
        basis[pivot] = ({k: v / scale for k, v in row.items()}, [v / scale for v in rhs])
    elif any(rhs):
        raise ValueError("Inconsistent instructions")

if "X" not in basis:
    raise ValueError("X is not uniquely determined")
row, rhs = basis["X"]
row, rhs = reduce({k: v for k, v in row.items() if k != "X"}, rhs)
if row:
    raise ValueError("X is not uniquely determined")
print(",".join(map(str, rhs)))
