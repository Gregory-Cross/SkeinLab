"""Tests for card A06: state matrices, a-vectors, the two new parameters, exactness claims, A6 stages."""
import contextlib
import io
import os
import shutil
import tempfile
import unittest
from itertools import combinations

import run_all
from skeinlab import states as ST
from skeinlab.census import enumerate_census
from skeinlab.claims import load, make_claim
from skeinlab.graphs import BGraph, glue, make_mgraph
from skeinlab.linalg import certify_rank
from skeinlab.params import PARAM_BY_NAME, maximal_independent_sets, perfect_codes
from skeinlab.report import ScopeRefused, check_scope, overclaims
from skeinlab.status import StatusReader


def quiet_main(argv):
    with contextlib.redirect_stdout(io.StringIO()):
        return run_all.main(argv)


def tree_bytes(d):
    out = {}
    for base, _, files in os.walk(d):
        for name in files:
            path = os.path.join(base, name)
            with open(path, "rb") as fh:
                out[os.path.relpath(path, d).replace("\\", "/")] = fh.read()
    return out


def cycle(n):
    return make_mgraph(n, [(i, (i + 1) % n) for i in range(n)])


def path(n):
    return make_mgraph(n, [(i, i + 1) for i in range(n - 1)])


def brute(g, kind):
    """Literal enumeration over every vertex subset of the underlying simple graph."""
    adj = [set() for _ in range(g.n)]
    for a, b in g.edges:
        if a != b:
            adj[a].add(b)
            adj[b].add(a)
    count = 0
    for r in range(g.n + 1):
        for S in combinations(range(g.n), r):
            S = set(S)
            if kind == "mis":
                ok = all(not (adj[v] & S) for v in S) and all(adj[v] & S for v in range(g.n) if v not in S)
            else:
                ok = all(len((adj[v] | {v}) & S) == 1 for v in range(g.n))
            count += ok
    return count


class Parameters(unittest.TestCase):
    def test_hand_values(self):
        self.assertEqual(maximal_independent_sets(path(3)), 2)       # {1}, {0, 2}
        self.assertEqual(maximal_independent_sets(cycle(4)), 2)
        self.assertEqual(maximal_independent_sets(cycle(5)), 5)
        self.assertEqual(maximal_independent_sets(make_mgraph(3, [])), 1)
        self.assertEqual(perfect_codes(path(3)), 1)                  # {1}
        self.assertEqual(perfect_codes(cycle(4)), 0)
        self.assertEqual(perfect_codes(cycle(6)), 3)                 # {0, 3}, {1, 4}, {2, 5}
        self.assertEqual(perfect_codes(make_mgraph(3, [])), 1)

    def test_parallel_edges_count_once(self):
        double = make_mgraph(3, [(0, 1), (0, 1), (1, 2)])
        self.assertEqual(maximal_independent_sets(double), maximal_independent_sets(path(3)))
        self.assertEqual(perfect_codes(double), perfect_codes(path(3)))

    def test_against_literal_enumeration(self):
        for n in range(1, 6):
            pairs = list(combinations(range(n), 2))
            for mask in range(0, 1 << len(pairs), 3):
                g = make_mgraph(n, [pairs[i] for i in range(len(pairs)) if mask >> i & 1])
                self.assertEqual(maximal_independent_sets(g), brute(g, "mis"), g)
                self.assertEqual(perfect_codes(g), brute(g, "pc"), g)


