"""Behavioral witnesses for every exchange checker refusal."""
from fractions import Fraction
from itertools import combinations, product
import unittest

from skeinlab.exchange import propose_exclusion
from skeinlab.exchange_check import ExchangeRefused, check_exclusion


def matrix(n, default, edits):
    return tuple(tuple(0 if i == j else edits.get(tuple(sorted((i, j))), default)
                       for j in range(n)) for i in range(n))


def replace_cell(m, i, j, value):
    return tuple(tuple(value if (x, y) == (i, j) else m[x][y]
                       for y in range(len(m))) for x in range(len(m)))


def good():
    return matrix(4, 1, {(0, 1): 3, (2, 3): 3})


def false_shortcut():
    n = 7
    ring = {tuple(sorted((v, (v + 1) % n))): 3 for v in range(n)}
    ring.update({(2, x): 6 for x in (4, 5, 6)})
    return matrix(n, 4, ring)


def refusal_cases():
    c = good()
    rev0 = tuple(tuple(c[i][j] for j in (2, 0, 1, 3)) for i in (2, 0, 1, 3))
    rev1 = tuple(tuple(c[i][j] for j in (3, 0, 1, 2)) for i in (3, 0, 1, 2))
    tie1 = matrix(4, 1, {(0, 1): 3, (2, 3): 3, (0, 2): 3, (1, 3): 3})
    tie2 = matrix(4, 1, {(0, 1): 3, (2, 3): 3, (0, 3): 3, (1, 2): 3})
    return {
        "MATRIX_TYPE": (list(c), (0, 1), 2, (3,)),
        "SIZE": (matrix(3, 1, {}), (0, 1), 2, ()),
        "ROW": ((c[0] + (0,), *c[1:]), (0, 1), 2, (3,)),
        "COST": (replace_cell(c, 0, 2, True), (0, 1), 2, (3,)),
        "DIAGONAL": (replace_cell(c, 0, 0, 1), (0, 1), 2, (3,)),
        "ASYMMETRIC": (replace_cell(c, 2, 0, 2), (0, 1), 2, (3,)),
        "EDGE_SHAPE": (c, [0, 1], 2, (3,)),
        "EDGE": (c, (1, 0), 2, (3,)),
        "WITNESS": (rev0, (1, 2), False, (3,)),
        "PARTNER_TYPE": (rev1, (1, 2), 3, (False,)),
        "COVERAGE": (c, (0, 1), 2, ()),
        "FIRST": (tie1, (0, 1), 2, (3,)),
        "SECOND": (tie2, (0, 1), 2, (3,)),
    }


class ExchangeTests(unittest.TestCase):
    def test_refusal_witnesses(self):
        for tag, args in refusal_cases().items():
            with self.subTest(tag=tag):
                with self.assertRaisesRegex(ExchangeRefused, "^" + tag + "$"):
                    check_exclusion(*args)

    def test_accepts_signed_rational_cost(self):
        c = matrix(4, Fraction(-1, 2), {(0, 1): Fraction(1, 3), (2, 3): 0})
        self.assertEqual(check_exclusion(c, (0, 1), 2, (3,)), (0, 1))

    def test_wrong_city_full_coverage(self):
        c = matrix(5, 1, {(0, 1): 4, (0, 3): 3, (1, 3): 3, (0, 4): 3, (1, 4): 3})
        self.assertEqual(check_exclusion(c, (0, 1), 2, (3, 4)), (0, 1))
        with self.assertRaisesRegex(ExchangeRefused, "^FIRST$"):
            check_exclusion(c, (0, 1), 3, (2, 4))
        for p in ((3,), (3, 3, 4), (4, 3), (3, 4, 9)):
            with self.assertRaisesRegex(ExchangeRefused, "^COVERAGE$"):
                check_exclusion(c, (0, 1), 2, p)

    def test_three_quarters_are_not_coverage(self):
        c = false_shortcut()
        for x in (4, 5, 6):
            self.assertGreater(c[0][1] + c[2][x], max(c[0][2] + c[1][x], c[0][x] + c[1][2]))
        with self.assertRaisesRegex(ExchangeRefused, "^COVERAGE$"):
            check_exclusion(c, (0, 1), 2, (4, 5, 6))
        with self.assertRaisesRegex(ExchangeRefused, "^FIRST$"):
            check_exclusion(c, (0, 1), 2, (3, 4, 5, 6))

    def test_index_aliases(self):
        c = good()
        for e in ((False, 1), (0, True), (0, 4), (-1, 1), (1, 1)):
            with self.assertRaisesRegex(ExchangeRefused, "^EDGE$"):
                check_exclusion(c, e, 2, (3,))
        for w in (-1, 0, 1, 4, Fraction(2)):
            with self.assertRaisesRegex(ExchangeRefused, "^WITNESS$"):
                check_exclusion(c, (0, 1), w, (3,))

    def test_four_city_complete_oracle(self):
        omitted = (((0, 1), (2, 3)), ((0, 2), (1, 3)), ((0, 3), (1, 2)))
        edges = tuple(combinations(range(4), 2))
        for weights in product(range(3), repeat=len(edges)):
            c = matrix(4, 0, dict(zip(edges, weights)))
            sums = [sum(c[i][j] for i, j in m) for m in omitted]
            for k, matching in enumerate(omitted):
                for e in matching:
                    excluded = sums[k] > max(sums[j] for j in range(3) if j != k)
                    cert = propose_exclusion(c, e)
                    self.assertEqual(cert is not None, excluded)
                    for w in range(4):
                        if w in e:
                            continue
                        p = tuple(x for x in range(4) if x not in (*e, w))
                        if excluded:
                            self.assertEqual(check_exclusion(c, e, w, p), e)
                        else:
                            with self.assertRaises(ExchangeRefused):
                                check_exclusion(c, e, w, p)
