"""Targeted KR-Q controls; brute adjacency depends on no quotient code."""
from collections import Counter
import inspect
from itertools import permutations, product
import json
from math import factorial, prod
from pathlib import Path
import unittest
from unittest.mock import patch

from skeinlab import krylov_orbit_check as checker
from skeinlab.krylov_orbit import propose_krylov_orbit


def raw_row(parts, labels):
    """List the oriented R cycles and measure B-union types on original vertices."""
    pairs = []
    a = 0
    for k in parts:
        pairs.extend((a + 2 * i + 1, a + 2 * ((i + 1) % k))
                     for i in range(k))
        a += 2 * k
    counts = Counter()
    partner = [0] * a
    for order in permutations(pairs[1:]):
        for directions in product((0, 1), repeat=len(order)):
            prev = pairs[0][1]
            for edge, direction in zip(order, directions):
                endpoint = edge[direction]
                partner[prev] = endpoint
                partner[endpoint] = prev
                prev = edge[1 - direction]
            partner[prev] = pairs[0][0]
            partner[pairs[0][0]] = prev
            seen = set()
            p = []
            for x in range(a):
                if x in seen:
                    continue
                y, k = x, 0
                while True:
                    b = y ^ 1
                    seen.update((y, b))
                    y = partner[b]
                    k += 1
                    if y == x:
                        break
                p.append(k)
            counts[tuple(sorted(p))] += 1
    return tuple(counts[q] for q in labels)


class OrbitChecks(unittest.TestCase):
    def test_controls_and_orbit_totals(self):
        for t in range(2, 13, 2):
            a, counts, q = propose_krylov_orbit(t)
            out = checker.check_krylov_orbit(t, a, counts, q)
            self.assertEqual(out["rank"], 9933 if t == 12 else prod(range(1, t, 2)))
            self.assertEqual(out["kernel_dimension"], 462 if t == 12 else 0)
            self.assertEqual(sum(counts), out["N"])
            self.assertEqual(set(map(sum, a)), {out["D"]})
            for i, row in enumerate(a):
                for j, count in enumerate(row):
                    self.assertEqual(counts[i] * count, counts[j] * a[j][i])

    def test_pinned_twelve(self):
        stored = json.loads((Path(__file__).resolve().parents[1] /
                            "results/a6a/matchings-rank-t12.json").read_text())
        args = propose_krylov_orbit(12)
        out = checker.check_krylov_orbit(12, *args)
        for key in ("N", "D", "q0", "u0", "rank", "kernel_dimension"):
            self.assertEqual(out[key], int(stored["check"][key]), key)
        self.assertEqual(args[2], tuple(map(int, stored["q"])))
        self.assertEqual(out["degree"], stored["degree"])  # degree of xq
        self.assertEqual(out["types"], stored["types"])
        # Counts the represented full-matrix support; not a claim it was walked.
        self.assertEqual(out["D"] * out["N"], stored["check"]["entries_checked"])

    def test_raw_uncompressed_cycle_rows(self):
        for n in range(1, 7):
            labels, a, counts = checker.contraction_rows(n)
            self.assertEqual(tuple(raw_row(p, labels) for p in labels), a)
            self.assertEqual(sum(counts), prod(range(1, 2 * n, 2)))
            self.assertEqual(set(map(sum, a)), {2 ** (n - 1) * factorial(n - 1)})

    @staticmethod
    def controls():
        a, counts, q = propose_krylov_orbit(4)
        wrong_a = ((a[0][0] + 1,) + a[0][1:],) + a[1:]
        wrong_counts = (counts[0] + 1,) + counts[1:]
        wrong_q = (q[0] + 1,) + q[1:]
        return {
            "T": (True, a, counts, q),
            "S": (4, ((False,) + a[0][1:],) + a[1:], counts, q),
            "Q0": (4, a, counts, (0,) + q[1:]),
            "D": (4, a, counts, q),
            "A": (4, wrong_a, counts, q),
            "O": (4, a, wrong_counts, q),
            "K": (4, a, counts, wrong_q),
        }

    def assert_refusal(self, check, key, args):
        labels, a, counts = checker.contraction_rows(2)
        perturb = ((a[0][0] + 1,) + a[0][1:],) + a[1:]
        with patch.object(checker, "contraction_rows", return_value=(labels, perturb, counts)) \
                if key == "D" else patch.object(checker, "contraction_rows", checker.contraction_rows):
            with self.assertRaisesRegex(ValueError, "^" + key + ":"):
                check(*args)

    def test_negative_controls(self):
        for key, args in self.controls().items():
            with self.subTest(refusal=key):
                self.assert_refusal(checker.check_krylov_orbit, key, args)

    def test_single_refusal_deletions(self):
        from re import subn
        source = inspect.getsource(checker.check_krylov_orbit)
        for key, args in self.controls().items():
            with self.subTest(deleted=key):
                mutant, count = subn(r'raise ValueError\("' + key + r':[^"\n]*"\)', 'pass', source)
                self.assertEqual(count, 1)
                namespace = dict(checker.__dict__)
                exec(compile(mutant, "<KRQ refusal deletion>", "exec"), namespace)
                with patch.dict(namespace, {"contraction_rows": checker.contraction_rows}):
                    if key == "D":
                        labels, a, counts = checker.contraction_rows(2)
                        a = ((a[0][0] + 1,) + a[0][1:],) + a[1:]
                        namespace["contraction_rows"] = lambda n: (labels, a, counts)
                    with self.assertRaises((AssertionError, ValueError, IndexError,
                                            TypeError, ZeroDivisionError)):
                        # The same negative test must fail on the mutant,
                        # even if a later guard raises a different refusal.
                        self.assert_refusal(namespace["check_krylov_orbit"], key, args)


if __name__ == "__main__":
    unittest.main()
