"""Tests for card B1-build (Track B, milestone B1; B1-DESIGN.md section 8): generators, the tour checker, the
exact solvers, every certificate checker with mutation controls that must be refused, the lemmas on data, the
exact LP, the labels, the controls, the store readings, the held-out protocol and the independence of the
checkers."""
import ast
import contextlib
import io
import os
import random
import shutil
import tempfile
import time
import unittest
from fractions import Fraction
from itertools import permutations

import run_all
from tests import gate_stand_in
from skeinlab import census as CEN
from skeinlab import tspbounds as TB
from skeinlab import tspcheck as TC
from skeinlab import tspexact as TX
from skeinlab import tspinst as TI
from skeinlab import trackb as TRACKB
from skeinlab.canon import canon_bgraph
from skeinlab.claims import Store, load, make_claim
from skeinlab.holdout import HeldOut, HoldoutError, read_log
from skeinlab.report import build_report, unknown_statements
from skeinlab.status import StatusReader
from skeinlab.util import code_version

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SALT = "test"
RNG_SEED = 20261216


_SAVED_CHECK_POTENTIAL = TC.check_potential


def _same_values_other_code(c, s, g):
    """check_potential's values from other code (test_lemma_probe_is_stable_and_sensitive)."""
    return _SAVED_CHECK_POTENTIAL(c, s, g)


def inst(fam, n, idx=0):
    return TI.family_instance(fam, SALT, n, idx)


def opt_dp(i):
    return TX.held_karp(i.c)[0]


def run_b1(out, config="small", gate=None):
    """Stage B1 alone into a fresh store (the stage context and helpers a real run hands it, card S1-R1). Card S1-R4:
    with `gate` (from gate_values), the lemmas read as reviewed at those gate values (tests/gate_stand_in.py)."""
    store = Store(os.path.join(out, "claims.jsonl"), fresh=True)
    ctx = run_all._StageCtx(config, out, store, os.path.join(out, "holdout_log.jsonl"), code_version(ROOT), "test",
                            time.perf_counter_ns())
    with contextlib.redirect_stdout(io.StringIO()), gate_stand_in.reviewed(gate or {}):
        TRACKB.run_b1(ctx, run_all._B1Helpers)
    return ctx


def lemmas_alone(out, config="small"):
    """Card S1-R4: write_lemmas alone, as run_b1 runs it first: (records, bindings)."""
    store = Store(os.path.join(out, "claims.jsonl"), fresh=True)
    ctx = run_all._StageCtx(config, out, store, os.path.join(out, "holdout_log.jsonl"), code_version(ROOT), "test",
                            time.perf_counter_ns())
    _, bindings = TRACKB.write_lemmas(ctx, run_all._B1Helpers)
    return load(os.path.join(out, "claims.jsonl")), bindings


def gate_values():
    """Card S1-R4: the gate values each lemma binds when B1 runs in this process (a first pass of write_lemmas)."""
    d = tempfile.mkdtemp(prefix="skeinlab-b1g-")
    try:
        _, bindings = lemmas_alone(d)
    finally:
        shutil.rmtree(d)
    return gate_stand_in.harvest((TRACKB.MS + ":" + k, v["bound"]) for k, v in bindings.items())


class Generators(unittest.TestCase):
    def test_family_properties(self):
        for fam, (name, gen, sym, metric) in TI.FAMILIES.items():
            for idx in range(25):
                i = inst(fam, 7, idx)
                self.assertEqual(i.symmetric, sym, fam)
                if metric:
                    self.assertTrue(TI.is_metric(i.c), fam + " " + str(idx))
                self.assertTrue(all(i.c[v][v] == 0 for v in range(7)))
        self.assertTrue(any(not TI.is_metric(inst("F4", 7, k).c) for k in range(25)))
        self.assertTrue(any(not TI.is_metric(inst("F7", 7, k).c) for k in range(25)))
        for fam, lo, hi in (("F4", 1, 100), ("F5", 50, 100), ("F6", 1, 2), ("F7", 1, 4), ("F8", 1, 100)):
            vals = {x for k in range(10) for r in inst(fam, 8, k).c for x in r if x}
            self.assertTrue(lo <= min(vals) and max(vals) <= hi, fam)

    def test_deterministic(self):
        for fam in TI.FAMILIES:
            self.assertEqual(TI.instance_id(inst(fam, 9, 3)), TI.instance_id(TI.family_instance(fam, SALT, 9, 3)))
        self.assertNotEqual(TI.instance_id(inst("F1", 9, 3)), TI.instance_id(inst("F1", 9, 4)))
        self.assertNotEqual(TI.instance_id(inst("F1", 9, 3)), TI.instance_id(TI.family_instance("F1", "other", 9, 3)))

    def test_ceil_sqrt_exact(self):
        for m in range(0, 5000):
            r = TI.ceil_sqrt(m)
            self.assertTrue(r * r >= m and (r == 0 or (r - 1) * (r - 1) < m), m)
        for m in (10 ** 30, 10 ** 30 + 1, (10 ** 15 + 7) ** 2):
            r = TI.isqrt(m)
            self.assertTrue(r * r <= m < (r + 1) * (r + 1))

    def test_f6_census_and_k0(self):
        for n, want in ((4, 11), (5, 34), (6, 156)):
            graphs, count = TI.f6_census(n)
            self.assertEqual((len(graphs), count), (want, want))
        # the orbit-marking path for k = 0 gives exactly the classes canon_bgraph gives on every edge subset
        from itertools import combinations
        for n in range(0, 6):
            pairs = list(combinations(range(n), 2))
            slow = {canon_bgraph(0, n, tuple(pairs[i] for i in range(len(pairs)) if mask >> i & 1))
                    for mask in range(1 << len(pairs))}
            self.assertEqual(set(CEN._classes_by_orbit(0, n)), slow, n)
        with self.assertRaises(ValueError):
            CEN.enumerate_census(-1, 3)

    def test_h1_and_four_city(self):
        for m in range(4):
            i = TI.h1_instance(SALT, m)
            self.assertEqual(i.n, 6 + 3 * m)
            self.assertTrue(TI.is_metric(i.c))
        for lam in range(5):
            c = TI.four_city(lam).c
            self.assertEqual([TX.tour_cost(c, t) for t in TI.FOUR_CITY_TOURS], [14 + lam, 16, 18 + lam])
        self.assertEqual([TX.tour_cost(TI.four_city(3, on="BC").c, t) for t in TI.FOUR_CITY_TOURS], [17, 19, 18])

    def test_dedupe(self):
        a = inst("F4", 7, 0)
        b, p = TI.relabelled_copy(a, SALT, "x")
        self.assertTrue(TI.isomorphic(a, b))
        self.assertFalse(TI.isomorphic(a, inst("F4", 7, 1)))
        kept, dropped = TI.dedupe([("a", a), ("b", b), ("c", inst("F4", 7, 1))])
        self.assertEqual([k for k, _ in kept], ["a", "c"])
        self.assertEqual(dropped, [("b", "a")])
        x = inst("F8", 6, 0)
        y, _ = TI.relabelled_copy(x, SALT, "y")
        self.assertTrue(TI.isomorphic(x, y))