class StateMatrices(unittest.TestCase):
    EXPECTED = {"hamiltonian-cycles": ([2, 3, 8], [2, 3, 8]),
                "maximal-independent-sets": ([3, 9, 27], [3, 9, 27]),
                "perfect-codes": ([3, 11, 48], [3, 11, 48])}

    def test_ranks(self):
        for name, (q, f2) in self.EXPECTED.items():
            sf, wf, _ = ST.target(name)
            for k in (1, 2, 3):
                W = wf(k, sf(k))
                self.assertEqual(certify_rank(W, None)["rank"], q[k - 1], (name, k))
                self.assertEqual(certify_rank(W, 2)["rank"], f2[k - 1], (name, k))

    def test_hamiltonian_k4_gf2_drop(self):
        W = ST.ham_w(4, ST.ham_states(4))
        self.assertEqual((certify_rank(W, None)["rank"], certify_rank(W, 2)["rank"]), (29, 28))

    def test_blocks_cover_and_split(self):
        for name in ST.TARGETS:
            sf, wf, _ = ST.target(name)
            W = wf(3, sf(3))
            b = ST.blocks(W)
            self.assertEqual(sorted(x for c in b for x in c), list(range(len(W))))
            where = {x: i for i, c in enumerate(b) for x in c}
            self.assertTrue(all(W[i][j] == 0 for i in range(len(W)) for j in range(len(W)) if where[i] != where[j]))

    def test_factorisation_on_census_pairs(self):
        for name in ST.TARGETS:
            sf, wf, af = ST.target(name)
            fn = PARAM_BY_NAME[name][0]
            for k in (1, 2, 3):
                states = sf(k)
                idx = {s: i for i, s in enumerate(states)}
                W = wf(k, states)
                C = enumerate_census(k, 4)[::2]
                A = [af(g, idx) for g in C]
                for i in range(len(C)):
                    for j in range(i, len(C)):
                        pred = sum(A[i][x] * W[x][y] * A[j][y] for x in range(len(states)) if A[i][x]
                                   for y in range(len(states)) if A[j][y])
                        self.assertEqual(pred, fn(glue(C[i], C[j])), (name, k, i, j))

    def test_factorisation_fails_for_another_parameter(self):
        # a negative control: Hamiltonian a-vectors and W do not reproduce perfect matchings
        sf, wf, af = ST.target("hamiltonian-cycles")
        fn = PARAM_BY_NAME["perfect-matchings"][0]
        states = sf(2)
        idx = {s: i for i, s in enumerate(states)}
        W = wf(2, states)
        C = enumerate_census(2, 4)
        A = [af(g, idx) for g in C]
        bad = sum(1 for i in range(len(C)) for j in range(len(C))
                  if sum(A[i][x] * W[x][y] * A[j][y] for x in range(len(states)) for y in range(len(states)))
                  != fn(glue(C[i], C[j])))
        self.assertGreater(bad, 0)

    def test_hamiltonian_witnesses_are_unit_vectors(self):
        for k in (1, 2, 3, 4):
            states = ST.ham_states(k)
            idx = {s: i for i, s in enumerate(states)}
            for i, g in enumerate(ST.ham_witnesses(k, states)):
                a = ST.ham_avector(g, idx)
                self.assertEqual(a, [1 if j == i else 0 for j in range(len(states))], (k, i))

    def test_mis_witnesses_span(self):
        for k in (1, 2, 3):
            idx = {s: i for i, s in enumerate(ST.mis_states(k))}
            A = [ST.mis_avector(g, idx) for g in ST.mis_witnesses(k)]
            self.assertEqual(certify_rank(A, None)["rank"], 3 ** k)
            self.assertEqual(certify_rank(A, 2)["rank"], 3 ** k)

    def test_perfect_code_avector_by_hand(self):
        # k = 1, one pendant interior vertex x: S = {b} (b in S), S = {x} (b dominated by the interior)
        idx = {s: i for i, s in enumerate(ST.pc_states(1))}
        a = ST.pc_avector(BGraph(1, 2, ((0, 1),)), idx)
        want = [0] * 3
        want[idx[(ST.PC_IN,)]] = 1
        want[idx[(ST.PC_INT,)]] = 1
        self.assertEqual(a, want)

    def test_state_counts(self):
        # sum over p of C(k, p) (p + 2)^(k - p), Hamiltonian 2 + sum_j C(k, 2j) 2^(k - 2j) (2j - 1)!!
        self.assertEqual([len(ST.pc_states(k)) for k in (1, 2, 3, 4)], [3, 11, 48, 241])
        self.assertEqual([len(ST.ham_states(k)) for k in (1, 2, 3, 4)], [2, 3, 8, 29])


