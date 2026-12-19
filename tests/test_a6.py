"""Tests for card A06: state matrices, a-vectors, the two new parameters, exactness claims, A6 stages."""
import contextlib
import io
import os
import shutil
import tempfile
import unittest
from itertools import combinations

import run_all
from tests import gate_stand_in
from skeinlab import states as ST
from skeinlab.census import enumerate_census
from skeinlab.claims import load, make_claim
from skeinlab.graphs import BGraph, glue, make_mgraph
from skeinlab.linalg import certify_rank
from skeinlab.params import PARAM_BY_NAME, maximal_independent_sets, perfect_codes
from skeinlab.report import ScopeRefused, check_scope, overclaims
from skeinlab.status import StatusReader

H1, H2 = "1" * 64, "ab" * 32      # well-formed SHA-256 strings for the proof-kind rules
_SAVED_GADGET_PIECE = ST.pc_gadget_piece


def _same_gadget_piece(k, s):
    """pc_gadget_piece's values from other code (test_source_digest_follows_the_helpers)."""
    return _SAVED_GADGET_PIECE(k, s)


def quiet_main(argv, gate=None):
    """run_all.main without its output; card S1-R4: with `gate` (from proof_gate), A6's proofs read as reviewed at
    those gate values (tests/gate_stand_in.py)."""
    with contextlib.redirect_stdout(io.StringIO()), gate_stand_in.reviewed(gate or {}):
        return run_all.main(argv)


A6_PROOFS = ("a6-factorisation-lemma", "a6-realisability-proof", "a6-krylov-rank-lemma",      # card A6-R4: Lemma KR
             "a6-krylov-orbit-lemma")                                                          # card 0007: Lemma KR-Q


