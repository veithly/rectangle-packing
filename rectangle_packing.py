"""Choose marked cells with at most one per all-marked rectangle.

Rows are nonnegative integer bitsets (bit zero is the first column).
Any two rows and any two columns may define a rectangle, not only adjacent
ones. Single rows or columns are also rectangles. No dependencies.
"""
from collections.abc import Iterable
from itertools import combinations

Cell = tuple[int, int]


def _rows(rows: Iterable[int]) -> tuple[int, ...]:
    result = tuple(rows)
    if any(type(r) is not int or r < 0 for r in result):
        raise ValueError("each row must be a nonnegative integer bitset")
    return result


def valid(rows: Iterable[int], cells: Iterable[Cell]) -> bool:
    """Check bounds, membership and each pair independently."""
    data = _rows(rows)
    picks = []
    for i, j in cells:
        if type(i) is not int or type(j) is not int:
            return False
        if not 0 <= i < len(data) or not 0 <= j < data[i].bit_length():
            return False
        if not data[i] >> j & 1:
            return False
        picks.append((i, j))
    return all(not (data[i] >> v & 1 and data[u] >> j & 1)
               for (i, j), (u, v) in combinations(picks, 2))


def greedy(rows: Iterable[int]) -> list[Cell]:
    """An inclusion-maximal packing in a single pass over the rows."""
    data = _rows(rows)
    picks: list[Cell] = []
    for i, row in enumerate(data):
        allowed = row
        for u, v in picks:
            if row >> v & 1:
                allowed &= ~data[u]
            if not allowed:
                break
        if allowed:
            picks.append((i, (allowed & -allowed).bit_length() - 1))
    return picks


def maximum(rows: Iterable[int]) -> list[Cell]:
    """Return a largest packing; branch and bound, exponential in general."""
    data = _rows(rows)
    best = greedy(data)
    stack = [(list(enumerate(data)), [])]
    while stack:
        domains, picks = stack.pop()
        if len(picks) > len(best):
            best = picks
        domains = [(i, allowed) for i, allowed in domains if allowed]
        if len(domains) + len(picks) <= len(best):
            continue
        union = 0
        for _, allowed in domains:
            union |= allowed
        if union.bit_count() + len(picks) <= len(best):
            continue
        # First branch on the row with the fewest legal moves.
        domains.sort(key=lambda item: item[1].bit_count(), reverse=True)
        i, options = domains.pop()
        stack.append((domains, picks))  # omit this row
        while options:
            bit = options & -options
            options ^= bit
            j = bit.bit_length() - 1
            # Use original rows to decide conflicts, not pruned domains.
            rest = [(u, allowed & ~data[i] if data[u] & bit else allowed)
                    for u, allowed in domains]
            stack.append((rest, picks + [(i, j)]))
    return sorted(best)
