import ast
import copy
import os
import random
import unittest
from itertools import permutations

from skeinlab.linalg import P_LARGE, certify_rank
from skeinlab.linalg_check import bareiss_det_int, bareiss_det_mod, check_certificate, is_prime_u64

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)


def leibniz(A):
    n = len(A)
    total = 0
    for perm in permutations(range(n)):
        inv = sum(1 for i in range(n) for j in range(i + 1, n) if perm[i] > perm[j])
        prod = 1
        for i in range(n):
            prod *= A[i][perm[i]]
        total += -prod if inv % 2 else prod
    return total


def rand_matrix(rng, n, m, lo=-3, hi=3):
    return [[rng.randint(lo, hi) for _ in range(m)] for _ in range(n)]


class Determinants(unittest.TestCase):
    def test_bareiss_matches_leibniz(self):
        rng = random.Random(3)
        for _ in range(200):
            n = rng.randint(0, 5)
            A = rand_matrix(rng, n, n)
            self.assertEqual(bareiss_det_int(A), leibniz(A))
            for p in (2, 3, 7, P_LARGE):
                self.assertEqual(bareiss_det_mod(A, p), leibniz(A) % p)

    def test_singular_and_pivoting(self):
        self.assertEqual(bareiss_det_int([[0, 1], [1, 0]]), -1)
        self.assertEqual(bareiss_det_int([[1, 2], [2, 4]]), 0)
        self.assertEqual(bareiss_det_mod([[1, 1], [1, 3]], 2), 0)

    def test_primality(self):
        self.assertTrue(is_prime_u64(P_LARGE))
        self.assertTrue(is_prime_u64(2))
        self.assertFalse(is_prime_u64(2 ** 61 + 1))
        self.assertFalse(is_prime_u64(561))
        # card D8-1 (outside review, finding M11): composites whose least factor exceeds every trial base (41), so
        # only the Miller-Rabin rounds refuse them; 3215031751 = 151 * 751 * 28351 is a strong pseudoprime to the
        # bases 2, 3, 5 and 7. Beside them, primes the rounds must keep.
        for n in (2 ** 32 + 1, 3215031751, 2 ** 59 - 1, 2 ** 23 - 1):
            self.assertFalse(is_prime_u64(n), n)
        for n in (2 ** 31 - 1, 2 ** 61 - 1, 1000000007):
            self.assertTrue(is_prime_u64(n), n)

    def test_q_minor_mod_prime_and_fallback(self):
        from skeinlab.linalg_check import CHECK_PRIME, det_nonzero_q
        self.assertEqual(det_nonzero_q([[2, 1], [1, 3]]), (True, "det mod 2^31-1 nonzero"))
        # det = CHECK_PRIME: zero residue, nonzero integer: the exact fallback must accept it
        self.assertEqual(det_nonzero_q([[CHECK_PRIME]]), (True, "exact integer Bareiss"))
        self.assertFalse(det_nonzero_q([[1, 2], [2, 4]])[0])
        T = [[CHECK_PRIME, 0], [0, 1]]
        ok, why = check_certificate(T, certify_rank(T, None), None)
        self.assertTrue(ok, why)
        self.assertIn("exact integer Bareiss", why)


class Certificates(unittest.TestCase):
    def certify_and_check(self, T, p, expect=None):
        cert = certify_rank(T, p)
        ok, why = check_certificate(T, cert, p)
        self.assertTrue(ok, why)
        if expect is not None:
            self.assertEqual(cert["rank"], expect)
        return cert

    def test_known_ranks(self):
        self.certify_and_check([[1, 2], [2, 4]], None, 1)
        self.certify_and_check([[0, 0], [0, 0]], None, 0)
        self.certify_and_check([[1, 0, 0], [0, 1, 0], [0, 0, 1]], None, 3)
        self.certify_and_check([[1, 1], [1, 3]], None, 2)
        self.certify_and_check([[1, 1], [1, 3]], 2, 1)
        self.certify_and_check([[2, 4], [6, 8]], 2, 0)
        self.certify_and_check([[1, 1], [1, 3]], P_LARGE, 2)

    def test_rank_mod_p_below_rank_over_q(self):
        T = [[P_LARGE, 0], [0, 1]]
        self.assertEqual(certify_rank(T, P_LARGE)["rank"], 1)
        cert = self.certify_and_check(T, None, 2)
        self.assertIn("exact rational elimination", cert["method"])

    def test_seeded_low_rank_products(self):
        rng = random.Random(5)
        for _ in range(40):
            n, m, r = rng.randint(1, 12), rng.randint(1, 12), rng.randint(0, 5)
            A = rand_matrix(rng, n, r)
            B = rand_matrix(rng, r, m)
            T = [[sum(A[i][t] * B[t][j] for t in range(r)) for j in range(m)] for i in range(n)]
            for p in (None, 2, P_LARGE):
                cert = self.certify_and_check(T, p)
                self.assertLessEqual(cert["rank"], r)


