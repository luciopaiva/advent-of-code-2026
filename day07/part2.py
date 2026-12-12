from __future__ import annotations

import sys
from collections import defaultdict
from fractions import Fraction
from pathlib import Path


Point = tuple[Fraction, Fraction]
Equation = tuple[dict[str, Fraction], Point]


def parse_equations(text: str) -> list[Equation]:
    equations = []
    for line in text.splitlines():
        if not line.strip():
            continue
        name, instruction = line.split(" is ")
        coefficients: dict[str, Fraction] = {}

        def add(variable: str, coefficient: int) -> None:
            coefficients[variable] = coefficients.get(variable, Fraction(0)) + coefficient
            if not coefficients[variable]:
                del coefficients[variable]

        rhs = (Fraction(0), Fraction(0))
        if instruction.startswith("at "):
            add(name, 1)
            x, y = instruction.removeprefix("at ").split(",")
            rhs = (Fraction(x), Fraction(y))
        elif instruction.startswith("between "):
            first, second = instruction.removeprefix("between ").split(" and ")
            add(name, 2)
            add(first, -1)
            add(second, -1)
        else:
            offset, source = instruction.split(" from ")
            add(name, 1)
            add(source, -1)
            x, y = offset.split(",")
            rhs = (Fraction(x), Fraction(y))
        equations.append((coefficients, rhs))
    return equations


def solve_equations(equations: list[Equation], target: str) -> Point | None:
    """Use sparse Gaussian elimination, leaving the target column until last.

    Only the target's connected equations are needed. Both coordinate right-hand
    sides share elimination, using exact fractions. No full back substitution
    is needed: a target pivot gives its coordinates directly.
    """
    by_variable: dict[str, list[int]] = defaultdict(list)
    for index, (row, _) in enumerate(equations):
        for variable in row:
            by_variable[variable].append(index)

    relevant = set()
    seen = {target}
    pending = [target]
    while pending:
        variable = pending.pop()
        for index in by_variable[variable]:
            if index in relevant:
                continue
            relevant.add(index)
            for other in equations[index][0]:
                if other not in seen:
                    seen.add(other)
                    pending.append(other)

    basis: dict[str, Equation] = {}
    # Short rows first reduce fill-in; postpone any row's target pivot.
    for index in sorted(relevant, key=lambda i: (len(equations[i][0]), i)):
        original, rhs = equations[index]
        row = original.copy()
        while True:
            pivot = next((name for name in row if name in basis), None)
            if pivot is None:
                break
            pivot_row, pivot_rhs = basis[pivot]
            factor = row[pivot]
            for name, coefficient in pivot_row.items():
                value = row.get(name, Fraction(0)) - factor * coefficient
                if value:
                    row[name] = value
                else:
                    row.pop(name, None)
            rhs = (rhs[0] - factor * pivot_rhs[0], rhs[1] - factor * pivot_rhs[1])

        if not row:
            if rhs != (0, 0):
                raise ValueError(f"Inconsistent equations connected to {target}")
            continue
        pivot = next((name for name in row if name != target), target)
        scale = row[pivot]
        basis[pivot] = (
            {name: coefficient / scale for name, coefficient in row.items()},
            (rhs[0] / scale, rhs[1] / scale),
        )

    if target not in basis:
        return None
    return basis[target][1]


def solve(text: str, target: str = "X") -> Point | None:
    return solve_equations(parse_equations(text), target)


if __name__ == "__main__":
    input_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name("input.txt")
    target = sys.argv[2] if len(sys.argv) > 2 else "X"
    result = solve(input_path.read_text(), target)
    if result is None:
        print(f"Could not uniquely resolve {target}")
    else:
        x, y = result
        print(f"{x},{y}")
