import random
import unittest

from skeinlab import algebra as A
from skeinlab.census import enumerate_census
from skeinlab.graphs import glue, make_mgraph
from skeinlab.linalg import certify_rank
from skeinlab.linalg_check import check_certificate, det_nonzero_q
from skeinlab.params import PARAMS, hamiltonian_cycles
from skeinlab.tables import ValueCache, as_mgraph, build_value_table, product, project


def sym_low_rank(rng, n, r, lo=-3, hi=3):
    A_ = [[rng.randint(lo, hi) for _ in range(r)] for _ in range(n)]
    return [[sum(A_[i][t] * A_[j][t] for t in range(r)) for j in range(n)] for i in range(n)]


class Split(unittest.TestCase):
    def test_split_is_a_partition_and_deterministic(self):
        C = enumerate_census(2, 5)
        d, h = A.split(C)
        self.assertEqual(sorted(d + h), list(range(len(C))))
        self.assertEqual((d, h), A.split(list(C)))
        self.assertTrue(0 < len(h) < len(d))


class Prediction(unittest.TestCase):
    def setUp(self):
        self.rng = random.Random(9)

    def basis(self, T, disc):
        D = [[T[i][j] for j in disc] for i in disc]
        cert = certify_rank(D, None)
        self.assertTrue(check_certificate(D, cert, None)[0])
        return [disc[x] for x in cert["basis_rows"]]

    def test_gram_block_of_basis_rows_is_nonsingular(self):
        for _ in range(30):
            n, r = self.rng.randint(2, 12), self.rng.randint(1, 5)
            T = sym_low_rank(self.rng, n, r)
            R = self.basis(T, list(range(n)))
            if R:
                self.assertTrue(det_nonzero_q([[T[a][b] for b in R] for a in R])[0])

    def test_low_rank_predicts_exactly(self):
        T = sym_low_rank(self.rng, 30, 4)
        disc, held = list(range(24)), list(range(24, 30))
        R = self.basis(T, disc)
        res = A.prediction_check(T, R, held, disc)
        self.assertEqual(res["failures_HH"] + res["failures_HD"], 0)
        self.assertEqual(res["pairs_HH"], 6 * 7 // 2)
        self.assertEqual(res["pairs_HD_nontrivial"] + res["pairs_HD_trivial"], 6 * 24)

    def test_perturbed_entry_is_caught(self):
        T = sym_low_rank(self.rng, 30, 4)
        T[27][28] += 1
        T[28][27] += 1
        disc, held = list(range(24)), list(range(24, 30))
        res = A.prediction_check(T, self.basis(T, disc), held, disc)
        self.assertEqual(res["failures_HH"], 1)

    def test_full_rank_fails_and_hd_is_trivial(self):
        n = 20
        T = [[0] * n for _ in range(n)]
        for i in range(n):
            for j in range(i, n):
                T[i][j] = T[j][i] = self.rng.randint(0, 999)
        disc, held = list(range(15)), list(range(15, 20))
        R = self.basis(T, disc)
        self.assertEqual(len(R), 15)
        res = A.prediction_check(T, R, held, disc)
        self.assertGreater(res["failures_HH"], 0)
        self.assertEqual(res["pairs_HD_nontrivial"], 0)
        # modular path: failures are proved the same way, agreements are only "unproved"
        old = A.EXACT_R_MAX
        A.EXACT_R_MAX = 0
        try:
            res2 = A.prediction_check(T, R, held, disc)
        finally:
            A.EXACT_R_MAX = old
        self.assertEqual(res2["failures_HH"] + res2["unproved_HH"], res2["pairs_HH"])
        self.assertEqual(res2["failures_HH"], res["failures_HH"])


class AlgebraAndRefutation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.C = enumerate_census(2, 4)
        cls.cache = ValueCache(PARAMS)
        cls.vt = build_value_table(cls.cache, cls.C, cls.C)

    def test_cache_matches_direct_evaluation(self):
        for name, fn, _ in PARAMS:
            p = [n for n, _, _ in PARAMS].index(name)
            for i in range(0, len(self.C), 7):
                for j in range(0, len(self.C), 5):
                    self.assertEqual(self.vt[i][j][p], fn(glue(self.C[i], self.C[j])), name)

    def test_colouring_algebra(self):
        p = 1  # proper-colourings-q3
        T = project(self.vt, p)
        disc, _ = A.split(self.C)
        D = [[T[i][j] for j in disc] for i in disc]
        R = [disc[x] for x in certify_rank(D, None)["basis_rows"]]
        d, N, fails = A.structure_constants(self.cache, p, [self.C[b] for b in R], R, T, disc,
                                            [self.C[x] for x in disc])
        self.assertEqual(fails, [])
        self.assertTrue(A.commutative(N))
        self.assertTrue(A.associative(N)[0])

    def test_associativity_check_can_fail(self):
        # constants of a non-associative 2-dim algebra: e0 e0 = e1, e1 e0 = e0 e1 = e1 e1 = e0
        N = [[[0, 1], [1, 0]], [[1, 0], [1, 0]]]
        self.assertFalse(A.associative(N)[0])
        self.assertFalse(A.commutative([[[1, 0], [0, 1]], [[1, 1], [0, 1]]]))

    def test_refutation_pair(self):
        p = 1
        T = project(self.vt, p)
        g1, g2, h, val = A.refutation_pair(self.cache, p, self.C, T)
        fn = PARAMS[p][1]
        self.assertEqual(fn(as_mgraph(self.C[g1])), val)
        self.assertEqual(fn(as_mgraph(self.C[g2])), val)
        self.assertNotEqual(T[g1][h], T[g2][h])

    def test_product_keeps_boundary(self):
        G = self.C[5]
        P = product(G, G)
        self.assertEqual(P.k, 2)
        self.assertEqual(P.n, 2 * G.n - 2)


class HamiltonianPrune(unittest.TestCase):
    def test_bowtie_has_no_hamiltonian_cycle(self):
        bowtie = make_mgraph(5, [(0, 1), (1, 2), (0, 2), (2, 3), (3, 4), (2, 4)])
        self.assertEqual(hamiltonian_cycles(bowtie), 0)


if __name__ == "__main__":
    unittest.main()
