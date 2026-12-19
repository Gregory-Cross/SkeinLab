"""Tests of the exact obstruction core, NOT a witness search.

Some interface tests stub the pure evaluator to isolate the checker's options.
The published numerical witness replay always uses the real evaluator.
"""

from fractions import Fraction
from itertools import permutations
from unittest import TestCase, mock

from skeinlab import check20 as chk


A = tuple(tuple(int(i != j) for j in range(4)) for i in range(4))
B = tuple(tuple(2 if (i, j) in ((0, 2), (2, 0)) else int(i != j)
                for j in range(4)) for i in range(4))
C = tuple(tuple(0 if i == j else 1 if (i - j) % 5 in (1, 4) else 7
                for j in range(5)) for i in range(5))
Q = tuple(tuple(Fraction(z, 3) for z in row) for row in C)
E = (0, 1)
VECTOR = (Fraction(2), Fraction(1, 2))


def _exhaustive(c, e):
    order = range(1, len(c))
    use, avoid = [], []
    for u in permutations(order):
        p = (0,) + u
        ed = {tuple(sorted(z)) for z in zip(p, p[1:] + p[:1])}
        obj = sum(c[i][j] for i, j in ed)
        (use if e in ed else avoid).append(obj)
    return min(use), min(avoid)


def _receipt(c=A, d=B, e=E, f=E, a="optional", b="required"):
    return 1, "V0", chk.matrix_key(c), e, chk.matrix_key(d), f, VECTOR, (a, b)


def _changed(r, i, item):
    return r[:i] + (item,) + r[i + 1:]


class ExactDP(TestCase):
    def test_conditional_against_exhaustive(self):
        for c in (A, B, C, Q):
            with self.subTest(size=len(c), matrix=c):
                opt, labels = chk.all_labels(c)
                for v in range(len(c)):
                    for u in range(v):
                        e = (u, v)
                        got = chk.conditional_minima(c, e)
                        expected = _exhaustive(c, e)
                        self.assertEqual(got, expected)
                        self.assertEqual(opt, min(expected))
                        p, q = expected
                        true = "excluded" if p > q else "required" if p < q else "optional"
                        self.assertEqual(chk.label_of(got), true)
                        self.assertEqual(labels[e], true)

    def test_objective_direction_and_ties(self):
        # Both minima are checked: with_e is 5 (cheap ring); avoid_e > 5.
        a,b = chk.conditional_minima(C, E)
        self.assertEqual(a, 5)
        self.assertGreater(b, a)
        self.assertEqual(chk.conditional_minima(A, E), (4, 4))
        self.assertEqual(chk.label_of((4, 4)), "optional")
        self.assertEqual(chk.label_of(chk.conditional_minima(B, (1, 3))), "excluded")
        self.assertEqual(chk.label_of(chk.conditional_minima(B, E)), "required")

    def test_f1_permutation_not_walk(self):
        self.assertEqual(chk.verified_tour_price(C, (0, 1, 2, 3, 4)), 5)
        with self.assertRaisesRegex(chk.ObstructionRefused, "TOUR_PERMUTATION"):
            chk.verified_tour_price(C, (0, 1, 0, 1, 0))
        with self.assertRaisesRegex(chk.ObstructionRefused, "TOUR_SHAPE"):
            chk.verified_tour_price(C, (0, True, 2, 3, 4))

    def test_canonical_input_guards(self):
        variants = (
            (list(A), E, "MATRIX"), (A, (1, 0), "EDGE"),
            (A, (False, 1), "EDGE"),
            (((0, 1),) + A[1:], E, "ROWS"),
            (((0, True, 1, 1),) + A[1:], E, "EXACT_COST"),
            (((1, 1, 1, 1),) + A[1:], E, "DIAGONAL"),
            ((A[0], (2, 0, 1, 1), A[2], A[3]), E, "ASYMMETRY"),
        )
        for c, e, code in variants:
            with self.assertRaisesRegex(chk.ObstructionRefused, code):
                chk.conditional_minima(c, e)


class WitnessInterface(TestCase):
    def test_held_map_tie_and_caller_binding(self):
        r = _receipt()
        with mock.patch.object(chk, "features", return_value=VECTOR):
            self.assertEqual(chk.verify_obstruction(A, E, B, E, "V0", r),
                             ("V0", VECTOR, ("optional", "required"), ((4, 4), (4, 5))))
            cases = (
                (list(r), "ENVELOPE"), (_changed(r, 0, True), "VERSION"),
                (_changed(r, 1, "V1"), "BIND_TIER"),
                (_changed(r, 2, chk.matrix_key(B)), "BIND_MATRIX"),
                (_changed(r, 3, (0, 2)), "BIND_EDGE"),
                (_changed(r, 6, (True,)), "VECTOR_TYPE"),
                (_changed(r, 6, (2,)), "VECTOR_VALUE"),
                (_changed(r, 7, ("unknown", "required")), "LABEL_TYPE"),
                (_changed(r, 7, ("excluded", "required")), "LABEL_VALUE"),
            )
            for rec, code in cases:
                with self.assertRaisesRegex(chk.ObstructionRefused, code):
                    chk.verify_obstruction(A, E, B, E, "V0", rec)
            with self.assertRaisesRegex(chk.ObstructionRefused, "TIER"):
                chk.verify_obstruction(A, E, B, E, "V2", r)
            with self.assertRaisesRegex(chk.ObstructionRefused, "SAME_LABEL"):
                chk.verify_obstruction(A, E, A, E, "V0",
                                       _receipt(d=A, a="optional", b="optional"))
            with self.assertRaisesRegex(chk.ObstructionRefused, "ATLAS_STRATUM"):
                chk.verify_obstruction(A, E, Q, E, "V0", _receipt(d=Q))

    def test_reported_key_must_equal_both_recomputed_keys(self):
        r = _receipt()
        with mock.patch.object(chk, "features",
                               side_effect=(VECTOR, (2, Fraction(2, 3)))):
            with self.assertRaisesRegex(chk.ObstructionRefused, "NOT_EQUAL"):
                chk.verify_obstruction(A, E, B, E, "V0", r)
        with mock.patch.object(chk, "features", side_effect=ValueError("outside")):
            with self.assertRaisesRegex(chk.ObstructionRefused, "VOCAB_DOMAIN"):
                chk.verify_obstruction(A, E, B, E, "V0", r)
        with mock.patch.object(chk, "features", return_value=(True,)):
            with self.assertRaisesRegex(chk.ObstructionRefused, "VOCAB_OUTPUT"):
                chk.verify_obstruction(A, E, B, E, "V0", r)

    def test_three_class_floor_and_duplicate_policy(self):
        data = ((A, (E,)), (B, (E, (1, 3))), (A, (E,)))
        with mock.patch.object(chk, "features", return_value=VECTOR):
            self.assertEqual(chk.cohort_floor(data, "V0"),
                             {"rows": 4, "classes": 1, "mixed": 1,
                              "unavoidable": 2, "fraction": Fraction(1, 2),
                              "labels": {"excluded": 1, "required": 1,
                                         "optional": 2}})
            self.assertEqual(chk.cohort_floor((), "V0")["fraction"], None)
            with self.assertRaisesRegex(chk.ObstructionRefused, "COHORT_DUPLICATE"):
                chk.cohort_floor(((A, (E, E)),), "V1")
