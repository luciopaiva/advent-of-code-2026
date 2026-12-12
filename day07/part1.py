from __future__ import annotations

import sys
from collections.abc import Callable
from fractions import Fraction
from pathlib import Path


Point = tuple[Fraction, Fraction]


class CommandMap(dict[str, list[Callable[[], Point | None]]]):
    def __init__(self) -> None:
        super().__init__()
        self.resolving: set[str] = set()
        self.pruned_lambdas = 0

    def resolve(self, name: str) -> Point | None:
        if name in self.resolving:
            return None
        self.resolving.add(name)
        try:
            for command in self.get(name, []):
                result = command()
                if result is not None:
                    self.pruned_lambdas += len(self[name]) - 1
                    self[name] = [lambda point=result: point]
                    return result
            return None
        finally:
            self.resolving.remove(name)


def parse_point(text: str) -> Point:
    x, y = text.split(",")
    return Fraction(x), Fraction(y)


def add(point: Point | None, offset: Point) -> Point | None:
    if point is None:
        return None
    return point[0] + offset[0], point[1] + offset[1]


def midpoint(first: Point | None, second: Point | None) -> Point | None:
    if first is None or second is None:
        return None
    return (first[0] + second[0]) / 2, (first[1] + second[1]) / 2


def reflect(center: Point | None, other: Point | None) -> Point | None:
    if center is None or other is None:
        return None
    return 2 * center[0] - other[0], 2 * center[1] - other[1]


def parse_commands(
    text: str, *, prune: bool = True, map_type: type[CommandMap] = CommandMap
) -> CommandMap:
    commands = map_type()
    fixed_commands: dict[str, Callable[[], Point | None]] = {}

    for line in text.splitlines():
        if not line.strip():
            continue
        name, instruction = line.split(" is ")
        if instruction.startswith("at "):
            point = parse_point(instruction.removeprefix("at "))
            command = lambda point=point: point
            commands.setdefault(name, []).append(command)
            fixed_commands.setdefault(name, command)
        elif instruction.startswith("between "):
            first, second = instruction.removeprefix("between ").split(" and ")
            commands.setdefault(name, []).append(
                lambda first=first, second=second: midpoint(
                    commands.resolve(first), commands.resolve(second)
                )
            )
            commands.setdefault(first, []).append(
                lambda name=name, second=second: reflect(
                    commands.resolve(name), commands.resolve(second)
                )
            )
            commands.setdefault(second, []).append(
                lambda name=name, first=first: reflect(
                    commands.resolve(name), commands.resolve(first)
                )
            )
        else:
            offset_text, source = instruction.split(" from ")
            offset = parse_point(offset_text)
            commands.setdefault(name, []).append(
                lambda source=source, offset=offset: add(commands.resolve(source), offset)
            )
            reverse_offset = (-offset[0], -offset[1])
            commands.setdefault(source, []).append(
                lambda name=name, offset=reverse_offset: add(commands.resolve(name), offset)
            )
    if prune:
        for name, command in fixed_commands.items():
            commands.pruned_lambdas += len(commands[name]) - 1
            commands[name] = [command]
    return commands


def solve(text: str) -> Point | None:
    commands = parse_commands(text)
    return commands.resolve("SHOVEL")


if __name__ == "__main__":
    input_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name("input.txt")
    result = solve(input_path.read_text())
    if result is not None:
        x, y = result
        print(f"{x},{y}")
