"""Card 0014: tests the review of Dot card 0020 asked for, on skeinlab/check20.py and skeinlab/vocab20.py.

Words: a *fibre* is the set of marked instances with one exact feature tuple; an instance is *admitted* if its costs are
1 and 2 and its optimum is a tour of cost-one edges. The witnesses, families and census numbers are those stated in
handoffs/TRACKB-EXACT.md. Labels are recomputed here by listing every tour. REFUSALS gives, for each refusal of the
checker, inputs that only that refusal stops; the review's two weakenings that Dot's own tests miss are the cases
"a loop is no edge" and test_labels_against_every_tour.
"""
import json
import random
import unittest
from fractions import Fraction
from itertools import combinations, permutations
from unittest import mock

from skeinlab import check20 as chk
from skeinlab import vocab20 as voc

LABELS = ("excluded", "optional", "required")
F1 = json.loads("1.0")          # a float, which no exact input may hold


class Text(str):
    """A str subclass: equal to a str, but not of that exact type."""


def edges(text):
    return {(int(p[0]), int(p[1])) for p in text.split()}


def cheap(n, text, anchor=None):
    """The n-city matrix with cost one on the listed edges and two elsewhere; with an anchor ab, the edge ab is replaced
    by the cost-one path a, 6, 7, ..., n-1, b."""
    es = edges(text)
    if anchor is not None and n > 6:
        a, b = int(anchor[0]), int(anchor[1])
        path = [a] + list(range(6, n)) + [b]
        es = (es - {(a, b)}) | {tuple(sorted(p)) for p in zip(path, path[1:])}
    return tuple(tuple(0 if i == j else 1 if (min(i, j), max(i, j)) in es else 2 for j in range(n)) for i in range(n))


def every_tour(c):
    """{edge: (least tour cost with it, least without it)}, by listing every tour."""
    n, E = len(c), tuple(combinations(range(len(c)), 2))
    best = {e: [None, None] for e in E}
    for t in permutations(range(1, n)):
        if t[0] > t[-1]:
            continue
        tour = (0,) + t
        used = {(min(p), max(p)) for p in zip(tour, t + (0,))}
        v = sum(c[a][b] for a, b in used)
        for e in E:
            k = 0 if e in used else 1
            if best[e][k] is None or v < best[e][k]:
                best[e][k] = v
    return {e: tuple(v) for e, v in best.items()}


def label(pair):
    return LABELS[0] if pair[0] > pair[1] else LABELS[2] if pair[0] < pair[1] else LABELS[1]


def receipt(c, e, d, f, tier, labels):
    return (1, tier, chk.matrix_key(c), e, chk.matrix_key(d), f, voc.features(c, e, tier), labels)


# the six minimum witnesses: vocabulary, (n, cost-one edges, mark) twice, labels, (least with, least without) twice
W5, W6, W7 = "02 03 04 12 13 14 23", "02 03 04 05 13 14 15 23 24", "03 04 05 12 13 15 23 24"
WITNESSES = (
    ("V0", (5, W5, (0, 2)), (5, W5, (2, 3)), ("optional", "required"), ((5, 5), (5, 6))),
    ("V1", (5, W5, (0, 3)), (5, "01 03 04 12 13 14 24", (0, 4)), ("optional", "required"), ((5, 5), (5, 6))),
    ("V0", (6, W6, (0, 2)), (6, W6, (0, 3)), ("excluded", "optional"), ((7, 6), (6, 6))),
    ("V0", (6, W7, (0, 3)), (6, W7, (1, 3)), ("excluded", "required"), ((7, 6), (6, 7))),
    ("V1", (6, "01 " + W6, (0, 2)), (6, "01 " + W6, (0, 3)), ("excluded", "optional"), ((7, 6), (6, 6))),
    ("V1", (6, "02 04 05 13 14 15 23 25", (0, 2)), (6, "02 04 05 13 14 15 23 25", (0, 5)), ("excluded", "required"),
     ((7, 6), (6, 7))),
)
# three labels in one V1 fibre: at n = 6 as listed, at n >= 7 with the anchor replaced by a path
TRIPLE_6 = (("01 02 04 05 12 13 15 23 34", None, (0, 2)), ("01 02 04 05 12 14 15 23 34", None, (0, 4)),
            ("01 02 03 05 12 15 23 24 34", None, (0, 3)))
