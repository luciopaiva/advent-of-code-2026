"""Find each barcode's shortest compatible repeating instruction block.

For a proposed period p, positions with the same index modulo p must share
one color. Keep a tentative block of p unknown slots and scan the barcode.
Skip '?' characters; a known color fills its slot or must agree with the
color already stored there. A conflict rejects this period immediately.
If the scan finishes, the block is compatible with every known color.
Any slots still unknown can take any color, so no complete barcode needs
to be constructed.

Try periods in increasing order and return the first compatible one. Start
at max(k, 1), where k is the number of distinct known colors: a block needs
at least one slot for each distinct color and at least one instruction.

For a barcode of length n with m unknowns, the first version enumerates
k**m completed barcodes (using one fallback color when k is zero). Each
candidate takes O(n) to construct and O(n**2) to check, giving the overall
upper bound O(k**m * n**2) for k >= 1: exponential in m when k > 1.

This version checks at most n possible periods. Initializing a block and
scanning the barcode each take O(n) per period, so the overall upper bound
is O(n**2), polynomial in n. It avoids branching over assignments to '?'
by checking whether a consistent assignment exists for each period.
The tentative block and set of known colors use O(n) auxiliary space.
These bounds are per barcode; solve() adds the results for all input lines.
"""

import sys
from pathlib import Path


def minimum_instructions(barcode: str) -> int:
    symbols = {symbol for symbol in barcode if symbol != "?"}
    for period in range(max(len(symbols), 1), len(barcode) + 1):
        block = ["?"] * period
        for position, symbol in enumerate(barcode):
            if symbol == "?":
                continue
            slot = position % period
            if block[slot] == "?":
                block[slot] = symbol
            elif block[slot] != symbol:
                break
        else:
            return period

    raise ValueError("Barcode must contain at least one character")


def solve(text: str) -> int:
    return sum(minimum_instructions(barcode) for barcode in text.splitlines())


if __name__ == "__main__":
    input_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name("input.txt")
    print(solve(input_path.read_text()))
