"""Tests for card A04: exhaustive A3 held-out set, the R1-N4 injected test, and A4 (H_t)."""
import contextlib
import io
import os
import shutil
import tempfile
import unittest
from itertools import combinations

import run_all
from skeinlab import identities as I
from skeinlab import tsp
from skeinlab.canon import canon_bgraph
from skeinlab.census import burnside_count
from skeinlab.claims import load
from skeinlab.linalg import certify_rank
from skeinlab.linalg_check import check_certificate
from skeinlab.status import StatusReader


def quiet_main(argv):
    with contextlib.redirect_stdout(io.StringIO()):
        return run_all.main(argv)


class TempDir(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="skeinlab-a4-")

    def tearDown(self):
        shutil.rmtree(self.dir)


def readings(recs, t, kind=None):
    reader = StatusReader(recs)
    return {reader.read_statement(r["statement_id"]).value for r in recs
            if r["statement"]["formal"]["type"] == t and (kind is None or r["kind"] == kind)}


class ExhaustiveInstances(unittest.TestCase):
    def test_counts_match_burnside(self):
        for n in (4, 5, 6):
            new = I.fresh_instances(n)
            self.assertEqual(len(new), burnside_count(2, n) - burnside_count(2, n - 1), n)
            self.assertEqual(len(set(new)), len(new))
            self.assertTrue(all(g.n == n and g.k == 2 for g in new))

    def test_canon_fixed2_agrees_with_the_brute_force_classes(self):
        n = 5
        pairs = list(combinations(range(n), 2))
        a, b = {}, {}
        for mask in range(1 << len(pairs)):
            edges = [pairs[j] for j in range(len(pairs)) if mask >> j & 1]
            a.setdefault(canon_bgraph(2, n, tuple(edges)), set()).add(I.canon_fixed2(n, edges))
            b.setdefault(I.canon_fixed2(n, edges), set()).add(canon_bgraph(2, n, tuple(edges)))
        self.assertTrue(all(len(v) == 1 for v in a.values()))
        self.assertTrue(all(len(v) == 1 for v in b.values()))


class FrozenInputsInjected(TempDir):
    def _run_with(self, alter):
        real = run_all.basis_block

        def patched(vt, R, p):
            R2, M2 = real(vt, R, p)
            return alter(R2, M2)

        run_all.basis_block = patched
        try:
            return quiet_main(["--config", "small", "--out", self.dir])
        finally:
            run_all.basis_block = real

    def _check(self, code):
        self.assertEqual(code, 1)
        recs = load(os.path.join(self.dir, "claims.jsonl"))
        self.assertEqual(readings(recs, "fresh-prediction"), {"unknown"})
        stops = {r["evidence"].get("stop") for r in recs
                 if r["statement"]["formal"]["type"] == "fresh-prediction" and r["kind"] == "computed"}
        self.assertEqual(stops, {"R or M differs from the frozen values"})

    def test_altered_M_reads_unknown_and_fails_the_run(self):
        def alter(R, M):
            if M:
                M = [row[:] for row in M]
                M[0][0] += 1
            else:
                R = R + [0]
            return R, M
        self._check(self._run_with(alter))

    def test_altered_R_reads_unknown_and_fails_the_run(self):
        self._check(self._run_with(lambda R, M: (list(reversed(R)) + [10 ** 6], M)))


class MatchingsMatrix(unittest.TestCase):
    def test_sizes(self):
        self.assertEqual([len(tsp.perfect_matchings(t)) for t in (2, 4, 6, 8)], [1, 3, 15, 105])

    def test_one_cycle_against_union_find(self):
        def cycles(t, a, b):
            parent = list(range(t))

            def find(x):
                while parent[x] != x:
                    x = parent[x]
                return x
            for x, y in list(a) + list(b):
                parent[find(x)] = find(y)
            return len({find(x) for x in range(t)})
        for t in (4, 6):
            ms = tsp.perfect_matchings(t)
            for a in ms:
                for b in ms:
                    self.assertEqual(tsp.one_cycle(t, a, b), cycles(t, a, b) == 1)

    def test_two_choice_count(self):
        for t in (2, 4, 6, 8):
            self.assertEqual(sum(1 for m in tsp.perfect_matchings(t) if tsp.two_choice(m)), 2 ** (t // 2 - 1))
        self.assertTrue(tsp.two_choice(((0, 2), (1, 4), (3, 5))))
        self.assertFalse(tsp.two_choice(((0, 3), (1, 2), (4, 5))))

    def test_h4_is_j_minus_i(self):
        ms, H = tsp.matrix(4)
        self.assertEqual(H, [[0, 1, 1], [1, 0, 1], [1, 1, 0]])
        c = certify_rank(H, 2)
        self.assertTrue(check_certificate(H, c, 2)[0])
        self.assertEqual(c["rank"], 2)


class SmallRunA4(TempDir):
    def test_small_run(self):
        self.assertEqual(quiet_main(["--config", "small", "--out", self.dir]), 0)
        recs = load(os.path.join(self.dir, "claims.jsonl"))
        ranks = {(r["statement"]["formal"]["t"], r["statement"]["formal"]["field"]): r["statement"]["formal"]["rank"]
                 for r in recs if r["statement"]["formal"]["type"] == "matrix-rank"}
        self.assertEqual((ranks[(4, "GF(2)")], ranks[(6, "GF(2)")]), (2, 4))
        self.assertEqual(readings(recs, "a4-finish-check"), {"yes"})
        self.assertEqual(readings(recs, "a4-basis"), {"yes"})
        self.assertEqual(readings(recs, "heldout-census"), {"yes"})
        ups = [r for r in recs if r["statement"]["formal"]["type"] == "identity-upto"]
        self.assertTrue(ups)
        self.assertTrue(all(r["kind"] == "enumerated-with-coverage" for r in ups))


if __name__ == "__main__":
    unittest.main()