TRIPLE_7 = (("02 03 04 13 14 15 25 35", "13", (1, 5)), ("01 03 04 13 14 23 25 45", "01", (0, 4)),
            ("02 04 05 12 15 23 34 45", "04", (0, 5)))
# one matrix, excluded and required, at every n >= 6
SAME_MATRIX = ("01 03 05 13 14 23 24 25", "24", (0, 1), (0, 3))
# all three contrasts at every n >= 9
PAIRS_9 = (
    ((W6 + " 01", "23", (0, 2), "excluded"), (W6 + " 01", "23", (0, 3), "optional")),
    (("01 02 14 15 23 24 34 35 45", "01", (1, 5), "optional"), ("01 04 05 12 13 15 23 34 35", "12", (0, 5), "required")),
    (("02 04 05 13 14 15 23 25", "14", (0, 2), "excluded"), ("02 04 05 13 14 15 23 25", "13", (0, 5), "required")),
)

A = cheap(4, "01 02 03 12 13 23")
B = cheap(4, "01 03 12 13 23")
E = (0, 1)
OFF = cheap(5, "01 02 12 13 14")            # passes the evaluator's own check, but its optimum is 6, not 5
OFF_E = (0, 1)


def with_cell(c, i, j, v, mirror=True):
    return tuple(tuple(v if (a, b) == (i, j) or mirror and (b, a) == (i, j) else c[a][b] for b in range(len(c)))
                 for a in range(len(c)))


def ones(n):
    return tuple(tuple(int(i != j) for j in range(n)) for i in range(n))


def put(r, i, v):
    return r[:i] + (v,) + r[i + 1:]


C0, E0 = cheap(*WITNESSES[4][1][:2]), WITNESSES[4][1][2]
D0, F0 = cheap(*WITNESSES[4][2][:2]), WITNESSES[4][2][2]
R0 = receipt(C0, E0, D0, F0, "V1", WITNESSES[4][3])


def verify(r=R0, c=C0, e=E0, d=D0, f=F0, tier="V1"):
    return chk.verify_obstruction(c, e, d, f, tier, r)