def proof_gate(recs):
    """Card S1-R4: {proof id: gate values} of A6's proofs in recs (a proof's id is "A6:" and its scope)."""
    return gate_stand_in.harvest(("A6:" + r["scope"], r["evidence"]["bound"]) for r in recs
                                 if r["statement"]["formal"]["type"] in A6_PROOFS)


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

    def test_perfect_code_dfs_equals_enumeration(self):
        for k in (1, 2, 3):
            idx = {s: i for i, s in enumerate(ST.pc_states(k))}
            for g in enumerate_census(k, 5)[::5]:
                self.assertEqual(ST.pc_avector_dfs(g, idx), ST.pc_avector(g, idx), (k, g))

    def test_perfect_code_gadget_witnesses_are_unit_vectors(self):
        # card A06-R1 (optional item): one piece per state with that state's unit vector
        for k in (1, 2, 3, 4):
            states = ST.pc_states(k)
            idx = {s: i for i, s in enumerate(states)}
            for i, g in enumerate(ST.pc_witnesses(k, states)):
                unit = [1 if j == i else 0 for j in range(len(states))]
                self.assertEqual(ST.pc_avector_dfs(g, idx), unit, (k, i))
                if k <= 2:
                    self.assertEqual(ST.pc_avector(g, idx), unit, (k, i))

    def test_perfect_code_gadgets_alone(self):
        idx = {s: i for i, s in enumerate(ST.pc_states(1))}
        for name, x in (("S", ST.PC_IN), ("int", ST.PC_INT), ("0", ST.PC_NONE)):
            g = BGraph(1, 1 + ST.PC_GADGET_SIZE[name], ST.PC_GADGETS[name])
            want = [0, 0, 0]
            want[idx[(x,)]] = 1
            self.assertEqual(ST.pc_avector(g, idx), want, name)

    def test_perfect_code_state_count_egf(self):
        # |S_k| = sum_p C(k, p) (p + 2)^(k - p) has e.g.f. F = exp(G), G = x (2 + e^x) (OEIS A367874).
        # In e.g.f. coefficients (n! [x^n]), G has g_1 = 3 and g_m = m for m >= 2, and F' = G' F gives
        # f_0 = 1, f_{n+1} = sum_i C(n, i) g_{i+1} f_{n-i}: integers only.
        N = 8
        C = [[1]]
        for n in range(1, N + 1):
            C.append([1] + [C[n - 1][i - 1] + C[n - 1][i] for i in range(1, n)] + [1])
        g = [0, 3] + [m for m in range(2, N + 1)]
        coeffs = [1]
        for n in range(N - 1):
            coeffs.append(sum(C[n][i] * g[i + 1] * coeffs[n - i] for i in range(n + 1)))
        formula = [sum(C[k][p] * (p + 2) ** (k - p) for p in range(k + 1)) for k in range(N)]
        self.assertEqual(coeffs, formula)
        self.assertEqual(formula[1:7], [3, 11, 48, 241, 1358, 8445])
        self.assertEqual([len(ST.pc_states(k)) for k in (1, 2, 3, 4, 5)], formula[1:6])

    def test_mutation_controls(self):
        # review REVIEW-A6 idea: each wrong rule must fail the census factorisation check
        def fails(name, k, Wmod):
            sf, wf, af = ST.target(name)
            fn = PARAM_BY_NAME[name][0]
            states = sf(k)
            idx = {s: i for i, s in enumerate(states)}
            W = Wmod(wf(k, states), states)
            C = enumerate_census(k, 4)
            A = [af(g, idx) for g in C]
            n = len(states)
            return sum(1 for i in range(len(C)) for j in range(len(C))
                       if sum(A[i][x] * W[x][y] * A[j][y] for x in range(n) if A[i][x] for y in range(n) if A[j][y])
                       != fn(glue(C[i], C[j])))

        def drop(pred):
            def f(W, states):
                return [[0 if pred(s, t) else W[a][b] for b, t in enumerate(states)] for a, s in enumerate(states)]
            return f
        self.assertGreater(fails("hamiltonian-cycles", 2, drop(lambda s, t: s[0] == "P" and t[0] == "P")), 0)
        self.assertGreater(fails("hamiltonian-cycles", 1, drop(lambda s, t: {s[0], t[0]} == {"E", "C"})), 0)
        self.assertGreater(fails("perfect-codes", 2, drop(lambda s, t: any(a == b and a >= 0 for a, b in zip(s, t)))), 0)
        self.assertGreater(fails("maximal-independent-sets", 1, drop(lambda s, t: {s[0], t[0]} == {"D", "N"})), 0)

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
        # card A6-R4: the bounds are named in the evidence, and the statement names no claim
        formal = {"type": "a6-exact-rank", "applies_to": "s", "rank": 3, "lemma_statement": "stmt:lemma"}
        ev = dict(self.EV, lower_bound_claim="L", upper_bound_claim="U")
        text = "the connection rank is exactly 3"
        good = make_claim(formal, text, "s", "computed", ev,
        gives="yes", rests_on=["L", "U"], assumptions=["stmt:lemma"])
        check_scope(good)
        for rests in (["L"], ["U"], []):
            with self.assertRaises(ScopeRefused):
                check_scope(make_claim(formal, text, "s", "computed", ev, gives="yes", rests_on=rests,
                                       assumptions=["stmt:lemma"]))
        with self.assertRaises(ScopeRefused):   # A6-I1: the lemma must be an assumption
            check_scope(make_claim(formal, text, "s", "computed", ev, gives="yes", rests_on=["L", "U"]))
        with self.assertRaises(ScopeRefused):   # the other A6 types may not state a value
            check_scope(make_claim(dict(formal, type="a6-rank-bounds"), text, "s", "computed", ev, gives="yes",
                                   rests_on=["L", "U"], assumptions=["stmt:lemma"]))
        with self.assertRaises(ScopeRefused):   # without the bounds named in its evidence
            check_scope(make_claim(formal, text, "s", "computed", self.EV, gives="yes", rests_on=["L", "U"],
                                   assumptions=["stmt:lemma"]))
        with self.assertRaises(ScopeRefused):   # card A6-R4: a statement that names a claim
            check_scope(make_claim(dict(formal, lower_bound_claim="L"), text, "s", "computed", ev, gives="yes",
                                   rests_on=["L", "U"], assumptions=["stmt:lemma"]))

    def test_bounds_must_assume_the_lemma(self):
        # A6-R2 (A6R1-N3): the state-matrix and bounds claims too
        for t in ("a6-state-matrix-rank", "a6-rank-bounds", "a6-realisability-proof"):
            formal = {"type": t, "applies_to": "s", "target": "perfect-codes", "lemma_statement": "stmt:lemma"}
            text = "the connection rank is at most 3"
            check_scope(make_claim(formal, text, "s", "computed", self.EV, gives="yes", assumptions=["stmt:lemma"]))
            with self.assertRaises(ScopeRefused):
                check_scope(make_claim(formal, text, "s", "computed", self.EV, gives="yes"))
            with self.assertRaises(ScopeRefused):
                check_scope(make_claim({k: v for k, v in formal.items() if k != "lemma_statement"}, text, "s",
                                       "computed", self.EV, gives="yes", assumptions=["stmt:lemma"]))

    def test_lemma_must_be_the_targets_own(self):
        from skeinlab.report import check_lemma_targets
        ev = dict(self.EV, review="R", review_sha256={"R": H1}, bound={"p": H1}, reviewed={"p": H1})
        lemma = make_claim({"type": "a6-factorisation-lemma", "applies_to": "lemma:x", "target": "hamiltonian-cycles"},
                           "lemma", "lemma:x", "proof", ev, gives="yes")
        bound = {"type": "a6-rank-bounds", "applies_to": "s", "lemma_statement": lemma["statement_id"]}
        ok = make_claim(dict(bound, target="hamiltonian-cycles"), "t", "s", "computed", self.EV, gives="yes",
                        assumptions=[lemma["statement_id"]])
        check_lemma_targets([lemma, ok])
        bad = make_claim(dict(bound, target="perfect-codes"), "t", "s", "computed", self.EV, gives="yes",
                         assumptions=[lemma["statement_id"]])
        with self.assertRaises(ScopeRefused):
            check_lemma_targets([lemma, bad])

    def test_proof_kind_rules(self):
        from skeinlab.claims import ClaimError
        f = {"type": "a6-factorisation-lemma", "applies_to": "lemma:x", "target": "t"}
        rv = {"review": "R", "review_sha256": {"R": H1}}
        make_claim(f, "x", "lemma:x", "proof", dict(self.EV, bound={"p": H1}, reviewed={"p": H1}, **rv), gives="yes")
        with self.assertRaises(ClaimError):     # yes while the bound bytes differ
            make_claim(f, "x", "lemma:x", "proof", dict(self.EV, bound={"p": H2}, reviewed={"p": H1}, **rv),
            gives="yes")
        make_claim(f, "x", "lemma:x", "proof", dict(self.EV, bound={"p": H2}, reviewed={"p": H1}, stop="differs", **rv),
                   gives="unknown")
        with self.assertRaises(ClaimError):     # no named review
            make_claim(f, "x", "lemma:x", "proof", dict(self.EV, bound={"p": H1}, reviewed={"p": H1}), gives="yes")
        with self.assertRaises(ClaimError):     # never "no"
            make_claim(f, "x", "lemma:x", "proof", dict(self.EV, bound={"p": H1}, reviewed={"p": H1}, **rv), gives="no")
        # A6-R3 (nit A6R2-N1): the review file's SHA-256 is required, every hash is 64 lowercase hex, and
        # bound and reviewed name the same objects
        with self.assertRaises(ClaimError):
            make_claim(f, "x", "lemma:x", "proof", dict(self.EV, review="R", bound={"p": H1}, reviewed={"p": H1}),
            gives="yes")
        for bad in (None, "a", H2.upper(), H2[:63], H2 + "0", "g" * 64):
            with self.assertRaises(ClaimError):
                make_claim(f, "x", "lemma:x", "proof", dict(self.EV, bound={"p": bad}, reviewed={"p": bad}, **rv),
                gives="yes")
            with self.assertRaises(ClaimError):
                make_claim(f, "x", "lemma:x", "proof", dict(self.EV, bound={"p": H1}, reviewed={"p": H1},
                                                           review="R", review_sha256={"R": bad}), gives="yes")
        with self.assertRaises(ClaimError):
            make_claim(f, "x", "lemma:x", "proof", dict(self.EV, bound={"p": H2, "q": H1}, reviewed={"p": H1},
                                                       stop="differs", **rv), gives="unknown")