class NegativeControls(unittest.TestCase):
    T = [[1, 2], [2, 4], [1, 0], [3, 2]]

    def good(self, p=None):
        cert = certify_rank(self.T, p)
        ok, why = check_certificate(self.T, cert, p)
        self.assertTrue(ok, why)
        self.assertEqual(cert["rank"], 2)
        return cert

    def test_corrupted_minor_index(self):
        cert = self.good()
        bad = copy.deepcopy(cert)
        # rows 0 and 1 are proportional: the minor on them is singular
        bad["minor_rows"] = [0, 1]
        ok, why = check_certificate(self.T, bad, None)
        self.assertFalse(ok)
        self.assertIn("determinant is 0", why)

    def test_duplicate_or_out_of_range_index(self):
        cert = self.good()
        for rows in ([0, 0], [0, 9], [-1, 0]):
            bad = copy.deepcopy(cert)
            bad["minor_rows"] = rows
            self.assertFalse(check_certificate(self.T, bad, None)[0], rows)

    def test_wrong_coefficient(self):
        for p in (None, P_LARGE):
            cert = self.good(p)
            bad = copy.deepcopy(cert)
            i, cs = bad["coefficients"][0]
            cs[0] = "7/3" if p is None else (cs[0] + 1) % p
            ok, why = check_certificate(self.T, bad, p)
            self.assertFalse(ok, p)
            self.assertIn("does not recombine", why)

    def test_inflated_rank(self):
        cert = self.good()
        bad = copy.deepcopy(cert)
        x = next(i for i in range(4) if i not in cert["minor_rows"])
        bad["rank"] = 3
        self.assertFalse(check_certificate(self.T, bad, None)[0])
        bad["minor_rows"] = cert["minor_rows"] + [x]
        self.assertFalse(check_certificate(self.T, bad, None)[0])  # only 2 columns

    def test_missing_row_and_bad_format(self):
        cert = self.good()
        bad = copy.deepcopy(cert)
        bad["coefficients"] = bad["coefficients"][1:]
        self.assertFalse(check_certificate(self.T, bad, None)[0])
        bad = copy.deepcopy(cert)
        bad["coefficients"][0][1][0] = "0.5"
        ok, why = check_certificate(self.T, bad, None)
        self.assertFalse(ok)
        self.assertIn("form a or a/b", why)

    def test_wrong_field(self):
        cert = self.good(P_LARGE)
        bad = copy.deepcopy(cert)
        bad["p"] = 2 ** 61 + 1
        bad["field"] = "GF(" + str(bad["p"]) + ")"
        self.assertFalse(check_certificate(self.T, bad, bad["p"])[0])


class Independence(unittest.TestCase):
    def test_checker_does_not_import_linalg(self):
        path = os.path.join(ROOT, "skeinlab", "linalg_check.py")
        with open(path, encoding="utf-8") as fh:
            tree = ast.parse(fh.read())
        names = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                names += [a.name for a in node.names]
            elif isinstance(node, ast.ImportFrom):
                names.append((node.module or "") + ":" + ",".join(a.name for a in node.names))
        self.assertFalse([n for n in names if "linalg" in n or "skeinlab" in n or n.startswith(":")], names)


if __name__ == "__main__":
    unittest.main()