MATRICES = {                                # name: (refusal, matrix)
    "a list is no matrix": ("MATRIX", list(A)), "three cities": ("MATRIX", ones(3)), "17 cities": ("MATRIX", ones(17)),
    "the last row a list": ("ROWS", A[:3] + (list(A[3]),)), "the last row longer": ("ROWS", A[:3] + (A[3] + (0,),)),
    "a float cost": ("EXACT_COST", with_cell(A, 2, 3, F1)), "a negative cost": ("EXACT_COST", with_cell(A, 2, 3, -1)),
    "a bool cost": ("EXACT_COST", with_cell(A, 2, 3, True)),
    "the last diagonal entry": ("DIAGONAL", with_cell(A, 3, 3, 1)),
    "asymmetric in the last row": ("ASYMMETRY", with_cell(A, 3, 2, 2, False)),
}
EDGES = {
    "a list is no edge": [0, 1], "three ends": (0, 1, 2), "no end": (), "a loop is no edge": (1, 1), "reversed": (1, 0),
    "negative": (-1, 1), "too large": (0, 4), "a bool first end": (False, 1), "a bool last end": (0, True),
}
RECEIPTS = {                                # name: (refusal, call)
    "a list": ("ENVELOPE", lambda: verify(list(R0))), "nine parts": ("ENVELOPE", lambda: verify(R0 + (0,))),
    "version 2": ("VERSION", lambda: verify(put(R0, 0, 2))), "version True": ("VERSION", lambda: verify(put(R0, 0, True))),
    "tier V2": ("TIER", lambda: verify(tier="V2")), "tier a subclass": ("TIER", lambda: verify(tier=Text("V1"))),
    "another tier bound": ("BIND_TIER", lambda: verify(put(R0, 1, "V0"))),
    "the tier bound as a subclass": ("BIND_TIER", lambda: verify(put(R0, 1, Text("V1")))),
    "the first matrix not bound": ("BIND_MATRIX", lambda: verify(put(R0, 2, chk.matrix_key(A)))),
    "the second matrix not bound": ("BIND_MATRIX", lambda: verify(put(R0, 4, chk.matrix_key(A)))),
    "the first key a subclass": ("BIND_MATRIX", lambda: verify(put(R0, 2, Text(R0[2])))),
    "the second key a subclass": ("BIND_MATRIX", lambda: verify(put(R0, 4, Text(R0[4])))),
    "the first edge not bound": ("BIND_EDGE", lambda: verify(put(R0, 3, (0, 4)))),
    "the second edge not bound": ("BIND_EDGE", lambda: verify(put(R0, 5, (0, 4)))),
    "a bound loop": ("EDGE", lambda: verify(put(R0, 3, (0, 0)))),
    "the vector a list": ("VECTOR_TYPE", lambda: verify(put(R0, 6, list(R0[6])))),
    "a bool in the vector": ("VECTOR_TYPE", lambda: verify(put(R0, 6, put(R0[6], 1, True)))),
    "another last coordinate": ("VECTOR_VALUE", lambda: verify(put(R0, 6, R0[6][:-1] + (Fraction(1, 4),)))),
    "the labels a list": ("LABEL_TYPE", lambda: verify(put(R0, 7, list(R0[7])))),
    "three labels": ("LABEL_TYPE", lambda: verify(put(R0, 7, R0[7] + ("required",)))),
    "an unknown last label": ("LABEL_TYPE", lambda: verify(put(R0, 7, ("excluded", "free")))),
    "a label of a subclass": ("LABEL_TYPE", lambda: verify(put(R0, 7, ("excluded", Text("optional"))))),
    "labels in the other order": ("LABEL_VALUE", lambda: verify(put(R0, 7, R0[7][::-1]))),
    "another fibre": ("NOT_EQUAL", lambda: verify(receipt(C0, E0, D0, (1, 3), "V1", R0[7]), f=(1, 3))),
    "outside the evaluator's domain": ("VOCAB_DOMAIN", lambda: verify(
        put(put(R0, 2, chk.matrix_key(with_cell(C0, 1, 2, 3))), 6, R0[6]), c=with_cell(C0, 1, 2, 3))),
    "one label twice": ("SAME_LABEL", lambda: verify(receipt(C0, E0, C0, E0, "V1", ("excluded",) * 2), d=C0, f=E0)),
    "optimum above n": ("ATLAS_STRATUM", lambda: verify(
        receipt(OFF, OFF_E, OFF, OFF_E, "V1", ("required",) * 2), OFF, OFF_E, OFF, OFF_E)),
}


