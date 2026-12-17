# Rectangle packing

Pick marked cells from a binary matrix so that **every all-marked rectangle
contains at most one pick**. Rows and columns need not be adjacent. Rectangles
include single rows and single columns. The count is a lower bound on the
number of all-marked rectangles needed to cover the marked cells.

Use Python 3.10+ and nonnegative integer masks, one per row. Column zero is
the least significant bit. Set bits are marked; unset bits are not.

>>> from rectangle_packing import greedy, maximum, valid
>>> rows = [0b11, 0b01]
>>> greedy(rows)
[(0, 0)]
>>> maximum(rows)
[(0, 1), (1, 0)]
>>> valid(rows, [(0, 1), (1, 0)])
True
>>> valid(rows, [(0, 0), (1, 0)])
False

Two picks conflict precisely when both swapped cells are marked. After
selecting a cell, remove its row's bits from the available positions of
every remaining row that has the chosen column marked. This check uses
the **original** matrix, not the reduced candidate lists.

- `greedy` picks the first legal position of each row and returns a
  maximal set, not necessarily the largest one. For r rows and s picks it
  uses O(r(s+1)) bitset operations.
- `maximum` is exact. On the most constrained row it tries every permitted
  choice and the option of skipping the row. The number of remaining
  nonempty rows and the number of distinct available columns each bound
  additional picks. Use only for small instances: search can be exponential.
- `valid` independently checks a list of coordinate pairs in O(s²) bitset
  operations after reading the rows.

Run `python -m unittest -v` and `python -m doctest README.md` in this
directory. Tests include all 512 binary 3×3 matrices and 128 seeded 4×5
matrices against direct enumeration. MIT licensed.
