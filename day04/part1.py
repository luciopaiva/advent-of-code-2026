import sys
from itertools import product
from pathlib import Path


def minimum_period(barcode: str) -> int:
    for period in range(1, len(barcode) + 1):
        for position in range(len(barcode) - period):
            if barcode[position] != barcode[position + period]:
                break
        else:
            return period

    raise ValueError("Barcode must contain at least one character")


def minimum_instructions(barcode: str) -> int:
    symbols = list(dict.fromkeys(symbol for symbol in barcode if symbol != "?"))
    if not symbols:
        symbols = ["r"]

    unknown_positions = [
        position for position, symbol in enumerate(barcode) if symbol == "?"
    ]
    best_period = len(barcode)
    for replacements in product(symbols, repeat=len(unknown_positions)):
        candidate = list(barcode)
        for position, symbol in zip(unknown_positions, replacements):
            candidate[position] = symbol
        period = minimum_period("".join(candidate))
        best_period = min(best_period, period)

    return best_period


def solve(text: str) -> int:
    return sum(minimum_instructions(barcode) for barcode in text.splitlines())


if __name__ == "__main__":
    input_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name("input.txt")
    print(solve(input_path.read_text()))
