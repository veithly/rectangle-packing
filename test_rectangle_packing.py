import itertools
import random
import unittest

from rectangle_packing import greedy, maximum, valid


def brute(rows):
    """Search injections directly; each row may also be omitted."""
    domains = [[None] + [j for j in range(row.bit_length()) if row >> j & 1]
               for row in rows]
    best = 0
    for cols in itertools.product(*domains):
        picks = [(i, j) for i, j in enumerate(cols) if j is not None]
        if len(picks) <= best:
            continue
        if all(not (rows[i] & (1 << v) and rows[u] & (1 << j))
               for (i, j), (u, v) in itertools.combinations(picks, 2)):
            best = len(picks)
    return best


class Packing(unittest.TestCase):
    def compare(self, rows):
        x = greedy(iter(rows))
        y = maximum(iter(rows))
        self.assertTrue(valid(rows, x))
        self.assertTrue(valid(rows, y))
        self.assertLessEqual(len(x), len(y))
        self.assertEqual(len(y), brute(rows))
        for i, r in enumerate(rows):
            for j in range(r.bit_length()):
                self.assertFalse(valid(rows, [*x, (i, j)]))

    def test_all_small(self):
        for rows in itertools.product(range(8), repeat=3):
            self.compare(rows)

    def test_random(self):
        rng = random.Random(918)
        for _ in range(128):
            self.compare([rng.randrange(32) for _ in range(4)])

    def test_greedy_is_not_exact(self):
        rows = [3, 1]
        self.assertEqual(greedy(rows), [(0, 0)])
        self.assertEqual(maximum(rows), [(0, 1), (1, 0)])

    def test_boundaries(self):
        for x in [[], [0], [0, 0, 0], [15] * 4, [1, 2, 4, 8]]:
            self.compare(x)
        self.assertEqual(maximum([1 << 640, 1]), [(0, 640), (1, 0)])

    def test_conflicts(self):
        for picks in [[(0, 0), (2, 2)], [(0, 0), (0, 0)], [(0, 0), (0, 2)],
                      [(0, 0), (2, 0)], [(0, -1)], [(1, 0)], [(0, 999)]]:
            self.assertFalse(valid([5, 0, 5], picks))

    def test_invalid_masks(self):
        for row in [-1, 4.5, "2", True]:
            for solver in (greedy, maximum):
                with self.assertRaises(ValueError):
                    solver([row])
            with self.assertRaises(ValueError):
                valid([row], [])


if __name__ == "__main__":
    unittest.main()