class Stages(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dir = tempfile.mkdtemp(prefix="skeinlab-a6-")
        # card S1-R4: a first run as shipped, whose A6 proofs read "re-review"; then A6 again with the gate values
        # that run bound given back, as if a review had read those bytes
        cls.first = os.path.join(cls.dir, "first")
        cls.code_first = quiet_main(["--config", "small", "--out", cls.first])
        cls.first_recs = load(os.path.join(cls.first, "claims.jsonl"))
        cls.gate = proof_gate(cls.first_recs)
        cls.out = os.path.join(cls.dir, "run")
        shutil.copytree(cls.first, cls.out)
        cls.code = quiet_main(["--config", "small", "--out", cls.out, "--stage", "A6a"], cls.gate)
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

    def test_until_a_review_reads_the_gate_the_proofs_read_re_review(self):
        """Card S1-R4: the shipped state. No review read A6's code version and inputs, so each A6 proof gives unknown
        and asks for a new review, and every claim resting on one reads unknown, never no."""
        self.assertEqual(self.code_first, 0)
        reader = StatusReader(self.first_recs)
        proofs = [r for r in self.first_recs if r["statement"]["formal"]["type"] in A6_PROOFS]
        self.assertEqual(len(proofs), len(self.gate))
        self.assertEqual(sorted(self.gate), sorted(["A6:" + r["scope"] for r in self.of("a6-factorisation-lemma")] +
                                                   ["A6:proof:realisability:perfect-codes:every-k",
                                                    "A6:" + run_all.A6R4_SCOPE, "A6:" + run_all.KRQ_SCOPE]))
        for r in proofs:
            if r["statement"]["formal"]["type"] in ("a6-krylov-rank-lemma", "a6-krylov-orbit-lemma"):
                # card A6-R4: never reviewed, so a conjecture until a review is entered in the gate file
                self.assertEqual((r["kind"], r["gives"]), ("conjecture", "unknown"))
                self.assertIn("awaits its independent review", r["evidence"]["stop"])
            else:
                self.assertEqual((r["kind"], r["gives"]), ("proof", "unknown"))
                self.assertTrue(r["evidence"]["stop"].startswith("re-review: the stage's code_version and inputs "
                                                                 "differ"), r["evidence"]["stop"])
            self.assertEqual(r["evidence"]["bound"]["code_version"], run_all.stage_version("A6a"))
        for t in ("a6-exact-rank", "a6-state-matrix-rank"):
            rs = [r for r in self.first_recs if r["statement"]["formal"]["type"] == t]
            self.assertTrue(rs, t)
            self.assertEqual({reader.read_statement(r["statement_id"]).value for r in rs}, {"unknown"}, t)

    def test_the_report_shows_the_orbit_certificate(self):
        """Card 0007: REPORT.md renders Lemma KR-Q, its controls and its look, and calls the theorem proved."""
        text = self.full["REPORT.md"].decode("utf-8")
        for part in ("Lemma KR-Q statement (kind proof, card 0007): reads yes", "Controls (card 0007):",
                     "Held-out test (card 0007): \"Over Q, the matchings connectivity matrix H_14",
                     "gives rank 114114 and kernel dimension 21021", "not a new rank formula"):
            self.assertIn(part, text)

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
        for k, r in ((1, 3), (2, 11), (3, 48), (4, 241)):
            self.assertEqual(got[("perfect-codes", "Q", k)], r)
            self.assertEqual(got[("perfect-codes", "GF(2)", k)], r)

    def test_lemmas_are_assumed(self):
        lemmas = {r["statement"]["formal"]["target"]: r for r in self.of("a6-factorisation-lemma")}
        self.assertEqual(sorted(lemmas), sorted(ST.TARGETS))
        self.assertEqual({self.read(r) for r in lemmas.values()}, {"yes"})
        sids = {r["statement_id"] for r in lemmas.values()}
        for t in ("a6-exact-rank", "a6-rank-bounds", "a6-state-matrix-rank"):
            for r in self.of(t):
                self.assertEqual(len(r["assumptions"]), 1, t)
                self.assertIn(r["assumptions"][0], sids, t)
        for r in self.of("a6-exact-rank"):
            self.assertIn("given the factorisation lemma", r["statement"]["text"])
            ev = r["statement"]["formal"]["factorisation_evidence"]
            self.assertTrue(ev == "witness table only" or set(ev.split(" + ")) <=
                            {"census pairs", "sample pairs", "basis table", "witness table"}, ev)

    def gate_reads(self, name):
        d = os.path.join(self.dir, name)
        shutil.copytree(self.out, d)
        self.assertEqual(quiet_main(["--config", "small", "--out", d, "--stage", "A6c"], self.gate), 0)
        recs = load(os.path.join(d, "claims.jsonl"))
        reader = StatusReader(recs)
        pc = [r for r in recs if r["statement"]["formal"].get("milestone") == "A6c"]
        lemma = [r for r in pc if r["statement"]["formal"]["type"] == "a6-factorisation-lemma"]
        self.assertEqual([reader.read_statement(r["statement_id"]).value for r in lemma], ["unknown"])
        for t in ("a6-exact-rank", "a6-state-matrix-rank", "a6-realisability-proof"):
            rs = [r for r in pc if r["statement"]["formal"]["type"] == t]
            self.assertTrue(rs)
            self.assertNotIn("yes", {reader.read_statement(r["statement_id"]).value for r in rs}, t)
        rb = [r for r in pc if r["statement"]["formal"]["type"] == "a6-rank-bounds"]     # present only where not exact
        self.assertNotIn("yes", {reader.read_statement(r["statement_id"]).value for r in rb})

    def test_lemma_gate_on_the_proof_bytes(self):
        # a proof file that differs from the reviewed bytes turns the lemma, and every bound it supports, to unknown
        saved = run_all.A6_REVIEWED_PROOF_SHA256
        try:
            run_all.A6_REVIEWED_PROOF_SHA256 = "0" * 64
            self.gate_reads("gate-proof")
        finally:
            run_all.A6_REVIEWED_PROOF_SHA256 = saved

    def test_lemma_gate_on_the_definitions(self):
        # A6-R2 (A6R1-N1): so do definitions that differ from what the review read
        saved = dict(run_all.A6_REVIEWED_DEFINITIONS)
        try:
            run_all.A6_REVIEWED_DEFINITIONS["perfect-codes"] = "0" * 64
            self.gate_reads("gate-defs")
        finally:
            run_all.A6_REVIEWED_DEFINITIONS.clear()
            run_all.A6_REVIEWED_DEFINITIONS.update(saved)

    def test_lemma_gate_on_a_real_definition(self):
        # A6-R3 (finding A6R2-I1): the reviewer's smallest escape from the by-value probe. The changed
        # perfect-code rule also accepts an interior vertex outside S with 3 S-neighbours, all interior.
        # It changes the a-vector of a 5-vertex piece at k = 1 but no probe value, so only the source
        # binding sees it; the lemma, its exact ranks, its upper bounds and the realisability statement
        # must leave yes.
        import inspect
        src = inspect.getsource(ST.pc_avector_dfs)
        old = "            return cnt == 1\n"
        self.assertEqual(src.count(old), 1)
        ns = dict(vars(ST))
        # card S1-R2: source_digest refuses a function with no source file, so the mutation is compiled from a file
        text = src.replace(old, "            return cnt == 1 or (cnt == 3 and all(w >= k for w in adj[v] if inS[w]))\n")
        path = os.path.join(self.dir, "mutated_pc_avector_dfs.py")
        with open(path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
        exec(compile(text, path, "exec"), ns)
        mutated, saved = ns["pc_avector_dfs"], ST.pc_avector_dfs
        piece = BGraph(1, 5, ((1, 2), (1, 3), (1, 4)))
        index = {s: i for i, s in enumerate(ST.pc_states(1))}
        self.assertNotEqual(mutated(piece, index), saved(piece, index))
        try:
            ST.pc_avector_dfs = mutated
            self.assertEqual(run_all.definitions_digest("perfect-codes"),
                             run_all.A6_REVIEWED_DEFINITIONS["perfect-codes"])      # the probe misses it
            self.assertNotEqual(run_all.definition_sources("perfect-codes")[0],
                                run_all.A6_REVIEWED_SOURCES["perfect-codes"])
            self.gate_reads("gate-real-definition")
        finally:
            ST.pc_avector_dfs = saved

    def test_source_digest_follows_the_helpers(self):
        # A6-R3: the source binding reaches the helpers and constants the definitions use, and is stable
        digest, parts = run_all.definition_sources("perfect-codes")
        self.assertEqual(run_all.definition_sources("perfect-codes"), (digest, parts))
        for p in ("skeinlab.states.pc_states", "skeinlab.states.pc_w", "skeinlab.states.pc_avector_dfs",
                  "skeinlab.states._pc_pair_ok", "value:skeinlab.states.PC_IN", "outside:itertools.product"):
            self.assertIn(p, parts)
        self.assertIn("skeinlab.graphs.BGraph", run_all.gadget_sources()[1])
        self.assertIn("value:skeinlab.states.PC_GADGETS", run_all.gadget_sources()[1])
        self.assertIn("skeinlab.tsp.perfect_matchings", run_all.definition_sources("hamiltonian-cycles")[1])
        saved = ST.pc_gadget_piece
        try:
            ST.pc_gadget_piece = _same_gadget_piece           # same values, different code
            self.assertNotEqual(run_all.gadget_sources()[0], run_all.A6_REVIEWED_GADGET_SOURCES)
            ST.pc_gadget_piece = lambda k, s: saved(k, s)      # card S1-R1: a closure is refused outright
            with self.assertRaises(run_all.StageRefused):
                run_all.gadget_sources()
        finally:
            ST.pc_gadget_piece = saved
        self.assertEqual(run_all.gadget_sources()[0], run_all.A6_REVIEWED_GADGET_SOURCES)

    def test_lemmas_are_proofs_bound_to_definitions(self):
        for r in self.of("a6-factorisation-lemma"):
            self.assertEqual(r["kind"], "proof")
            name = r["statement"]["formal"]["target"]
            self.assertEqual(r["evidence"]["bound"], r["evidence"]["reviewed"])
            self.assertIn(run_all.definitions_digest(name), r["evidence"]["bound"].values())

    def test_realisability_proof(self):
        # A6-R2 (coordinator, new idea 1): the every-k perfect-code sentence rests on a proof statement
        rs = self.of("a6-realisability-proof")
        self.assertEqual(len(rs), 1)
        r = rs[0]
        self.assertEqual((r["kind"], r["statement"]["formal"]["milestone"], self.read(r)), ("proof", "A6c", "yes"))
        self.assertEqual(r["evidence"]["bound"], r["evidence"]["reviewed"])
        bound = r["evidence"]["bound"]
        self.assertEqual(bound["handoffs/A6-R1.md"], run_all.A6_REVIEWED_REALISABILITY_SHA256)
        self.assertIn(run_all.gadgets_digest(), bound.values())
        lemma = [x for x in self.of("a6-factorisation-lemma") if x["statement"]["formal"]["target"] == "perfect-codes"]
        self.assertEqual(r["assumptions"], [lemma[0]["statement_id"]])
        with open(os.path.join(self.out, "REPORT.md"), encoding="utf-8") as fh:
            self.assertIn("Realisability statement for perfect-codes, every k (kind proof): reads yes", fh.read())

    def test_realisability_gate_on_the_gadgets(self):
        # gadget definitions that differ from what REVIEW-A6-R1 read turn the realisability statement to
        # unknown, while the factorisation lemma still reads yes
        saved = run_all.A6_REVIEWED_GADGETS
        d = os.path.join(self.dir, "gate-gadgets")
        shutil.copytree(self.out, d)
        try:
            run_all.A6_REVIEWED_GADGETS = "0" * 64
            self.assertEqual(quiet_main(["--config", "small", "--out", d, "--stage", "A6c"], self.gate), 0)
        finally:
            run_all.A6_REVIEWED_GADGETS = saved
        recs = load(os.path.join(d, "claims.jsonl"))
        reader = StatusReader(recs)
        pc = [x for x in recs if x["statement"]["formal"].get("milestone") == "A6c"]
        got = {x["statement"]["formal"]["type"]: reader.read_statement(x["statement_id"]).value for x in pc
               if x["statement"]["formal"]["type"] in ("a6-factorisation-lemma", "a6-realisability-proof")}
        self.assertEqual(got, {"a6-factorisation-lemma": "yes", "a6-realisability-proof": "unknown"})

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
        self.assertEqual(quiet_main(["--config", "small", "--out", d, "--stage", "A6b"], self.gate), 0)
        self.assertEqual(tree_bytes(d), self.full)


if __name__ == "__main__":
    unittest.main()