class TourChecker(unittest.TestCase):
    def test_refusals_and_recompute(self):
        i = inst("F1", 6)
        self.assertEqual(TC.check_tour(i, [0, 1, 2, 3, 4, 5]), TX.tour_cost(i.c, (0, 1, 2, 3, 4, 5)))
        for bad in ([0, 1, 2, 3, 4, 4], [0, 1, 2, 3, 4], [1, 0, 2, 3, 4, 5], [0, 1, 2, 3, 4, 6], "012345",
                    [0, 1, 2, 3, 4, 5, 0]):
            self.assertTrue(TC.refused(TC.check_tour(i, bad)), bad)


class ExactSolvers(unittest.TestCase):
    def test_brute_equals_dp_and_counts(self):
        for fam in TI.FAMILIES:
            for n in (4, 5, 6, 7, 8):
                i = inst(fam, n, 1)
                ob, arg, count = TX.brute_force(i)
                self.assertEqual(ob, opt_dp(i), (fam, n))
                f = 1
                for k in range(2, n):
                    f *= k
                self.assertEqual(count, f // 2 if i.symmetric else f)
                self.assertTrue(all(TX.tour_cost(i.c, t) == ob for t in arg))

    def test_l6_listing_equals_enumeration(self):
        for fam in ("F1", "F6", "F7", "F8"):
            for n in (5, 7, 8):
                i = inst(fam, n, 2)
                ob, arg, _ = TX.brute_force(i)
                opt, g, others, _ = TX.held_karp(i.c)
                tours, complete = TX.walk_back(i.c, g, others, 0, opt, 10000, i.symmetric)
                self.assertTrue(complete)
                self.assertEqual(tours, arg, (fam, n))
        # the cap stops the walk and says so
        i = TI.make_instance([[0 if u == v else 1 for v in range(7)] for u in range(7)], True)
        opt, g, others, _ = TX.held_karp(i.c)
        tours, complete = TX.walk_back(i.c, g, others, 0, opt, 5, True)
        self.assertEqual((len(tours), complete), (5, False))


class PotentialChecker(unittest.TestCase):
    def test_accepts_table_and_agrees_with_naive(self):
        rng = random.Random(RNG_SEED)
        for fam in ("F1", "F4", "F7", "F8"):
            for n in (4, 5, 6, 7):
                i = inst(fam, n, 3)
                opt, g, others, _ = TX.held_karp(i.c)
                for s in range(n):
                    if s == 0:
                        chk = TC.check_potential(i.c, 0, g)
                        self.assertEqual(chk["tour_bound"], opt)
                    gs = TX.held_karp(i.c, start=s)[1]
                    self.assertEqual(TC.check_potential(i.c, s, gs)["tour_bound"], opt)
                    self.assertEqual(TC.check_potential_naive(i.c, s, gs), opt)
                for _ in range(30):
                    h = list(g)
                    k = rng.randrange(len(h))
                    if h[k] >= TX.INF:
                        continue
                    h[k] += rng.choice((-2, -1, 1, 2))
                    a, b = TC.check_potential(i.c, 0, h), TC.check_potential_naive(i.c, 0, h)
                    self.assertEqual(TC.refused(a), TC.refused(b))
                    if not TC.refused(a):
                        self.assertEqual(a["tour_bound"], b)
                        self.assertLessEqual(b, opt)

    def test_mutations_refused(self):
        i = inst("F1", 8, 4)
        opt, g, others, _ = TX.held_karp(i.c)
        m = 7
        full = ((1 << m) - 1) * m
        h = list(g)
        h[full + min(range(m), key=lambda a: g[full + a] + i.c[others[a]][0])] += 1
        self.assertTrue(TC.refused(TC.check_potential(i.c, 0, h)))          # raised final entry
        h = list(g)
        h[3 * m + 1] += 1
        self.assertTrue(TC.refused(TC.check_potential(i.c, 0, h)))          # raised middle entry
        self.assertTrue(TC.refused(TC.check_potential(i.c, 0, list(g)[:-1])))   # missing state
        h = list(g)
        h[5] = "3"
        self.assertTrue(TC.refused(TC.check_potential(i.c, 0, h)))          # not an integer
        h = list(g)
        h[1 * m + 0] = i.c[0][others[0]] + 1
        self.assertTrue(TC.refused(TC.check_potential(i.c, 0, h)))          # (i) fails


class LagrangianCheckers(unittest.TestCase):
    def test_lp_duals_accepted_and_primal_equal(self):
        for fam in ("F1", "F4", "F5", "F6", "F7"):
            for n in (6, 9, 12):
                i = inst(fam, n, 5)
                res = TB.subtour_lp(i)
                self.assertEqual(res["status"], "optimal")
                chk = TC.check_subtour_cert(i, res["cert"])
                self.assertEqual(chk["bound"], res["value"])
                self.assertEqual(TC.check_primal(i, res["x"]), res["value"])
                self.assertEqual(TC.check_primal(i, res["x"], enumerate_upto=0), res["value"])   # by maximum flows
                self.assertLessEqual(res["value"], opt_dp(i))
                deg = TB.subtour_lp(i, cuts_on=False)
                self.assertLessEqual(TC.check_subtour_cert(i, deg["cert"])["bound"], res["value"])
        for n in (5, 8, 10):
            i = inst("F8", n, 5)
            res = TB.asym_lp(i)
            chk = TC.check_asym_cert(i, res["cert"])
            self.assertEqual(chk["bound"], res["value"])
            self.assertEqual(TC.check_primal(i, res["x"]), res["value"])
            self.assertEqual(TC.check_primal(i, res["x"], enumerate_upto=0), res["value"])
            asg = TB.asym_lp(i, cuts_on=False)
            self.assertLessEqual(TC.check_asym_cert(i, asg["cert"])["bound"], res["value"])
            self.assertLessEqual(res["value"], opt_dp(i))

    def test_mutations_refused(self):
        i = inst("F1", 7, 6)
        res = TB.subtour_lp(i)
        cert = res["cert"]
        n = i.n
        bad = dict(cert, cuts=[[1]], mu=["-1"])
        self.assertTrue(TC.refused(TC.check_subtour_cert(i, bad)))
        for cut in ([], list(range(n)), [1, 1], [n]):
            self.assertTrue(TC.refused(TC.check_subtour_cert(i, dict(cert, cuts=[cut], mu=["1"]))), cut)
        self.assertTrue(TC.refused(TC.check_subtour_cert(i, dict(cert, pi=cert["pi"][:-1]))))
        self.assertTrue(TC.refused(TC.check_subtour_cert(i, dict(cert, pi=["x"] * n))))
        # a claimed bound larger than the recomputed one changes nothing: the checker never reads it
        self.assertEqual(TC.check_subtour_cert(i, dict(cert, bound="99999"))["bound"], res["value"])
        a = inst("F8", 6, 6)
        ac = TB.asym_lp(a)["cert"]
        self.assertTrue(TC.refused(TC.check_asym_cert(a, dict(ac, cuts=[[1]], mu=["-1/2"]))))
        self.assertTrue(TC.refused(TC.check_asym_cert(a, dict(ac, cuts=[list(range(6))], mu=["1"]))))
        self.assertTrue(TC.refused(TC.check_subtour_cert(a, cert)))      # L2 is for symmetric instances
        # a primal point with a disconnected support is refused, by enumeration and by maximum flows
        two = TI.make_instance([[0 if u == v else 1 for v in range(6)] for u in range(6)], True)
        x = [[[0, 1], "1"], [[1, 2], "1"], [[0, 2], "1"], [[3, 4], "1"], [[4, 5], "1"], [[3, 5], "1"]]
        self.assertTrue(TC.refused(TC.check_primal(two, x)))
        self.assertTrue(TC.refused(TC.check_primal(two, x, enumerate_upto=0)))
        self.assertTrue(TC.refused(TC.check_primal(two, [[[0, 1], "2"]])))

    def test_one_tree(self):
        for fam in ("F1", "F4", "F6"):
            for n in (6, 9, 13):
                i = inst(fam, n, 7)
                best, cert, traj, _ = TB.one_tree_bound(i)
                self.assertEqual(TC.check_one_tree(i, cert), best)
                self.assertLessEqual(best, opt_dp(i))
        i = inst("F1", 6, 7)
        self.assertTrue(TC.refused(TC.check_one_tree(i, {"p": [0] * 5, "D": 64})))
        self.assertTrue(TC.refused(TC.check_one_tree(i, {"p": [0] * 6, "D": 0})))
        self.assertTrue(TC.refused(TC.check_one_tree(inst("F8", 6), {"p": [0] * 6, "D": 1})))


class LemmasOnData(unittest.TestCase):
    def test_random_certificates_never_exceed_opt(self):
        rng = random.Random(RNG_SEED)
        for fam in ("F1", "F4", "F6", "F7"):
            for n in (5, 7, 8):
                i = inst(fam, n, 8)
                opt = opt_dp(i)
                for _ in range(25):
                    pi = [str(Fraction(rng.randint(-60, 60), rng.randint(1, 4))) for _ in range(n)]
                    cuts = [sorted(rng.sample(range(n), rng.randint(1, n - 1))) for _ in range(rng.randint(0, 4))]
                    mu = [str(Fraction(rng.randint(0, 40), rng.randint(1, 3))) for _ in cuts]
                    self.assertLessEqual(TC.check_subtour_cert(i, {"pi": pi, "cuts": cuts, "mu": mu})["bound"], opt)
                    p = [rng.randint(-200, 200) for _ in range(n)]
                    self.assertLessEqual(TC.check_one_tree(i, {"p": p, "D": rng.randint(1, 64)}), opt)
                    self.assertLessEqual(TC.two_neighbour(i), opt)
        for n in (5, 7):
            i = inst("F8", n, 8)
            opt = opt_dp(i)
            for _ in range(25):
                al = [str(rng.randint(-50, 50)) for _ in range(n)]
                be = [str(Fraction(rng.randint(-50, 50), 2)) for _ in range(n)]
                cuts = [sorted(rng.sample(range(n), rng.randint(1, n - 1))) for _ in range(rng.randint(0, 3))]
                mu = [str(rng.randint(0, 30)) for _ in cuts]
                self.assertLessEqual(TC.check_asym_cert(i, {"alpha": al, "beta": be, "cuts": cuts, "mu": mu})["bound"],
                                     opt)
            self.assertLessEqual(TC.two_neighbour(i), opt)

    def test_lp_equals_opt_at_n5_and_published_maxima(self):
        eq = 0
        for fam in ("F1", "F2", "F3", "F4", "F5", "F6", "F7"):
            for idx in range(8):
                i = inst(fam, 5, 20 + idx)
                eq += TB.subtour_lp(i)["value"] == opt_dp(i)
        self.assertEqual(eq, 56)
        for fam in ("F1", "F5", "F6"):
            for n in (6, 8, 10):
                for idx in range(3):
                    i = inst(fam, n, 30 + idx)
                    lp = TB.subtour_lp(i)["value"]
                    q = Fraction(opt_dp(i)) * Fraction(lp.denominator, lp.numerator)
                    self.assertLessEqual(q, Fraction(*TRACKB.PUBLISHED_MAX[n]))


class Labels(unittest.TestCase):
    def labels_dp(self, i):
        opt, g, others, _ = TX.held_karp(i.c)
        tours, _ = TX.walk_back(i.c, g, others, 0, opt, 10, i.symmetric)
        R = {"failures": [], "work": {}}
        lab = TRACKB.labels_by_tables(i, tours[0], opt, R)
        self.assertEqual(R["failures"], [])
        return opt, lab, tours

    def test_dp_labels_equal_enumeration(self):
        for fam in ("F1", "F6", "F7", "F8"):
            for n in (5, 7, 8):
                i = inst(fam, n, 9)
                opt, lab, tours = self.labels_dp(i)
                ob, arg, _ = TX.brute_force(i)
                enum, _ = TX.labels_by_enumeration(i, ob, arg[0])
                self.assertEqual(lab, enum, (fam, n))
                self.assertTrue(all(min(a, b) == opt for a, b in lab.values()))

    def test_change_lemma(self):
        for fam in ("F4", "F6", "F8"):
            i = inst(fam, 7, 10)
            opt, lab, _ = self.labels_dp(i)
            for (u, v), (a, b) in list(lab.items())[::4]:
                for x in (b - a - 1, b - a, b - a + 1):
                    c = [list(r) for r in i.c]
                    c[u][v] += x
                    if i.symmetric:
                        c[v][u] += x
                    self.assertEqual(TX.held_karp(c)[0], min(a + x, b), (fam, u, v, x))

    def test_fixings_agree_with_labels(self):
        for fam in ("F1", "F4", "F6", "F7", "F8"):
            for n in (6, 8):
                i = inst(fam, n, 11)
                opt, lab, _ = self.labels_dp(i)
                res = (TB.subtour_lp if i.symmetric else TB.asym_lp)(i)
                chk = (TC.check_subtour_cert if i.symmetric else TC.check_asym_cert)(i, res["cert"])
                for U in (opt, opt + 3):
                    for e, (lu, la, st) in TC.fixings(i, chk["bound"], chk["r"], U).items():
                        a, b = lab[e]
                        self.assertLessEqual(lu, a)
                        self.assertLessEqual(la, b)
                        if st == "excluded":
                            self.assertGreater(a, U)
                        if st == "required":
                            self.assertGreater(b, U)


class Relabelling(unittest.TestCase):
    def test_values_and_certificate_carry_over(self):
        for fam in ("F1", "F7", "F8"):
            i = inst(fam, 7, 12)
            j, p = TI.relabelled_copy(i, SALT, fam)
            self.assertEqual(opt_dp(i), opt_dp(j))
            if i.symmetric:
                self.assertEqual(TB.subtour_lp(i)["value"], TB.subtour_lp(j)["value"])
            else:
                self.assertEqual(TB.asym_lp(i)["value"], TB.asym_lp(j)["value"])
            _, g, _, _ = TX.held_karp(i.c)
            s2, h = TRACKB.relabel_potential(i.c, g, p)
            self.assertEqual(TC.check_potential(j.c, s2, h)["tour_bound"], opt_dp(i))
            li = sorted(TX.labels_by_enumeration(i, *(lambda r: (r[0], r[1][0]))(TX.brute_force(i)))[0].values())
            lj = sorted(TX.labels_by_enumeration(j, *(lambda r: (r[0], r[1][0]))(TX.brute_force(j)))[0].values())
            self.assertEqual(li, lj)


class Independence(unittest.TestCase):
    def test_checker_imports_no_proposer(self):
        with open(os.path.join(ROOT, "skeinlab", "tspcheck.py"), encoding="utf-8") as fh:
            tree = ast.parse(fh.read())
        names = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                names += [a.name for a in node.names]
            elif isinstance(node, ast.ImportFrom):
                names.append(("." * node.level) + (node.module or ""))
        self.assertEqual(sorted(names), ["fractions", "itertools", "operator"])

    def test_lemma_probe_is_stable_and_sensitive(self):
        d1 = TRACKB.probe_digest("L1")
        self.assertEqual(d1, TRACKB.probe_digest("L1"))
        saved = TC.check_potential
        before = run_all.source_digest(TRACKB.lemma_roots("L1"))[0]
        try:
            # same values, different code (a module-level function: since card S1-R1 a closure is refused outright)
            TC.check_potential = _same_values_other_code
            self.assertNotEqual(run_all.source_digest(TRACKB.lemma_roots("L1"))[0], before)
            self.assertEqual(TRACKB.probe_digest("L1"), d1)          # the probe alone would miss it
        finally:
            TC.check_potential = saved
        self.assertEqual(run_all.source_digest(TRACKB.lemma_roots("L1"))[0], before)


class HeldOutProtocol(unittest.TestCase):
    def test_items_made_only_inside_one_look(self):
        d = tempfile.mkdtemp(prefix="skeinlab-b1-")
        try:
            log = os.path.join(d, "log.jsonl")
            calls = []

            def gen():
                calls.append(1)
                return [("F1/n5/0", inst("F1", 5))]
            ids = {"q1"}
            h = HeldOut.b1_instances({"items": [["F1", 5, 1]]}, gen, log, ids)
            self.assertEqual(calls, [])
            self.assertTrue(h.split_id.startswith("b1-tsp:"))
            with self.assertRaises(HoldoutError):
                h.look(["not-frozen"])
            self.assertEqual(calls, [])
            items = h.look(["q1"])
            self.assertEqual((len(items), calls), (1, [1]))
            with self.assertRaises(HoldoutError):
                h.look(["q1"])
            with self.assertRaises(HoldoutError):
                HeldOut.b1_instances({"items": [["F1", 5, 1]]}, gen, log, ids)
            looks = [e for e in read_log(log) if e["event"] == "look"]
            self.assertEqual(len(looks), 1)
            self.assertIn("items_sha256", looks[0])
        finally:
            shutil.rmtree(d)


class Pipeline(unittest.TestCase):
    """Stage B1 alone, small configuration, into a fresh store."""

    @classmethod
    def setUpClass(cls):
        cls.dir = tempfile.mkdtemp(prefix="skeinlab-b1p-")
        cls.out = os.path.join(cls.dir, "run")
        os.makedirs(cls.out)
        cls.gate = gate_values()                         # card S1-R4: as if a review had read these bytes
        cls.ctx = run_b1(cls.out, gate=cls.gate)
        cls.recs = load(os.path.join(cls.out, "claims.jsonl"))
        cls.reader = StatusReader(cls.recs)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.dir)

    def of(self, t):
        return [r for r in self.recs if r["statement"]["formal"]["type"] == t]

    def read(self, r):
        return self.reader.read_statement(r["statement_id"])

    def test_no_failures_and_finish_check_parts(self):
        self.assertEqual(self.ctx.failures, [])
        insts = {r["scope"]: r["statement"]["formal"] for r in self.of("b1-instance")}
        opt_scopes = {r["scope"] for r in self.of("b1-opt")}
        for scope, f in insts.items():
            if f["tier"] in ("T1", "T2"):
                self.assertIn(scope, opt_scopes)
        # card B1-R1 (finding B1-I1): two agreeing pieces at T1 and wherever ceil(LP) = OPT; one (the dynamic
        # program) only at T2 where the LP does not close the gap, and each such instance is listed in the report
        lp_bound = {}
        for r in self.of("b1-bound"):
            f = r["statement"]["formal"]
            if f["method"] in ("subtour-lp", "asym-subtour-lp") and r["kind"] == "computed":
                lp_bound[r["scope"]] = Fraction(f["bound"])
        single = []
        for sid in sorted({r["statement_id"] for r in self.of("b1-opt")}):
            pieces = [x for x in self.recs if x["statement_id"] == sid]
            f = insts[pieces[0]["scope"]]
            opt = pieces[0]["statement"]["formal"]["value"]
            self.assertEqual({x["gives"] for x in pieces}, {"yes"})
            self.assertEqual(self.read(pieces[0]).value, "yes")
            lp_closes = pieces[0]["scope"] in lp_bound and TC.ceil_q(lp_bound[pieces[0]["scope"]]) == opt
            if f["tier"] == "T1" or lp_closes:
                self.assertGreaterEqual(len(pieces), 2, f["key"])
            else:
                self.assertEqual(f["tier"], "T2", f["key"])
                self.assertEqual([x["evidence"]["method"] for x in pieces], ["dp"], f["key"])
                single.append(f["key"])
        rep = build_report(os.path.join(self.out, "claims.jsonl"), os.path.join(self.out, "holdout_log.jsonl"))
        self.assertIn("OPT pieces: ", rep)
        for key in single:
            self.assertIn(key, rep)
        for r in self.of("b1-control"):
            self.assertEqual(r["gives"], "yes", r["statement"]["formal"]["control"])
        self.assertEqual(sum(1 for r in self.of("b1-instance")), len(insts))

    def test_bounds_rest_on_the_reviewed_lemmas(self):
        """Card B1-R1: the lemmas are bound to REVIEW-B1, so each is a proof claim that gives yes, and every bound
        whose checker accepted its certificate reads yes through its one lemma."""
        sids = TRACKB.lemma_sids()
        for r in self.of("b1-bound"):
            self.assertEqual(len(r["assumptions"]), 1)
            self.assertIn(r["assumptions"][0], sids.values())
            if r["kind"] == "computed":
                self.assertEqual(self.read(r).value, "yes", r["statement"]["formal"])
        lemmas = self.of("b1-lemma")
        self.assertEqual(sorted(r["statement"]["formal"]["lemma"] for r in lemmas), sorted(TRACKB.REVIEWED))
        for r in lemmas:
            self.assertEqual((r["kind"], r["gives"]), ("proof", "yes"))
            self.assertEqual(r["evidence"]["review_sha256"], dict(TRACKB.REVIEW_FILES, **gate_stand_in.STAND_IN_REVIEW))
            self.assertEqual(r["evidence"]["bound"], r["evidence"]["reviewed"])
            self.assertEqual(r["evidence"]["bound"][TRACKB.LEMMA_UNDONE_KEY], TRACKB.LEMMA_FILE_REVIEWED_SHA256)

    def test_until_a_review_reads_the_gate_the_lemmas_read_re_review(self):
        """Card S1-R4: the shipped state. REVIEW-B1 read neither the stage's code version nor its inputs. Card A6-R4:
        reviews/gate.json now names them as REVIEW-B1-R2 read them, at B1's stage version; the lemmas here run in this
        process, whose code version is the whole repository's, so each is a proof that gives unknown and asks for a new
        review of its code version (its inputs match); nothing reads no."""
        d = os.path.join(self.dir, "ungated")
        os.makedirs(d)
        recs, bindings = lemmas_alone(d)
        self.assertEqual(sorted(r["statement"]["formal"]["lemma"] for r in recs), sorted(TRACKB.REVIEWED))
        for r in recs:
            self.assertEqual((r["kind"], r["gives"]), ("proof", "unknown"))
            # card A6-R4-R1 (REVIEW-A6-R2's N3): exactly the code version differs, not the inputs too
            self.assertTrue(r["evidence"]["stop"].startswith("re-review: the stage's code_version differ from what "
                                                             "the review read"), r["evidence"]["stop"])
            name = r["statement"]["formal"]["lemma"]
            self.assertEqual(r["evidence"]["bound"], bindings[name]["bound"])
            self.assertEqual(r["evidence"]["bound"][gate_stand_in.stagekit.CODE_KEY], code_version(ROOT))
            self.assertEqual(self.gate[TRACKB.MS + ":" + name][gate_stand_in.stagekit.INPUTS_KEY], r["evidence"]["bound"]["inputs"])

    def test_without_the_review_bounds_wait(self):
        saved = dict(TRACKB.REVIEWED)
        try:
            TRACKB.REVIEWED.clear()
            d = os.path.join(self.dir, "unreviewed")
            os.makedirs(d)
            run_b1(d)
        finally:
            TRACKB.REVIEWED.clear()
            TRACKB.REVIEWED.update(saved)
        recs = load(os.path.join(d, "claims.jsonl"))
        reader = StatusReader(recs)
        for r in recs:
            f = r["statement"]["formal"]
            if f["type"] == "b1-lemma":
                self.assertEqual((r["kind"], r["gives"]), ("conjecture", "unknown"))
            if f["type"] == "b1-bound":
                rd = reader.read_statement(r["statement_id"])
                self.assertEqual(rd.value, "unknown")
                if r["kind"] == "computed":
                    self.assertTrue(any(m.startswith("stop: the hand proof") for m in rd.missing), rd.missing)

    def test_lemma_file_binding_is_the_reviewed_text_plus_the_listed_deltas(self):
        """Card B1-R1 (nit B1-N2): undoing LEMMA_FILE_DELTAS in the lemma file gives the bytes REVIEW-B1 read; a
        file without the new text, or with any other change, matches neither binding."""
        import types
        from skeinlab.util import sha256_hex
        H = types.SimpleNamespace(ROOT=ROOT, MISSING_FILE_SHA256=run_all.MISSING_FILE_SHA256)
        psha, undone = TRACKB.lemma_file_bindings(H)
        self.assertEqual(psha, TRACKB.LEMMA_FILE_BOUND_SHA256)
        self.assertEqual(undone, TRACKB.LEMMA_FILE_REVIEWED_SHA256)
        with open(os.path.join(ROOT, *TRACKB.LEMMA_FILE.split("/")), "rb") as fh:
            data = fh.read()
        d = tempfile.mkdtemp(prefix="skeinlab-b1r1-")
        try:
            os.makedirs(os.path.join(d, "handoffs"))
            path = os.path.join(d, *TRACKB.LEMMA_FILE.split("/"))
            H2 = types.SimpleNamespace(ROOT=d, MISSING_FILE_SHA256=run_all.MISSING_FILE_SHA256)
            old, new = TRACKB.LEMMA_FILE_DELTAS[0]
            reviewed_text = data.replace(new.encode("utf-8"), old.encode("utf-8"))
            for body, want in ((reviewed_text, run_all.MISSING_FILE_SHA256),          # the delta is not there
                               (data + b"x", None),                                    # another byte changed
                               (data + new.encode("utf-8"), run_all.MISSING_FILE_SHA256)):  # new text twice
                with open(path, "wb") as fh:
                    fh.write(body)
                p2, u2 = TRACKB.lemma_file_bindings(H2)
                self.assertEqual(p2, sha256_hex(body))
                self.assertNotEqual(u2, TRACKB.LEMMA_FILE_REVIEWED_SHA256)
                if want is not None:
                    self.assertEqual(u2, want)
        finally:
            shutil.rmtree(d)

    def test_l6_piece_needs_its_hypothesis(self):
        """Card B1-R1 (nit B1-N1): a potential whose tour bound is below the checked tour's cost licenses no list;
        the L6 piece then gives unknown with the failed hypothesis as its stop."""
        i = inst("F4", 6)
        cfg = TRACKB.CONFIGS["small"]
        sids = TRACKB.lemma_sids()
        got = {}
        for label in ("as solved", "bound lowered"):
            R = TRACKB.solve_instance(i, "T2", cfg)
            if label == "bound lowered":
                R["bounds"]["dp-potential"] -= 1
                R["optimal_set"] = {"tours": [], "complete": True}
            d = os.path.join(self.dir, "l6-" + label.replace(" ", "-"))
            os.makedirs(d)
            store = Store(os.path.join(d, "claims.jsonl"), fresh=True)
            ctx = run_all._StageCtx("small", d, store, os.path.join(d, "holdout_log.jsonl"), code_version(ROOT),
                                    "test", time.perf_counter_ns())
            entry = {"key": "test/F4/6", "family": "F4", "tier": "T2", "n": i.n, "inst": i, "id": TI.instance_id(i)}
            TRACKB.write_instance(ctx, entry, R, sids, cfg)
            walk = [r for r in load(os.path.join(d, "claims.jsonl"))
                    if r["statement"]["formal"]["type"] == "b1-optimal-set" and r["evidence"].get("method") == "L6 walk"]
            self.assertEqual(len(walk), 1)
            got[label] = walk[0]
        self.assertEqual(got["as solved"]["gives"], "yes")
        self.assertTrue(got["as solved"]["evidence"]["hypothesis"].startswith("checked tour cost"))
        self.assertEqual(got["bound lowered"]["gives"], "unknown")
        self.assertIn("L6's hypothesis fails", got["bound lowered"]["evidence"]["stop"])

    def test_t3_optimality_unknown_with_stop(self):
        insts = {r["scope"]: r["statement"]["formal"] for r in self.of("b1-instance")}
        t3 = [r for r in self.of("b1-optimal") if insts.get(r["scope"], {}).get("tier") == "T3"]
        self.assertTrue(t3)
        for r in t3:
            if r["gives"] == "unknown":
                self.assertIn("gap", r["evidence"]["stop"])
        budget = [r for r in self.of("b1-optimal") if r["statement"]["formal"].get("budget") == "one tour"]
        self.assertEqual(len(budget), 1)
        self.assertEqual(self.read(budget[0]).value, "unknown")
        self.assertIn("stop: budget: one tour evaluated, no bound computed", self.read(budget[0]).missing)

    def test_planted_no_makes_a_conflict(self):
        r = self.of("b1-opt")[0]
        f = r["statement"]["formal"]
        bad = make_claim(f, r["statement"]["text"], r["scope"], "computed",
                         {"code_version": "x", "command": "planted", "inputs": {}, "outputs": {}, "checker": "planted"},
                         gives="no")
        reader = StatusReader(self.recs + [bad])
        self.assertEqual(reader.read_statement(r["statement_id"]).value, "conflict")

    def test_reviewed_lemmas_read_yes_and_a_changed_proof_does_not(self):
        bind = {}
        with open(os.path.join(self.out, "b1", "lemma_bindings.json"), encoding="utf-8") as fh:
            import json
            data = json.load(fh)
        for name, v in data["lemmas"].items():
            bind[name] = v["bound"]
        saved = (TRACKB.REVIEW, dict(TRACKB.REVIEW_FILES), dict(TRACKB.REVIEWED))
        gate_keys = (gate_stand_in.stagekit.CODE_KEY, gate_stand_in.stagekit.INPUTS_KEY)
        try:
            TRACKB.REVIEW = "test review"
            TRACKB.REVIEW_FILES.clear()
            TRACKB.REVIEW_FILES["REVIEW-TEST"] = "ab" * 32
            TRACKB.REVIEWED.clear()
            # card S1-R5: the lemmas' own bound objects as the review read them; the gate values come from the gate
            # (the stand-in) only, never from REVIEWED
            TRACKB.REVIEWED.update({n: {x: v for x, v in b.items() if x not in gate_keys} for n, b in bind.items()})
            TRACKB.REVIEWED["L5"] = dict(TRACKB.REVIEWED["L5"], **{TRACKB.LEMMA_FILE: "0" * 64})
            d = os.path.join(self.dir, "reviewed")
            os.makedirs(d)
            run_b1(d, gate=gate_stand_in.harvest((TRACKB.MS + ":" + n, b) for n, b in bind.items()))
        finally:
            TRACKB.REVIEW = saved[0]
            TRACKB.REVIEW_FILES.clear()
            TRACKB.REVIEW_FILES.update(saved[1])
            TRACKB.REVIEWED.clear()
            TRACKB.REVIEWED.update(saved[2])
        recs = load(os.path.join(d, "claims.jsonl"))
        reader = StatusReader(recs)
        lem = {r["statement"]["formal"]["lemma"]: reader.read_statement(r["statement_id"]).value
               for r in recs if r["statement"]["formal"]["type"] == "b1-lemma"}
        self.assertEqual(lem["L5"], "unknown")
        self.assertEqual({v for k, v in lem.items() if k != "L5"}, {"yes"})
        vals = {}
        for r in recs:
            f = r["statement"]["formal"]
            if f["type"] == "b1-bound":
                vals.setdefault(f["method"], set()).add(reader.read_statement(r["statement_id"]).value)
        self.assertEqual(vals["two-neighbour"], {"unknown"})
        self.assertEqual(vals["dp-potential"], {"yes"})
        self.assertEqual(vals["one-tree"], {"yes"})

    def test_report_and_unknowns(self):
        rep = build_report(os.path.join(self.out, "claims.jsonl"), os.path.join(self.out, "holdout_log.jsonl"))
        self.assertIn("## B1: exact answers and proved limits", rep)
        self.assertIn("| L1 | dynamic-program potential | yes |", rep)       # bound to REVIEW-B1 (card B1-R1)
        u = unknown_statements(os.path.join(self.out, "claims.jsonl"))
        self.assertEqual(u["statements_open"], len(u["statements"]))
        self.assertEqual({s["reading"] for s in u["statements"]}, {"unknown"})
        sids = TRACKB.lemma_sids()
        self.assertEqual(set(u["names"]), set(sids.values()))
        bounds = {s["statement_id"] for s in u["statements"] if s["type"] == "b1-bound"}
        kinds = {}
        for r in self.of("b1-bound"):
            kinds.setdefault(r["statement_id"], set()).add(r["kind"])
        self.assertEqual(bounds, {sid for sid, k in kinds.items() if k == {"estimate"}})   # only refused ones
        # metricity is a claim of its own (statements carry no outcome), and a non-metric matrix reads no
        metric = {r["scope"]: r["gives"] for r in self.of("b1-metric")}
        insts = {r["scope"]: r["statement"]["formal"] for r in self.of("b1-instance")}
        self.assertEqual(set(metric), set(insts))
        self.assertIn("no", metric.values())
        self.assertIn("yes", metric.values())
        for scope, f in insts.items():
            self.assertNotIn("metric", f)
            if f["family"] in ("F1", "F2", "F3", "F5", "F6"):
                self.assertEqual(metric[scope], "yes", f["key"])
            if f["directed"]:
                self.assertEqual(metric[scope], "no")
        # with the lemmas bound (card B1-R1), a held-out conjecture refuted by its post-look piece also reads no
        # (in the small configuration, K2 on two instances)
        refuted = {r["statement_id"] for r in self.of("b1-conjecture") if r["kind"] == "computed" and r["gives"] == "no"}
        self.assertEqual(u["statements_no"], sum(1 for v in metric.values() if v == "no") + len(refuted))

    def test_heldout_one_look_and_frozen_queries(self):
        looks = [e for e in read_log(os.path.join(self.out, "holdout_log.jsonl")) if e["event"] == "look"]
        self.assertEqual(len(looks), 1)
        conj = self.of("b1-conjecture")
        frozen = [r for r in conj if r["kind"] == "conjecture"]
        tested = [r for r in conj if r["kind"] == "computed"]
        self.assertEqual(sorted(looks[0]["queries"]), sorted(r["id"] for r in frozen))
        self.assertEqual(sorted(r["statement"]["formal"]["conjecture"] for r in tested), ["K1", "K2", "K3", "K4"])
        # each tested piece is a second piece on its frozen statement (A2-R1), written after the frozen ones
        self.assertEqual({r["statement_id"] for r in frozen}, {r["statement_id"] for r in tested})
        pos = {r["id"]: k for k, r in enumerate(self.recs)}
        self.assertLess(max(pos[r["id"]] for r in frozen), min(pos[r["id"]] for r in tested))
        for r in frozen:
            self.assertEqual(r["gives"], "unknown")
            self.assertIn("frozen before the look", r["evidence"]["stop"])
        for r in tested:
            self.assertIn("detail", r["evidence"])
            self.assertNotIn("detail", r["statement"]["formal"])
            self.assertEqual(self.read(r).value, r["gives"])      # the lemmas are bound (card B1-R1)
        k3 = [r for r in frozen if r["statement"]["formal"]["conjecture"] == "K3"]
        m = TRACKB.CONFIGS["small"]["heldout"]["h1_m"]
        self.assertIn("At the held-out m (m = " + str(m) + ")", k3[0]["statement"]["formal"]["prediction"])
        self.assertIn("OPT = " + str(10 + 4 * m), k3[0]["statement"]["formal"]["prediction"])
        for r in self.of("b1-control"):
            self.assertNotIn("detail", r["statement"]["formal"])

    def test_rerun_is_byte_identical(self):
        d = os.path.join(self.dir, "again")
        os.makedirs(d)
        run_b1(d, gate=self.gate)
        for name in ("claims.jsonl", "holdout_log.jsonl"):
            with open(os.path.join(self.out, name), "rb") as a, open(os.path.join(d, name), "rb") as b:
                self.assertEqual(a.read(), b.read(), name)
        for fn in sorted(os.listdir(os.path.join(self.out, "b1"))):
            with open(os.path.join(self.out, "b1", fn), "rb") as a, open(os.path.join(d, "b1", fn), "rb") as b:
                self.assertEqual(a.read(), b.read(), fn)


if __name__ == "__main__":
    unittest.main()