class ExactClaims(unittest.TestCase):
    EV = {"code_version": "x", "command": "x", "inputs": {}, "outputs": {}, "checker": "x"}

    def test_at_most_is_a_bound(self):
        self.assertFalse(overclaims("the connection rank is at most 12"))
        self.assertFalse(overclaims("the connection rank is at least 12"))
        self.assertTrue(overclaims("the connection rank is 12"))

    def test_exact_claim_must_rest_on_both_bounds(self):
        formal = {"type": "a6-exact-rank", "applies_to": "s", "lower_bound_claim": "L", "upper_bound_claim": "U",
                  "rank": 3}
        text = "the connection rank is exactly 3"
        good = make_claim(formal, text, "s", "computed", self.EV, rests_on=["L", "U"])
        check_scope(good)
        for rests in (["L"], ["U"], []):
            with self.assertRaises(ScopeRefused):
                check_scope(make_claim(formal, text, "s", "computed", self.EV, rests_on=rests))
        with self.assertRaises(ScopeRefused):   # the other A6 types may not state a value
            check_scope(make_claim(dict(formal, type="a6-rank-bounds"), text, "s", "computed", self.EV,
                                   rests_on=["L", "U"]))


class Stages(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dir = tempfile.mkdtemp(prefix="skeinlab-a6-")
        cls.out = os.path.join(cls.dir, "run")
        cls.code = quiet_main(["--config", "small", "--out", cls.out])
        cls.full = tree_bytes(cls.out)
        cls.recs = load(os.path.join(cls.out, "claims.jsonl"))
        cls.reader = StatusReader(cls.recs)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.dir)

    def of(self, t, ms=None):
        return [r for r in self.recs if r["statement"]["formal"]["type"] == t
                and (ms is None or r["statement"]["formal"].get("milestone") == ms)]

    def read(self, r):
        return self.reader.read_statement(r["statement_id"]).value

    def test_run_and_readings(self):
        self.assertEqual(self.code, 0)
        for t in ("a6-factorisation", "a6-factorisation-control", "a6-state-matrix-rank", "a6-realisability"):
            rs = self.of(t)
            self.assertTrue(rs, t)
            self.assertEqual({self.read(r) for r in rs}, {"yes"}, t)

    def test_exact_ranks(self):
        got = {}
        for r in self.of("a6-exact-rank"):
            f = r["statement"]["formal"]
            self.assertEqual(self.read(r), "yes")
            got[(f["target"], f["field"], f["k"])] = f["rank"]
        for k, (q, f2) in enumerate(((2, 2), (3, 3), (8, 8), (29, 28), (112, 102)), 1):
            self.assertEqual(got[("hamiltonian-cycles", "Q", k)], q)
            self.assertEqual(got[("hamiltonian-cycles", "GF(2)", k)], f2)
        for k in (1, 2, 3, 4):
            self.assertEqual(got[("maximal-independent-sets", "Q", k)], 3 ** k)
            self.assertEqual(got[("maximal-independent-sets", "GF(2)", k)], 3 ** k)
        for k, r in ((1, 3), (2, 11), (3, 48)):
            self.assertEqual(got[("perfect-codes", "Q", k)], r)

    def test_milestones_keep_a3_a5_apart(self):
        from skeinlab.holdout import read_log
        looks = [e["split"].split(":")[0] for e in read_log(os.path.join(self.out, "holdout_log.jsonl"))
                 if e["event"] == "look"]
        for ms in ("a6b", "a6c"):
            self.assertEqual(looks.count(ms + "-new"), 4)
            self.assertEqual(looks.count(ms + "-instances"), 1)
        self.assertEqual(looks.count("a5-new"), 4)
        self.assertEqual(looks.count("instances"), 1)
        planted = [r for r in self.of("identity") if r["statement"]["formal"].get("milestone")
                   and r["statement"]["formal"]["planted"]]
        self.assertEqual(planted, [])
        self.assertEqual(self.of("identity-comparison", "A6b"), [])

    def test_stage_rerun_is_byte_identical(self):
        d = os.path.join(self.dir, "stage")
        shutil.copytree(self.out, d)
        self.assertEqual(quiet_main(["--config", "small", "--out", d, "--stage", "A6b"]), 0)
        self.assertEqual(tree_bytes(d), self.full)


if __name__ == "__main__":
    unittest.main()