class Obstruction(unittest.TestCase):
    def refused(self, tag, call, *args):
        with self.assertRaisesRegex(chk.ObstructionRefused, "^" + tag + "$"):
            call(*args)

    def test_six_witnesses(self):
        for tier, (n, x, e), (m, y, f), labels, minima in WITNESSES:
            with self.subTest(tier=tier, labels=labels):
                c, d = cheap(n, x), cheap(m, y)
                self.assertEqual((every_tour(c)[e], every_tour(d)[f]), minima)
                self.assertEqual(tuple(map(label, minima)), labels)
                v = voc.features(c, e, tier)
                self.assertEqual(len(v), {"V0": 25, "V1": 48}[tier])
                self.assertEqual(chk.verify_obstruction(c, e, d, f, tier, receipt(c, e, d, f, tier, labels)),
                                 (tier, v, labels, minima))

    def family(self, members, n):
        ms = [(cheap(n, text, anchor), e) for text, anchor, e in members]
        self.assertEqual(len({voc.features(c, e, "V1") for c, e in ms}), 1, n)
        return [chk.conditional_minima(c, e) for c, e in ms]

    def test_three_labels_in_one_fibre(self):
        self.assertEqual(self.family(TRIPLE_6, 6), [(7, 6), (6, 6), (6, 7)])
        for n in (7, 8, 9, 11):
            self.assertEqual(self.family(TRIPLE_7, n), [(n + 1, n), (n, n), (n, n + 1)])

    def test_families_at_larger_sizes(self):
        text, anchor, e, f = SAME_MATRIX
        for n in (6, 7, 8, 9):
            self.assertEqual(self.family(((text, anchor, e), (text, anchor, f)), n), [(n + 1, n), (n, n + 1)])
        for n in (9, 10):
            for pair in PAIRS_9:
                got = self.family([x[:3] for x in pair], n)
                self.assertEqual([label(m) for m in got], [x[3] for x in pair])
                self.assertEqual([min(m) for m in got], [n, n])

    def test_census_floors_and_constant_coordinates(self):
        """Every 1/2-cost matrix on 4, 5 and 6 cities: the minimum sizes, the error floors and the effective counts."""
        floors, admitted, seen, total = [], [], [], {}
        for n in (4, 5, 6):
            E_n, fibres = tuple(combinations(range(n), 2)), ({}, {})
            count = 0
            for mask in range(1 << len(E_n)):
                es = {e for k, e in enumerate(E_n) if mask >> k & 1}
                if any(sum(i in e for e in es) < 2 for i in range(n)):
                    continue                # a cost-one tour needs two cost-one edges at each city
                c = tuple(tuple(0 if i == j else 1 if (min(i, j), max(i, j)) in es else 2 for j in range(n))
                          for i in range(n))
                best, labels = chk.all_labels(c)
                if best != n:
                    continue
                count += 1
                for e, v in zip(E_n, voc.vectors(c, "V1")):
                    for k, key in enumerate((v[:25], v)):
                        t = fibres[k].setdefault(key, [0, 0, 0])
                        t[LABELS.index(labels[e])] += 1
            admitted.append(count)
            floors.append(tuple(sum(sum(t) - max(t) for t in d.values()) for d in fibres))
            # contrasts inside a fibre: (excluded, optional), (excluded, required), (optional, required), all three
            seen.append(tuple(tuple(sum(all(t[i] for i in s) for t in d.values()) > 0
                                    for s in ((0, 1), (0, 2), (1, 2), (0, 1, 2))) for d in fibres))
            total[n] = (sum(map(sum, fibres[1].values())), sum(t[0] for t in fibres[1].values()), set(fibres[1]))
        self.assertEqual(admitted, [10, 218, 10078])
        self.assertEqual([total[n][0] for n in (4, 5, 6)], [60, 2180, 151170])
        self.assertEqual(floors, [(0, 0), (120, 16), (15960, 9848)])
        none, last, every = (False,) * 4, (False, False, True, False), (True,) * 4
        self.assertEqual(seen, [(none, none), (last, last), (every, every)])
        self.assertEqual(sum(total[n][1] for n in (4, 5, 6)), 71938)

        def narrow(keys, width, values):
            """How many of the first `width` coordinates take exactly `values` values over these feature tuples."""
            return sum(len({k[i] for k in keys}) == values for i in range(width))
        everything = total[4][2] | total[5][2] | total[6][2]
        self.assertEqual((narrow(everything, 25, 1), narrow(everything, 48, 1)), (2, 5))
        self.assertEqual((narrow(everything, 25, 2), narrow(everything, 48, 2)), (11, 14))
        self.assertEqual((narrow(total[6][2], 25, 1), narrow(total[6][2], 48, 1)), (5, 10))

    def test_labels_against_every_tour(self):
        rnd = random.Random(20)
        for k in range(60):
            n = 4 + k % 3
            costs = ((1, 2), (1, 2, 3), (0, Fraction(1, 2), 1, 5))[k // 3 % 3]
            c = [[0] * n for _ in range(n)]
            for i, j in combinations(range(n), 2):
                c[i][j] = c[j][i] = rnd.choice(costs)
            c = tuple(map(tuple, c))
            truth = every_tour(c)
            self.assertEqual(chk.all_labels(c), (min(truth[(0, 1)]), {e: label(v) for e, v in truth.items()}))
            for e, v in truth.items():
                self.assertEqual(chk.conditional_minima(c, e), v)

    def test_matrix_and_edge_refusals(self):
        for name, (tag, c) in MATRICES.items():
            with self.subTest(name=name):
                self.refused(tag, chk.matrix_key, c)
                self.refused(tag, chk.all_labels, c)
        for name, e in EDGES.items():
            with self.subTest(name=name):
                self.refused("EDGE", chk.conditional_minima, A, e)
                self.refused("EDGE", chk.cohort_floor, ((A, (e,)),), "V0")
        self.assertEqual(chk.matrix_key(B), "obstruction-costs-v1\n0,1,2,1\n1,0,1,1\n2,1,0,1\n1,1,1,0")
        self.assertEqual(chk.matrix_key(ones(16)).count("\n"), 16)
        self.assertEqual(chk.matrix_key(with_cell(B, 0, 1, Fraction(1))), chk.matrix_key(B))

    def test_receipt_refusals(self):
        self.assertEqual(verify()[2], ("excluded", "optional"))
        for name, (tag, call) in RECEIPTS.items():
            with self.subTest(name=name):
                self.refused(tag, call)

    def test_tour_refusals(self):
        self.assertEqual(chk.verified_tour_price(B, (2, 0, 1, 3)), 5)
        for t in ([0, 1, 2, 3], (0, 1, 2), (0, 1, 2, 3, 0), (False, 1, 2, 3), (0, 2, 3, True)):
            self.refused("TOUR_SHAPE", chk.verified_tour_price, B, t)
        for t in ((0, 1, 2, 2), (0, 1, 2, 4), (3, 3, 3, 3)):
            self.refused("TOUR_PERMUTATION", chk.verified_tour_price, B, t)

    def test_either_side_outside_the_stratum(self):
        """The evaluator is replaced here, so that both sides have one vector whatever the matrices are."""
        v = (Fraction(2), Fraction(1, 2))
        with mock.patch.object(chk, "features", return_value=v):
            for c, d in ((OFF, A), (A, OFF)):
                r = (1, "V0", chk.matrix_key(c), E, chk.matrix_key(d), E, v, ("required", "optional"))
                self.refused("ATLAS_STRATUM", chk.verify_obstruction, c, E, d, E, "V0", r)
        for bad in ([2], (2, True), (True, 2)):
            for pair in ((bad, v), (v, bad)):
                with mock.patch.object(chk, "features", side_effect=pair):
                    r = (1, "V0", chk.matrix_key(A), E, chk.matrix_key(B), E, v, ("optional", "required"))
                    self.refused("VOCAB_OUTPUT", chk.verify_obstruction, A, E, B, E, "V0", r)
            with mock.patch.object(chk, "features", return_value=bad):
                self.refused("VOCAB_OUTPUT", chk.cohort_floor, ((A, (E,)),), "V0")

    def test_cohort_floor(self):
        for tier in ("V2", Text("V0"), None):
            self.refused("TIER", chk.cohort_floor, ((A, (E,)),), tier)
        self.refused("ATLAS_STRATUM", chk.cohort_floor, ((OFF, (OFF_E,)),), "V0")
        self.refused("VOCAB_DOMAIN", chk.cohort_floor, ((with_cell(A, 2, 3, Fraction(1, 2)), ()), (ones(4), (E,)),
                                                        (with_cell(ones(5), 3, 4, 3), (E,))), "V0") \
            if chk.all_labels(with_cell(A, 2, 3, Fraction(1, 2)))[0] == 4 else None
        both = ((C0, (E0, F0)), (C0, (E0,)), (A, (E,)))
        got = chk.cohort_floor(both, "V1")
        self.assertEqual((got["rows"], got["classes"], got["mixed"], got["unavoidable"], got["fraction"]),
                         (4, 2, 1, 1, Fraction(1, 4)))
        self.assertEqual(got["labels"], {"excluded": 2, "optional": 2, "required": 0})
        for pair in ((0, 1), (0, 2), (1, 2)):       # each two labels in one fibre count as mixed
            ms = [(cheap(6, TRIPLE_6[k][0]), (TRIPLE_6[k][2],)) for k in pair]
            got = chk.cohort_floor(ms, "V1")
            self.assertEqual((got["classes"], got["mixed"], got["unavoidable"]), (1, 1, 1))


if __name__ == "__main__":
    unittest.main()
