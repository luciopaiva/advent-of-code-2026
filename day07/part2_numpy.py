import re
import sys
from pathlib import Path

import numpy as np


input_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name("input.txt")
text = input_path.read_text()
column_index = {name: i for i, name in enumerate(sorted(set(re.findall(r"[A-Z]+", text))))}
lines = text.splitlines()
A = np.zeros((len(lines), len(column_index)))
b = np.zeros((len(lines), 2))

for i, line in enumerate(lines):
    variables = re.findall(r"[A-Z]+", line)
    if "is at" in line:
        weights = [1]
    elif "is between" in line:
        weights = [2, -1, -1]
    else:
        weights = [1, -1]
    np.add.at(A[i], [column_index[name] for name in variables], weights)
    b[i] = list(map(int, re.findall(r"[+-]?\d+", line))) or [0, 0]

positions, *_ = np.linalg.lstsq(A, b, rcond=None)
x, y = positions[column_index["X"]]
print(f"{round(x)},{round(y)}")
