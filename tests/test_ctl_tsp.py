"""The TSP tests of the controller core against the definitions (card 0021): each test alone, against a
brute-force oracle written from the definitions (tests/ctl_support.Brute), with its record admitted by its test of
the record kind tsp_check (card 0003 of Claude SkeinB2: records of SPEC 10.3 in place of claims), weakened
certificates refused, each guard of the checker on its smallest false statement (card 0023), preconditions and
budgets read as unknown, and no test leaning on another. Every negative test names the condition that must refuse
by its exact label (card 0024: test:NAME.reason for a test, SPEC's labels for the core), so it fails when that guard
is removed even if another guard would still refuse."""
import copy
import itertools
import json
import unittest
from fractions import Fraction

from skeinlab import tspcheck as TC
from skeinlab import tspinst as TI
from skeinlab.util import read_bytes
from tests import ctl_support as S

core = S.core
F = S.module("facts")
K = S.module("tsp_check")
T = S.module("tsp_tests")
TK = S.module("tsp_kind")
KIND = TK.TSPKind()
BIG = {u: 10 ** 8 for u in TK.UNITS}
CHECK = {"check": 10 ** 8}
BRUTE = {}


def brute(n):
    if n not in BRUTE:
        BRUTE[n] = S.Brute(n)
    return BRUTE[n]


def inst_of(c):
    return TI.make_instance(c, True)


def panel(n, count, lo, hi, tag):
    return [inst_of(S.hash_matrix(n, lo, hi, tag, i)) for i in range(count)]


def run(inst, test, target=None, facts=None, caps=None):
    facts = F.FactBase(KIND, inst) if facts is None else facts
    res = KIND.run(inst, test, target, facts.view(), core.Meter(BIG if caps is None else caps))
    return res, facts


def accept(facts, res):
    return [facts.add(r, core.Meter(CHECK)) for r in res["records"]]


def edges(n):
    return list(itertools.combinations(range(n), 2))


def hi(r):
    return r["stmt"]["pred"]["hi"]


def scope_of(inst):
    return KIND.describe(inst)["id"]


def remake(r, stmt=None, cert=None, **changes):
    """The record r with its statement changed by `changes` (ctx given as (ins, outs)), or its certificate replaced,
    and its id recomputed."""
    st = dict(r["stmt"] if stmt is None else stmt)
    if "ctx" in changes:
        st["ctx"] = core.context(*changes.pop("ctx"))
    st.update(changes)
    return core.make_record(st, r["rule"], r["params"], r["inputs"], r["cert"] if cert is None else cert)


def tsp_true(inst, st):
    """The statement, counted over every tour by enumeration."""
    B = brute(inst.n)
    cost = B.costs(B.vec(inst.c))
    opt = min(cost)
    ins = {B.eid(*K.parse_edge(a, inst.n)) for a in st["ctx"]["in"]}
    outs = {B.eid(*K.parse_edge(a, inst.n)) for a in st["ctx"]["out"]}
    n = 0
    for w, mk in zip(cost, B.tm):
        if any(not mk >> q & 1 for q in ins) or any(mk >> q & 1 for q in outs):
            continue
        if "hi" in st["pred"] and w > st["pred"]["hi"]:
            continue
        if "opt" in st["pred"] and w - opt != st["pred"]["opt"]:
            continue
        n += 1
    return n <= st["N"] if st["op"] == "<=" else n >= st["N"]


class PinsReasons:
    """Card 0024: a negative test states the label of the condition that must refuse, inside a subtest labelled
    with that label, so a failure names the guard (the mutant table of card 0024 reads the labels)."""

    def assert_reason(self, reason, got):
        with self.subTest(reason=reason):
            self.assertTrue(core.refused(got), got)
            self.assertEqual(got.reason, reason)


class Definitions(PinsReasons, unittest.TestCase):
    def cases(self):
        out = []
        for costs in itertools.product(range(3), repeat=6):                 # every matrix on 4 cities over {0, 1, 2}
            out.append((4, list(costs)))
        for costs in itertools.product(range(2), repeat=10):                # every matrix on 5 cities over {0, 1}
            out.append((5, list(costs)))
        for n, count in ((6, 40), (7, 12), (8, 2)):                         # signed hash matrices
            for i in range(count):
                c = S.hash_matrix(n, -3, 6, "defs", i)
                out.append((n, [c[u][v] for u, v in edges(n)]))
        return out

    def test_jv_and_max3_equal_their_definitions_for_every_witness(self):
        checked = 0
        for n, cv in self.cases():
            B, c = brute(n), S.matrix(n, cv)
            for a, b in (edges(n) if n >= 6 else [(0, 1), (1, 3)]):
                for (r, g), (r2, m) in zip(B.jv(cv, a, b), B.max3(cv, a, b)):
                    self.assertEqual(K.jv_gain(c, a, b, r), g)
                    self.assertEqual(K.max3_margin(c, a, b, r)[0], m, (n, cv, a, b, r))
                    self.assertFalse(g > 0 and not m > 0)                  # JV(r) implies MAX3(r): observed, unused
                    checked += 1
        self.assertGreater(checked, 5000)

    def test_the_scope_is_the_instance_id(self):
        # SPEC 9.2: the record kind's scope hashes "symmetric":true, as skeinlab.tspinst.instance_id does, so the
        # instance ids of the lab stay valid; the instance value writes symmetric as 1
        for n, count in ((4, 3), (7, 3), (11, 1)):
            for inst in panel(n, count, -5, 30, "scope"):
                value = K.value_of(inst.n, inst.c)
                self.assertEqual(value["symmetric"], 1)
                self.assertEqual(K.scope(value), TI.instance_id(inst))
                self.assertEqual(scope_of(inst), TI.instance_id(inst))
                store = core.Store([K.KIND])
                self.assertEqual(store.register(K.NAME, value), TI.instance_id(inst))

    def test_tests_agree_with_the_oracle_and_their_certificates_check(self):
        seen = {"JV": 0, "MAX3": 0, "X2": 0, "X3": 0}
        for n, count in ((5, 8), (6, 6), (7, 4)):
            B = brute(n)
            for inst in panel(n, count, 1, 9, "agree"):
                cv = B.vec(inst.c)
                cost = B.costs(cv)
                opt, lab, _ = B.labels(cost)
                truth = {"X2": B.xk(cost, 2), "X3": B.xk(cost, 3)}
                for q, (a, b) in enumerate(edges(n)):
                    truth["JV"] = any(g > 0 for _, g in B.jv(cv, a, b))
                    truth["MAX3"] = any(m > 0 for _, m in B.max3(cv, a, b))
                    for test in ("JV", "MAX3", "X2", "X3"):
                        res, facts = run(inst, test, K.edge_name(a, b))
                        want = truth[test] if test in ("JV", "MAX3") else truth[test][q]
                        self.assertEqual(res["outcome"], "yes" if want else "no", (test, n, a, b))
                        if want:
                            self.assertEqual(lab[q], "E")                    # soundness against the true label
                            self.assertTrue(all(isinstance(i, str) for i in accept(facts, res)))
                            self.assertEqual(facts.status(K.edge_name(a, b)), "excluded")
                            seen[test] += 1
                        elif test in ("X2", "X3"):                           # the failure's witness is a local optimum
                            w = res["evidence"]["witness"]
                            self.assertIn((min(a, b), max(a, b)), K.tour_edges(w))
                            k = 2 if test == "X2" else 3
                            self.assertFalse(any(K.tour_cost(inst.c, s) < K.tour_cost(inst.c, w)
                                                 for s in T.exchange_candidates(tuple(w), k)))
        self.assertTrue(all(v > 20 for v in seen.values()), seen)

    def test_bounds_hold_and_the_lp_bounds_are_exact(self):
        for n, count in ((5, 4), (6, 4), (7, 3)):
            B = brute(n)
            for inst in panel(n, count, 1, 30, "bounds"):
                cv = B.vec(inst.c)
                cost = B.costs(cv)
                opt, through = min(cost), B.through(cost)
                res, facts = run(inst, "ROOT")
                self.assertEqual(res["outcome"], "yes")
                self.assertTrue(all(isinstance(i, str) for i in accept(facts, res)))
                self.assertLessEqual(hi(res["records"][0]) + 1, opt)
                self.assertEqual(res["evidence"]["value"], res["evidence"]["lp_value"])      # dual value = LP value
                for q, (a, b) in enumerate(edges(n)):
                    vals = {}
                    for test in ("TREE0", "SEC") + (("COMB",) if n == 7 else ()):
                        res, facts = run(inst, test, K.edge_name(a, b))
                        self.assertEqual(res["outcome"], "yes")
                        self.assertTrue(all(isinstance(i, str) for i in accept(facts, res)), (test, a, b))
                        self.assertLessEqual(hi(res["records"][0]) + 1, through[q])
                        self.assertTrue(tsp_true(inst, res["records"][0]["stmt"]))
                        vals[test] = Fraction(res["evidence"]["value"])
                        if test != "TREE0":
                            self.assertEqual(res["evidence"]["value"], res["evidence"]["lp_value"])
                    self.assertLessEqual(vals["TREE0"], vals["SEC"])                         # the face argument
                    if "COMB" in vals:
                        self.assertLessEqual(vals["SEC"], vals["COMB"])

    def test_tours(self):
        for inst in panel(7, 5, 1, 30, "tours"):
            B = brute(7)
            opt = min(B.costs(B.vec(inst.c)))
            res, facts = run(inst, "TWOOPT")
            self.assertEqual((res["outcome"], res["stop"][:12]), ("unknown", "precondition"))
            res, facts = run(inst, "NN")
            self.assertTrue(all(isinstance(i, str) for i in accept(facts, res)))
            nn = res["evidence"]["cost"]
            res, _ = run(inst, "TWOOPT", facts=facts)
            self.assertTrue(all(isinstance(i, str) for i in accept(facts, res)))
            self.assertLessEqual(opt, res["evidence"]["cost"])
            self.assertLessEqual(res["evidence"]["cost"], nn)
            self.assertEqual(KIND.check_solution(inst, res["evidence"]["tour"])[0], res["evidence"]["cost"])
            self.assertEqual(facts.readings().upper[0], res["evidence"]["cost"])
            self.assert_reason("a city is missing or repeated", KIND.check_solution(inst, [0, 1, 2, 3, 4, 5, 5]))

    def test_comb_rows_hold_for_every_tour(self):
        for n, want in ((6, None), (7, 2100)):
            rows, B = T.comb_rows(n), brute(n)
            if want is not None:
                self.assertEqual(len(rows), want)                   # the triage's count of distinct rows at n = 7
            self.assertGreater(len(rows), 0)
            for coef, handle, teeth in rows:
                self.assertEqual(len(teeth), 3)
                hs = set(handle)
                self.assertTrue(all(set(t) & hs and set(t) - hs for t in teeth))
                self.assertEqual(sum(len(t) for t in teeth), len(set().union(*teeth)))
            least = min(sum(coef[k] for k in es) for coef, _, _ in rows for es in B.te)
            self.assertEqual(least, 10)                             # every comb row holds for every tour, tightly


class ExactThrough(PinsReasons, unittest.TestCase):
    def test_thru_is_the_least_tour_through_the_edge(self):
        for n, count in ((5, 3), (6, 3), (7, 3)):
            B = brute(n)
            for inst in panel(n, count, 1, 30, "thru"):
                through = B.through(B.costs(B.vec(inst.c)))
                for q, (a, b) in enumerate(edges(n)):
                    res, facts = run(inst, "THRU", K.edge_name(a, b))
                    self.assertEqual(res["outcome"], "yes")
                    self.assertTrue(all(isinstance(i, str) for i in accept(facts, res)))
                    up, low = res["records"]
                    self.assertEqual((up["rule"], low["rule"]), ("test:TOUR", "test:ENUM"))
                    self.assertEqual((hi(up), hi(low)), (through[q], through[q] - 1))
                    self.assertIn(K.edge_name(a, b), up["stmt"]["ctx"]["in"])
                    self.assertEqual(low["stmt"]["ctx"], core.context([K.edge_name(a, b)]))   # a number: no out edge
                    self.assert_reason("test:ENUM.bound", F.FactBase(KIND, inst).add(remake(low, pred={"hi": through[q]})))
                    pair = remake(low, ctx=([K.edge_name(a, b), "0-1" if (a, b) != (0, 1) else "0-2"], []))
                    self.assert_reason("test:ENUM.ctx", F.FactBase(KIND, inst).add(pair))


class ContextAndRestriction(PinsReasons, unittest.TestCase):
    """SECF and REST speak of the tours that avoid the edges the records exclude: their statements carry those
    edges out (level label), and only step R, from the exclusions, makes a bound on OPT of them."""

    def exclude_all(self, inst, facts, B, only=lambda q: True):
        cost = B.costs(B.vec(inst.c))
        _, lab, _ = B.labels(cost)
        for q, (a, b) in enumerate(edges(inst.n)):
            if lab[q] == "E" and only(q):
                res, _ = run(inst, "X3", K.edge_name(a, b), facts=facts)
                if res["outcome"] == "yes":
                    accept(facts, res)
        return cost, lab

    def test_a_bound_under_fixings_speaks_of_the_tours_that_avoid_them(self):
        found = 0
        B = brute(7)
        for inst in panel(7, 12, 1, 20, "secf"):
            facts = F.FactBase(KIND, inst)
            cost, lab = self.exclude_all(inst, facts, B, only=lambda q: q % 2 == 0)   # exclude every other edge
            through = B.through(cost)
            for q, (a, b) in enumerate(edges(7)):
                if q % 2 == 0:
                    continue
                res, _ = run(inst, "SECF", K.edge_name(a, b), facts=facts)
                if res["outcome"] != "yes":
                    continue
                rec = res["records"][0]
                self.assertIsInstance(facts.add(rec, core.Meter(CHECK)), str)
                out = rec["stmt"]["ctx"]["out"]
                self.assertTrue(out)
                self.assertTrue(all(facts.status(x) == "excluded" for x in out))
                self.assertTrue(tsp_true(inst, rec["stmt"]))
                gone = sum(1 << B.eid(*K.parse_edge(x, 7)) for x in out)
                allowed = [w for w, mk in zip(cost, B.tm) if mk >> q & 1 and not mk & gone]
                if allowed:                                                 # a bound on the tours it speaks of
                    self.assertLessEqual(hi(rec) + 1, min(allowed))
                if hi(rec) + 1 > through[q]:
                    found += 1                                              # and here it is not a bound on every tour
                    plain = remake(rec, ctx=(rec["stmt"]["ctx"]["in"], []))
                    self.assertFalse(tsp_true(inst, plain["stmt"]))
                    self.assert_reason("test:SUBTOUR.bound", F.FactBase(KIND, inst).add(plain))
        self.assertGreater(found, 0)

    def test_a_bound_under_fixings_needs_no_record_of_them_and_reads_nothing_alone(self):
        inst = panel(7, 1, 1, 20, "ctx")[0]
        facts = F.FactBase(KIND, inst)
        B = brute(7)
        cost, lab = self.exclude_all(inst, facts, B)
        target = next(K.edge_name(a, b) for q, (a, b) in enumerate(edges(7)) if lab[q] != "E")
        res, _ = run(inst, "SECF", target, facts=facts)
        rec = res["records"][0]
        self.assertTrue(rec["stmt"]["ctx"]["out"])
        other = F.FactBase(KIND, inst)                                       # a fact base without those exclusions
        self.assertIsInstance(other.add(rec, core.Meter(CHECK)), str)        # admitted: it is true of those tours
        res, _ = run(inst, "NN", facts=other)
        accept(other, res)
        other.close()
        self.assertEqual(other.status(target), "unknown")                    # nothing follows without step R's inputs
        self.assertEqual([x for x in other.store.ids() if other.store.record(x)["rule"] in ("OPTSUB", "SUM")], [])

    def test_restriction_closes_the_instance_from_the_elimination_side(self):
        B = brute(7)
        for inst in panel(7, 4, 1, 20, "rest"):
            facts = F.FactBase(KIND, inst)
            cost, lab = self.exclude_all(inst, facts, B)
            res, _ = run(inst, "REST", facts=facts)
            self.assertEqual(res["outcome"], "yes")
            got = accept(facts, res)
            self.assertTrue(all(isinstance(i, str) for i in got))
            low = res["records"][1]
            self.assertEqual(low["rule"], "test:RESTRICTED")
            self.assertEqual(hi(low) + 1, min(cost))
            self.assertTrue(all(facts.status(x) == "excluded" for x in low["stmt"]["ctx"]["out"]))
            facts.close()
            r = facts.readings()
            self.assertEqual((r.closed, r.lower[0], r.upper[0]), (True, min(cost), min(cost)))
            for q, (a, b) in enumerate(edges(7)):
                reading = facts.status(K.edge_name(a, b))
                self.assertEqual(reading == "excluded", lab[q] == "E" and reading != "unknown")
                self.assertFalse(reading == "witnessed" and lab[q] == "E")
            for i in facts.store.ids():
                self.assertTrue(tsp_true(inst, facts.statement(i)))
            if low["stmt"]["ctx"]["out"]:                                    # the enumeration counts what avoids X:
                more = remake(low, pred={"hi": hi(low) + 1})                 # one more is refused
                self.assert_reason("test:RESTRICTED.bound", F.FactBase(KIND, inst).add(more))


class WeakenedCertificates(PinsReasons, unittest.TestCase):
    """Each certificate, changed in one way that makes it prove less, is refused; malformed ones are refused too.
    Card 0024: each refusal is pinned to the guard that must make it; the control is the unchanged certificate,
    which differs from each changed one only in what that guard reads, and is accepted."""
    FAILS = {"JV": "test:JV.gain", "MAX3": "test:MAX3.margin"}

    def setUp(self):
        self.B = brute(7)
        self.inst = next(i for i in panel(7, 30, 1, 20, "weak") if self.rich(i))

    def rich(self, inst):
        cv = self.B.vec(inst.c)
        return (any(any(g > 0 for _, g in self.B.jv(cv, a, b)) for a, b in edges(7))
                and any(not any(m > 0 for _, m in self.B.max3(cv, a, b)) for a, b in edges(7)))

    def first_yes(self, test):
        for a, b in edges(7):
            res, _ = run(self.inst, test, K.edge_name(a, b))
            if res["outcome"] == "yes":
                return (a, b), res["records"][0]
        raise AssertionError("no edge passes " + test)

    def add(self, record):
        """What a fresh fact base answers: the record's id, or a refusal."""
        return F.FactBase(KIND, self.inst).add(record, core.Meter(CHECK))

    def accepts(self, record):
        self.assertIsInstance(self.add(record), str)

    def test_jv_and_max3_witnesses(self):
        for test in ("JV", "MAX3"):
            (a, b), rec = self.first_yes(test)
            self.accepts(rec)
            cv = self.B.vec(self.inst.c)
            table = self.B.jv(cv, a, b) if test == "JV" else self.B.max3(cv, a, b)
            self.assertTrue(any(val > 0 for _, val in table) and any(not val > 0 for _, val in table))
            for r, val in table:
                if val > 0:
                    self.accepts(remake(rec, cert={"r": r}))
                else:
                    self.assert_reason(self.FAILS[test], self.add(remake(rec, cert={"r": r})))
            for r in (a, b, -1, 7, "2", None):
                self.assert_reason("test:" + test + ".witness", self.add(remake(rec, cert={"r": r})))
            self.assert_reason("A.keys", self.add(remake(rec, cert={})))
            self.assert_reason("A.keys", self.add(remake(rec, cert={"r": 2, "kind": "jv"})))
            moved = dict(rec, stmt=dict(rec["stmt"], ctx=core.context(["0-6"])))
            self.assert_reason("A.id", self.add(moved))                                  # the core's
            e = K.edge_name(a, b)
            two = remake(rec, ctx=([e, "5-6" if e != "5-6" else "4-6"], []))
            self.assert_reason("test:" + test + ".ctx", self.add(two))
            self.assert_reason("test:" + test + ".pred", self.add(remake(rec, pred={"opt": 1})))
            self.assert_reason("test:" + test + ".pred", self.add(remake(rec, pred={"opt": 0, "hi": 99})))

    def test_exchange_certificates(self):
        for test in ("X2", "X3"):
            (a, b), rec = self.first_yes(test)
            cert = rec["cert"]
            self.accepts(rec)
            marked = list(K.marked_tours(7, a, b))
            self.assertEqual(len(cert["moves"]), 120)
            reasons = {"same": "test:XK.k", "far": "test:XK.k", "dearer": "test:XK.cost", "notatour": "test:XK.tour",
                       "short": "test:XK.moves", "k": "test:XK.moves"}
            for change in ("same", "far", "dearer", "short", "notatour", "k"):
                bad = copy.deepcopy(cert)
                if change == "same":
                    bad["moves"][5] = list(marked[5])
                elif change == "far":                                   # a cheaper tour, but too many edges away
                    cost5 = K.tour_cost(self.inst.c, marked[5])
                    far = next((t for t in self.B.tv if K.tour_cost(self.inst.c, t) < cost5
                                and len(K.tour_edges(marked[5]) - K.tour_edges(t)) > cert["k"]), None)
                    if far is None:
                        continue
                    bad["moves"][5] = list(far)
                elif change == "dearer":
                    best = min(range(120), key=lambda i: K.tour_cost(self.inst.c, marked[i]))
                    worse = [s for s in T.exchange_candidates(marked[best], 2)       # a neighbour that is no cheaper
                             if K.tour_cost(self.inst.c, s) >= K.tour_cost(self.inst.c, marked[best])
                             and K.tour_edges(s) != K.tour_edges(marked[best])]
                    self.assertTrue(worse)
                    bad["moves"][best] = list(worse[0])
                elif change == "short":
                    bad["moves"] = bad["moves"][:-1]
                elif change == "notatour":
                    bad["moves"][7] = [0, 1, 2, 3, 4, 5, 5]
                else:
                    bad["k"] = 4
                if bad != cert:
                    self.assert_reason(reasons[change], self.add(remake(rec, cert=bad)))
        # a 3-exchange does not prove X2. On this instance the X3 certificate may use no 3-exchange, and then it does
        # prove X2 (test_an_exchange_certificate_keeps_to_its_k has the case where it does not)
        (a, b), rec3 = self.first_yes("X3")
        cert3 = rec3["cert"]
        if any(len(K.tour_edges(t) - K.tour_edges(m)) == 3 for t, m in zip(K.marked_tours(7, a, b), cert3["moves"])):
            self.assert_reason("test:XK.k", self.add(remake(rec3, cert=dict(cert3, k=2))))
        else:
            self.accepts(remake(rec3, cert=dict(cert3, k=2)))

    def test_bound_certificates(self):
        e = K.edge_name(0, 1)
        names = {"TREE0": "test:ONETREE", "SEC": "test:SUBTOUR", "COMB": "test:SUBTOUR"}
        for test in ("TREE0", "SEC", "COMB"):
            res, _ = run(self.inst, test, e)
            rec = res["records"][0]
            self.assertEqual(rec["rule"], names[test])
            self.accepts(rec)
            self.assert_reason(names[test] + ".bound", self.add(remake(rec, pred={"hi": hi(rec) + 1})))
            self.accepts(remake(rec, pred={"hi": hi(rec) - 1}))           # a weaker statement is still proved
            self.assert_reason("A.keys", self.add(remake(rec, cert={})))
            key = "p" if test == "TREE0" else "pi"
            for bad in ("one half", "1/0", "0.5", json.loads("1.5")):     # a float, made without a float literal                    # card 0026 (SkeinRev card 0037, N5): refused,
                with self.subTest(bad=repr(bad)):                          # not raised on
                    cert = dict(rec["cert"], **{key: [bad] + rec["cert"][key][1:]})
                    if type(bad) is not str:                                 # no record holds a float: A1 refuses it
                        self.assert_reason("W.value", self.add(dict(rec, cert=cert)))
                    else:
                        self.assert_reason(names[test] + ".malformed", self.add(remake(rec, cert=cert)))
        res, _ = run(self.inst, "SEC", e)
        rec = res["records"][0]
        cert = rec["cert"]
        self.assertTrue(cert["mu"])
        self.assert_reason("test:SUBTOUR.mu", self.add(remake(rec, cert=dict(cert, mu=["-1"] + cert["mu"][1:]))))
        self.assert_reason("A.keys", self.add(remake(rec, cert=dict(cert, fixed=["2-3"]))))
        self.assert_reason("test:SUBTOUR.cut",
                           self.add(remake(rec, cert=dict(cert, cuts=cert["cuts"] + [[0, 0]], mu=cert["mu"] + ["1"]))))
        self.assert_reason("test:SUBTOUR.count", self.add(remake(rec, cert=dict(cert, mu=cert["mu"] + ["1"]))))
        bad_comb = {"handle": [0, 1, 2], "teeth": [[0, 3], [1, 4], [5, 6]], "nu": "1"}  # a tooth misses the handle
        self.assert_reason("test:SUBTOUR.comb", self.add(remake(rec, cert=dict(cert, combs=[bad_comb]))))
        overlap = {"handle": [0, 1, 2], "teeth": [[0, 3], [0, 4], [2, 5]], "nu": "1"}
        self.assert_reason("test:SUBTOUR.comb", self.add(remake(rec, cert=dict(cert, combs=[overlap]))))
        self.assert_reason("test:SUBTOUR.comb", self.add(remake(rec, cert=dict(cert, combs=[dict(overlap, x=1)]))))
        # a valid comb with a large multiplier proves only a weaker bound, so the statement is refused, not accepted
        good = {"handle": [0, 1, 2], "teeth": [[0, 3], [1, 4], [2, 5]], "nu": "1000"}
        got = K.subtour_bound(self.inst, dict(cert, combs=[good]), forced=(0, 1))
        self.assertLessEqual(got, self.B.through(self.B.costs(self.B.vec(self.inst.c)))[0])
        self.assert_reason("test:SUBTOUR.bound", self.add(remake(rec, cert=dict(cert, combs=[good]))))

    def test_the_lagrangian_bound_is_the_package_checker_plus_the_forced_term(self):
        for a, b in edges(7)[:6]:
            res, _ = run(self.inst, "SEC", K.edge_name(a, b))
            rec = res["records"][0]
            cert = rec["cert"]
            old = TC.check_subtour_cert(self.inst, {k: cert[k] for k in ("pi", "cuts", "mu")})
            self.assertEqual(K.subtour_bound(self.inst, cert, forced=(a, b)),
                             old["bound"] + max(Fraction(0), old["r"][(a, b)]))
            use = TC.fixings(self.inst, old["bound"], old["r"], 10 ** 9)[(a, b)][0]          # lemma L3c, with its ceiling
            self.assertEqual(hi(rec) + 1, use)

    def test_tours_and_wrong_forms(self):
        res, _ = run(self.inst, "NN")
        rec = res["records"][0]
        self.accepts(rec)
        ins = rec["stmt"]["ctx"]["in"]
        self.assertEqual(len(ins), 7)
        self.assert_reason("test:TOUR.cost", self.add(remake(rec, pred={"hi": hi(rec) - 1})))
        self.accepts(remake(rec, ctx=(ins[1:], [])))                     # fewer edges in: still true of that tour
        self.accepts(remake(rec, pred={"hi": hi(rec) + 1}))
        off = next(K.edge_name(a, b) for a, b in edges(7) if K.edge_name(a, b) not in ins)
        self.assert_reason("test:TOUR.ctx", self.add(remake(rec, ctx=(ins + [off], []))))
        self.accepts(remake(rec, ctx=(ins, [off])))                       # an edge out that the tour avoids
        self.assert_reason("test:TOUR.ctx", self.add(remake(rec, ctx=(ins[1:], [ins[0]]))))
        self.assert_reason("test:TOUR.tour", self.add(remake(rec, cert={"tour": [0, 1, 2, 3, 4, 5]})))
        self.assert_reason("test:TOUR.tour", self.add(remake(rec, cert={"tour": rec["cert"]["tour"][1:] +
                                                                       rec["cert"]["tour"][:1]})))   # not from city 0
        self.assert_reason("test:TOUR.pred", self.add(remake(rec, pred={"hi": hi(rec), "opt": 0})))
        self.assert_reason("test:TOUR.interval", self.add(remake(rec, op="<=", N=0)))
        self.assert_reason("test:TOUR.interval", self.add(remake(rec, N=2)))
        self.assert_reason("A.keys", self.add(remake(rec, cert={"r": 2})))
        self.assert_reason("A.keys", self.add(dict(core.make_record(rec["stmt"], "test:TOUR", None, (), None))))
        req = core.make_record(core.statement(K.NAME, rec["stmt"]["scope"], core.context((), ["0-1"]), {"opt": 0},
                                              "<=", 0), "test:JV", cert={"r": 2})
        self.assert_reason("test:JV.ctx", self.add(req))                 # no test proves a "required" statement
        other = remake(rec, scope="tsp:somewhere-else")
        self.assert_reason("S.scope", self.add(other))                   # the core's
        self.assert_reason("A.rule", self.add(core.make_record(rec["stmt"], "test:NONE", cert=rec["cert"])))
        facts = F.FactBase(KIND, self.inst)                              # a test takes no inputs (the core's)
        i = facts.add(rec, core.Meter(CHECK))
        self.assert_reason("R.inputs", facts.add(core.make_record(dict(rec["stmt"], pred={"hi": hi(rec) + 1}),
                                                                  "test:TOUR", None, [i], rec["cert"])))


UNIT4 = [[0 if i == j else 1 for j in range(4)] for i in range(4)]


class TrustedGuards(PinsReasons, unittest.TestCase):
    """Card 0023 (SkeinRev card 0032, N1): each guard of the trusted checker that no other test reached, on the
    reviewer's smallest case. The oracle shows each statement false; the test must refuse it with that guard's own
    label, so the test fails if the guard is removed. Each control changes only what the guard reads, and passes.
    Card 0024: then the guards that keep a certificate to its form. Card 0026 (SkeinRev card 0037, N1): a guard may be
    a disjunction, and a test of the whole guard can miss the loss of one half; the halves whose loss would let in a
    false statement are pinned on SkeinRev's smallest cases, each shown false here by enumeration."""

    def verdict(self, c, ins, outs, pred, op, N, test, cert):
        """What a fresh store answers for the record by test:`test` on the instance c."""
        inst = inst_of(c)
        st = core.statement(K.NAME, scope_of(inst), core.context(ins, outs), pred, op, N)
        return F.FactBase(KIND, inst).add(core.make_record(st, "test:" + test, cert=cert), core.Meter(CHECK))

    def ok(self, got):
        self.assertIsInstance(got, str, got)

    def false(self, c, ins, outs, pred, op, N):
        inst = inst_of(c)
        st = core.statement(K.NAME, scope_of(inst), core.context(ins, outs), pred, op, N)
        return not tsp_true(inst, st)

    def test_n1a_an_exchange_move_must_be_strictly_cheaper(self):
        # K4 with unit costs: all three tours are optimal and 0-1 lies on two, so excluded(0-1) is false; each marked
        # tour's move is another tour, two edges away, of equal cost
        B = brute(4)
        self.assertEqual(B.labels(B.costs(B.vec(UNIT4)))[1][B.eid(0, 1)], "O")
        cert = {"k": 2, "moves": [[0, 2, 1, 3], [0, 2, 1, 3]]}
        self.assertEqual([len(K.tour_edges(t) - K.tour_edges((0, 2, 1, 3))) for t in K.marked_tours(4, 0, 1)], [2, 2])
        self.assertTrue(self.false(UNIT4, ["0-1"], [], {"opt": 0}, "<=", 0))
        self.assert_reason("test:XK.cost", self.verdict(UNIT4, ["0-1"], [], {"opt": 0}, "<=", 0, "XK", cert))
        dear = [row[:] for row in UNIT4]
        dear[0][1] = dear[1][0] = 2                                     # control: the same moves are now cheaper
        self.assertEqual(B.labels(B.costs(B.vec(dear)))[1][B.eid(0, 1)], "E")
        self.ok(self.verdict(dear, ["0-1"], [], {"opt": 0}, "<=", 0, "XK", cert))

    def test_an_exchange_certificate_keeps_to_its_k(self):
        # (N1, low priority: not a soundness condition, but a policy that credits "X2 succeeded" needs it) every
        # move below is a strictly cheaper tour three edges away: it proves X3, not X2
        n, B = 5, brute(5)
        c = [[0 if i == j else 1 for j in range(n)] for i in range(n)]
        c[0][1] = c[1][0] = 100
        moves = [list(next(s for s in B.tv if (0, 1) not in K.tour_edges(s)
                           and len(K.tour_edges(t) - K.tour_edges(s)) == 3)) for t in K.marked_tours(n, 0, 1)]
        cert = {"k": 3, "moves": moves}
        self.ok(self.verdict(c, ["0-1"], [], {"opt": 0}, "<=", 0, "XK", cert))
        self.assert_reason("test:XK.k", self.verdict(c, ["0-1"], [], {"opt": 0}, "<=", 0, "XK", dict(cert, k=2)))

    def test_n1b_the_one_tree_bound_adds_twice_the_sum_of_p(self):
        # K4 with unit costs and p = (-1, -1, -1, -1): the bound is 4 for every edge, and 2 sum p = -8, so with that
        # term's sign flipped (or the term dropped) the bound would be 20 (or 12) and Cnt[e+ ; hi = 4] <= 0 would
        # pass, although every tour costs 4
        B = brute(4)
        through = B.through(B.costs(B.vec(UNIT4)))
        cert = {"root": 0, "p": ["-1"] * 4}
        for a, b in edges(4):
            e = K.edge_name(a, b)
            self.assertEqual(through[B.eid(a, b)], 4)
            self.assert_reason("test:ONETREE.bound", self.verdict(UNIT4, [e], [], {"hi": 4}, "<=", 0, "ONETREE", cert))
            self.ok(self.verdict(UNIT4, [e], [], {"hi": 3}, "<=", 0, "ONETREE", cert))             # control

    def test_n1c_a_bound_under_fixings_reaches_opt_only_through_exclusions(self):
        # n = 5 with one optimal tour, 0-1-2-4-3 of cost 33, so 0-1 and 0-3 are in it. With 0-3 left out the least
        # tour through 0-1 costs 37, which the LP certificate below proves: Cnt[0-1+ 0-3- ; hi = 36] <= 0 is true.
        # Read without its out edge it would let the incumbent 33 exclude 0-1, which every optimal tour uses. Card
        # 0023 refused such a context of the wrong form; here the record speaks of the tours that avoid 0-3, OPTSUB
        # cannot move it to 0-1+ (OPTSUB.interval), and close() makes no label of it, for 0-3 is not excluded
        c = [[0, 7, 7, 2, 7], [7, 0, 15, 16, 11], [7, 15, 0, 9, 6], [2, 16, 9, 0, 3], [7, 11, 6, 3, 0]]
        B = brute(5)
        cost = B.costs(B.vec(c))
        opt, lab, count = B.labels(cost)
        self.assertEqual((opt, count, lab[B.eid(0, 1)], lab[B.eid(0, 3)]), (33, 1, "R", "R"))
        self.assertEqual(min(w for w, mk in zip(cost, B.tm) if mk >> B.eid(0, 1) & 1 and not mk >> B.eid(0, 3) & 1), 37)
        cert = {"pi": ["2", "10", "5", "3", "0"], "cuts": [[3, 4]], "mu": ["1"], "combs": []}
        inst = inst_of(c)
        facts = F.FactBase(KIND, inst)
        s = scope_of(inst)
        bound = core.make_record(core.statement(K.NAME, s, core.context(["0-1"], ["0-3"]), {"hi": 36}, "<=", 0),
                                 "test:SUBTOUR", cert=cert)
        b = facts.add(bound, core.Meter(CHECK))
        self.ok(b)
        self.assert_reason("test:SUBTOUR.bound", self.verdict(c, ["0-1"], [], {"hi": 36}, "<=", 0, "SUBTOUR", cert))
        tour = core.make_record(core.statement(K.NAME, s, core.context(["0-1", "1-2", "2-4", "3-4", "0-3"]),
                                               {"hi": 33}, ">=", 1), "test:TOUR", cert={"tour": [0, 1, 2, 4, 3]})
        t = facts.add(tour, core.Meter(CHECK))
        self.ok(t)
        label = core.statement(K.NAME, s, core.context(["0-1"]), {"opt": 0}, "<=", 0)
        self.assert_reason("OPTSUB.interval", facts.add(core.make_record(label, "OPTSUB", inputs=[b, t])))
        made = [facts.statement(i) for i in facts.close()]          # D2 may say no optimal tour is in 0-1+ 0-3-:
        self.assertTrue(all(tsp_true(inst, st) for st in made))      # true, and about those tours only
        self.assertEqual([st for st in made if st["ctx"]["in"] == ["0-1"] and not st["ctx"]["out"]], [])
        self.assertEqual(facts.status("0-1"), "unknown")
        # and a bound on the tours that avoid an edge of the optimal tour is no bound on OPT: the tours of this K4
        # cost 6 (0-1-3-2), 8 and 10; the one tour without 0-1 costs 10, so Cnt[0-1- ; hi = 9] <= 0 is true, but
        # the root bound it would give is false
        c4 = [[0, 1, 2, 3], [1, 0, 3, 2], [2, 3, 0, 1], [3, 2, 1, 0]]
        self.assertEqual(sorted(brute(4).costs(brute(4).vec(c4))), [6, 8, 10])
        inst4 = inst_of(c4)
        facts = F.FactBase(KIND, inst4)
        rest = core.make_record(core.statement(K.NAME, scope_of(inst4), core.context((), ["0-1"]), {"hi": 9}, "<=", 0),
                                "test:RESTRICTED")
        r = facts.add(rest, core.Meter(CHECK))
        self.ok(r)
        self.assertTrue(self.false(c4, [], [], {"hi": 9}, "<=", 0))
        root = core.statement(K.NAME, scope_of(inst4), core.ROOT, {"hi": 9}, "<=", 0)
        self.assert_reason("WEAKEN.interval", facts.add(core.make_record(root, "WEAKEN", inputs=[r])))
        self.assertEqual(facts.close(), [])
        self.assertIsNone(facts.readings().lower)
        self.assert_reason("test:RESTRICTED.bound", self.verdict(c4, [], [], {"hi": 9}, "<=", 0, "RESTRICTED", {}))
        self.ok(self.verdict(c4, [], [], {"hi": 5}, "<=", 0, "RESTRICTED", {}))                  # control: OPT 6

    def test_n1d_comb_teeth_are_disjoint_and_cross_the_handle(self):
        # pi = 0 and nu = 1, with costs equal to the comb's coefficients, so the certificate's bound is exactly 10;
        # a tour through the edge costs 8. The last row is the control: a valid comb, where every tour costs >= 10
        for n, handle, teeth, e, least, bad in (
                (4, [0, 1], [[0, 2], [1, 3], [0, 2]], (0, 1), 8, True),
                (4, [0, 1], [[0, 2], [1, 3], [1, 3]], (0, 1), 8, True),          # card 0026: every pair
                (4, [0, 1], [[0, 2], [0, 2], [1, 3]], (0, 1), 8, True),
                (5, [0, 1, 2], [[0, 3], [1, 4], [2]], (0, 2), 8, True),           # a tooth inside the handle
                (6, [0, 1, 2], [[0, 3], [1, 4], [2, 5]], (0, 1), 10, False)):
            sets = [handle] + teeth
            c = [[sum(1 for s in sets if (u in s) != (v in s)) for v in range(n)] for u in range(n)]
            B = brute(n)
            self.assertEqual(B.through(B.costs(B.vec(c)))[B.eid(*e)], least)
            cert = {"pi": ["0"] * n, "cuts": [], "mu": [], "combs": [{"handle": handle, "teeth": teeth, "nu": "1"}]}
            got = self.verdict(c, [K.edge_name(*e)], [], {"hi": 9}, "<=", 0, "SUBTOUR", cert)
            if bad:
                self.assert_reason("test:SUBTOUR.comb", got)
            else:
                self.ok(got)

    def test_n1e_the_restricted_enumeration_bounds_by_its_least_tour(self):
        # n = 4, OPT 47: Cnt[root ; hi = 47] <= 0 (lower 48) is false
        c = [[0, 17, 9, 16], [17, 0, 16, 11], [9, 16, 0, 10], [16, 11, 10, 0]]
        self.assertEqual(min(brute(4).costs(brute(4).vec(c))), 47)
        self.assert_reason("test:RESTRICTED.bound", self.verdict(c, [], [], {"hi": 47}, "<=", 0, "RESTRICTED", {}))
        self.ok(self.verdict(c, [], [], {"hi": 46}, "<=", 0, "RESTRICTED", {}))                  # control

    # card 0024: the form guards. K4 with unit costs: every tour costs 4

    def test_a_one_tree_certificate_is_about_one_edge_and_well_formed(self):
        cert = {"root": 0, "p": ["0"] * 4}                                  # the forced 1-tree weighs 4
        self.ok(self.verdict(UNIT4, ["0-1"], [], {"hi": 3}, "<=", 0, "ONETREE", cert))           # control
        self.assert_reason("test:ONETREE.ctx", self.verdict(UNIT4, ["0-1", "2-3"], [], {"hi": 3}, "<=", 0, "ONETREE", cert))
        self.assert_reason("test:ONETREE.ctx", self.verdict(UNIT4, ["0-1"], ["2-3"], {"hi": 3}, "<=", 0, "ONETREE", cert))
        self.assert_reason("test:ONETREE.pred", self.verdict(UNIT4, ["0-1"], [], {"hi": 3, "opt": 0}, "<=", 0,
                                                             "ONETREE", cert))
        for bad in (dict(cert, root=4), dict(cert, p=["0"] * 3), dict(cert, root="0")):
            self.assert_reason("test:ONETREE.cert", self.verdict(UNIT4, ["0-1"], [], {"hi": 3}, "<=", 0, "ONETREE", bad))
        # card 0026: no potential too many either. A fifth one enters the bound's 2 sum p and no edge's weight, so it
        # would prove Cnt[0-1+ ; hi = 5] <= 0
        self.assert_reason("test:ONETREE.cert", self.verdict(UNIT4, ["0-1"], [], {"hi": 5}, "<=", 0, "ONETREE",
                                                             dict(cert, p=["0"] * 4 + ["1"])))

    def test_a_one_edge_certificate_takes_no_other_context(self):
        # card 0026 (SkeinRev card 0037, N4): form rules, not soundness (a statement proved without an out edge is
        # true with it). JV, MAX3, XK, ONETREE and ENUM take the context e+ exactly; TOUR takes any its tour satisfies
        dear = [row[:] for row in UNIT4]
        dear[0][1] = dear[1][0] = 9                                     # 0-1 lies on no optimal tour
        xk = [[0, 2, 1, 3], [0, 2, 1, 3]]
        for c, pred, test, cert in ((dear, {"opt": 0}, "JV", {"r": 2}), (dear, {"opt": 0}, "MAX3", {"r": 2}),
                                    (dear, {"opt": 0}, "XK", {"k": 2, "moves": xk}),
                                    (UNIT4, {"hi": 3}, "ONETREE", {"root": 0, "p": ["0"] * 4}),
                                    (UNIT4, {"hi": 3}, "ENUM", {})):
            with self.subTest(test=test):
                self.ok(self.verdict(c, ["0-1"], [], pred, "<=", 0, test, cert))
                self.assert_reason("test:" + test + ".ctx", self.verdict(c, ["0-1"], ["0-2"], pred, "<=", 0, test, cert))
                self.assert_reason("test:" + test + ".ctx", self.verdict(c, [], [], pred, "<=", 0, test, cert))
        tour = {"tour": [0, 1, 2, 3]}
        self.ok(self.verdict(UNIT4, ["0-1"], ["0-2"], {"hi": 4}, ">=", 1, "TOUR", tour))
        self.assert_reason("test:TOUR.ctx", self.verdict(UNIT4, ["0-1"], ["1-2"], {"hi": 4}, ">=", 1, "TOUR", tour))

    def test_out_edges_are_distinct_edge_names(self):
        cert = {"pi": ["0"] * 4, "cuts": [], "mu": [], "combs": []}          # bound 1 with the forced edge
        self.ok(self.verdict(UNIT4, ["0-1"], ["0-2"], {"hi": 0}, "<=", 0, "SUBTOUR", cert))     # control
        inst = inst_of(UNIT4)
        facts = F.FactBase(KIND, inst)
        for outs, label in ((["0-2", "0-2"], "S.ctx"), ("0-2", "K.ctx"), (["0-9"], "K.ctx"), (["2-0"], "K.ctx"),
                            (["0-3", "0-2"], "S.ctx")):
            st = core.statement(K.NAME, scope_of(inst), {"in": ["0-1"], "out": outs}, {"hi": 0}, "<=", 0)
            with self.subTest(outs=outs):
                self.assert_reason(label, facts.add(core.make_record(st, "test:SUBTOUR", cert=cert)))

    def test_a_subtour_bound_is_about_one_edge_in_or_about_every_tour(self):
        cert = {"pi": ["0"] * 4, "cuts": [], "mu": [], "combs": []}
        self.ok(self.verdict(UNIT4, ["0-1"], [], {"hi": 0}, "<=", 0, "SUBTOUR", cert))         # controls
        self.ok(self.verdict(UNIT4, [], [], {"hi": -1}, "<=", 0, "SUBTOUR", cert))
        self.assert_reason("test:SUBTOUR.bound", self.verdict(UNIT4, [], [], {"hi": 0}, "<=", 0, "SUBTOUR", cert))
        self.assert_reason("test:SUBTOUR.ctx", self.verdict(UNIT4, ["0-1", "2-3"], [], {"hi": 0}, "<=", 0, "SUBTOUR",
                                                            cert))
        self.assert_reason("test:SUBTOUR.pred", self.verdict(UNIT4, [], [], {"opt": 0}, "<=", 0, "SUBTOUR", cert))

    def test_the_forced_edge_is_not_out(self):
        cert = {"pi": ["0"] * 4, "cuts": [], "mu": [], "combs": []}
        self.ok(self.verdict(UNIT4, ["0-1"], ["0-2"], {"hi": 0}, "<=", 0, "SUBTOUR", cert))     # control
        inst = inst_of(UNIT4)
        st = core.statement(K.NAME, scope_of(inst), {"in": ["0-1"], "out": ["0-1"]}, {"hi": 0}, "<=", 0)
        self.assert_reason("S.ctx", F.FactBase(KIND, inst).add(core.make_record(st, "test:SUBTOUR", cert=cert)))

    def test_the_forced_edge_is_an_edge(self):
        # card 0026 (SkeinRev card 0037, N2): the test cannot reach this guard, since parse_edge gives u < v < n. It is
        # what stops a direct caller that names an edge the other way round
        cert = {"pi": ["0"] * 4, "cuts": [], "mu": []}
        self.assertEqual(K.subtour_bound(inst_of(UNIT4), cert, forced=(0, 1)), 1)                # control
        self.assert_reason("the forced edge is not an edge", K.subtour_bound(inst_of(UNIT4), cert, forced=(1, 0)))

    def test_the_restricted_enumeration_proves_a_bound_with_no_edge_in(self):
        self.ok(self.verdict(UNIT4, [], [], {"hi": 3}, "<=", 0, "RESTRICTED", {}))               # control
        self.assert_reason("test:RESTRICTED.ctx", self.verdict(UNIT4, ["0-1"], [], {"hi": 3}, "<=", 0, "RESTRICTED", {}))
        self.assert_reason("test:RESTRICTED.pred", self.verdict(UNIT4, [], [], {"opt": 0}, "<=", 0, "RESTRICTED", {}))
        self.ok(self.verdict(UNIT4, [], ["0-1"], {"hi": 3}, "<=", 0, "RESTRICTED", {}))          # control: 0-2-1-3
        self.assert_reason("test:RESTRICTED.none", self.verdict(UNIT4, [], ["0-1", "0-2"], {"hi": 3}, "<=", 0,
                                                                "RESTRICTED", {}))               # city 0 keeps one edge

    def test_a_comb_has_three_teeth_of_distinct_cities(self):
        # n = 6 with costs equal to the comb's coefficients (test_n1d's control): the valid comb proves 10
        handle, teeth = [0, 1, 2], [[0, 3], [1, 4], [2, 5]]
        c = [[sum(1 for s in [handle] + teeth if (u in s) != (v in s)) for v in range(6)] for u in range(6)]
        cert = {"pi": ["0"] * 6, "cuts": [], "mu": []}

        def comb(t):
            return dict(cert, combs=[{"handle": handle, "teeth": t, "nu": "1"}])
        self.ok(self.verdict(c, ["0-1"], [], {"hi": 9}, "<=", 0, "SUBTOUR", comb(teeth)))       # control
        self.assert_reason("test:SUBTOUR.comb", self.verdict(c, ["0-1"], [], {"hi": 9}, "<=", 0, "SUBTOUR",
                                                             comb(teeth[:2])))
        # card 0026: and not four. n = 8, each cost the number of the four teeth an edge crosses: the least tour costs 8,
        # but with one multiplier more, for the fifth cut, the comb's constant 10 - 4 * 2 would prove lower(10)
        four = [[0, 4], [1, 5], [2, 6], [3, 7]]
        c8 = [[sum(1 for s in four if (u in s) != (v in s)) for v in range(8)] for u in range(8)]
        self.assertEqual(min(brute(8).costs(brute(8).vec(c8))), 8)
        self.assert_reason("test:SUBTOUR.comb", self.verdict(c8, [], [], {"hi": 9}, "<=", 0, "SUBTOUR", dict(
            cert, pi=["0"] * 8, mu=["0"], cuts=[[0]], combs=[{"handle": [0, 1, 2, 3], "teeth": four, "nu": "1"}])))
        for t in ([[0, 3], [1, 4], [2, 6]], [[0, 3], [1, 4], [2, 5, 5]]):
            self.assert_reason("test:SUBTOUR.comb", self.verdict(c, ["0-1"], [], {"hi": 9}, "<=", 0, "SUBTOUR", comb(t)))


class PreconditionsAndBudgets(PinsReasons, unittest.TestCase):
    def test_outside_a_precondition_reads_unknown(self):
        asym = TI.make_instance([[0, 1, 2, 3], [4, 0, 5, 6], [7, 8, 0, 9], [1, 2, 3, 0]], False)
        three = TI.make_instance([[0, 1, 2], [1, 0, 3], [2, 3, 0]], True)
        for inst in (asym, three):
            for test, target in (("JV", "0-1"), ("NN", None), ("ROOT", None)):
                res = KIND.run(inst, test, target, F.FactView("none", ()), core.Meter(BIG))
                self.assertEqual((res["outcome"], res["records"]), ("unknown", []))
                self.assertTrue(res["stop"].startswith("precondition"))
            store = core.Store([K.KIND])                                     # and the record kind refuses it (K0)
            self.assert_reason("K0", store.register(K.NAME, {"c": [list(r) for r in inst.c], "n": inst.n,
                                                             "symmetric": 1}))
            with self.assertRaises(ValueError):
                F.FactBase(KIND, inst)
        eight = panel(8, 1, 1, 20, "eight")[0]
        res, _ = run(eight, "COMB", "0-1")
        self.assertEqual(res["outcome"], "unknown")
        self.assertTrue(res["stop"].startswith("precondition"))
        with self.assertRaises(ValueError):
            run(eight, "JV", "0-8")
        with self.assertRaises(ValueError):
            run(eight, "NN", "0-1")

    def test_a_budget_reads_unknown_and_more_budget_answers(self):
        inst = panel(7, 1, 1, 20, "budget")[0]
        for test, unit in (("X3", "tour"), ("X2", "tour"), ("SEC", "pivot"), ("COMB", "row"), ("MAX3", "cmp"),
                           ("JV", "cmp"), ("TREE0", "edge"), ("THRU", "tour")):
            small = dict(BIG)
            small[unit] = 1
            res, _ = run(inst, test, "0-1", caps=small)
            self.assertEqual((res["outcome"], res["stop"], res["records"]), ("unknown", "budget: " + unit, []))
            res, _ = run(inst, test, "0-1")
            self.assertIn(res["outcome"], ("yes", "no"))
        for unit, caps in (("pivot", dict(BIG, pivot=1)), ("pivot", dict(BIG, pivot=12)), ("round", dict(BIG, round=1))):
            res, _ = run(panel(8, 1, 1, 20, "root-budget")[0], "ROOT", caps=caps)
            self.assertEqual((res["outcome"], res["stop"], res["records"]), ("unknown", "budget: " + unit, []), caps[unit])
        missing = {u: 10 for u in TK.UNITS if u != "tour"}
        with self.assertRaises(ValueError):                             # a search with no stated bound is refused
            run(inst, "X3", "0-1", caps=missing)

    def test_charges_are_functions_of_the_instance_and_action(self):
        inst = panel(7, 1, 1, 20, "charge")[0]
        for test in ("JV", "MAX3", "X2", "X3", "TREE0", "SEC", "COMB"):
            spent = []
            for _ in range(2):
                meter = core.Meter(BIG)
                KIND.run(inst, test, "2-5", F.FactBase(KIND, inst).view(), meter)
                spent.append(dict(meter.spent))
            self.assertEqual(spent[0], spent[1])
            self.assertTrue(spent[0] and all(type(v) is int and v > 0 for v in spent[0].values()))

    def test_check_charges_are_those_of_the_checker_before_the_move(self):
        # SPEC section 11, check 5: the unit check counts TOUR n, JV n - 3, MAX3 its patterns, XK one per marked tour,
        # ONETREE n^2, SUBTOUR n^2 (1 + cuts + 4 combs), ENUM one per marked tour, RESTRICTED one per path extension
        # (the instances: the hash panel "check-charge", at most 10 of them, until every test has been seen)
        n = 7
        expected = {"TOUR": lambda r: n, "JV": lambda r: n - 3, "MAX3": lambda r: T.max3_pattern_count(n),
                    "XK": lambda r: 120, "ONETREE": lambda r: n * n, "ENUM": lambda r: 120,
                    "SUBTOUR": lambda r: n * n * (1 + len(r["cert"]["cuts"]) + 4 * len(r["cert"]["combs"]))}
        makes = {"JV": {"JV"}, "MAX3": {"MAX3"}, "X3": {"XK"}, "TREE0": {"ONETREE"}, "COMB": {"SUBTOUR"},
                 "THRU": {"TOUR", "ENUM"}}
        seen = set()
        for inst in panel(7, 10, 1, 20, "check-charge"):
            for a, b in edges(7):
                for test, names in makes.items():
                    if names <= seen:
                        continue
                    res, _ = run(inst, test, K.edge_name(a, b))
                    for rec in res["records"]:
                        name = rec["rule"][5:]
                        meter = core.Meter(CHECK)
                        self.assertIsInstance(F.FactBase(KIND, inst).add(rec, meter), str)
                        self.assertEqual(meter.spent, {"check": expected[name](rec)}, name)
                        seen.add(name)
            if seen == set(expected):
                break
        self.assertEqual(seen, set(expected))
        res, _ = run(inst, "REST", facts=F.FactBase(KIND, inst))
        low = res["records"][1]
        counted = []
        K.restricted_best(inst.c, [], lambda k: counted.append(k))
        meter = core.Meter(CHECK)
        self.assertIsInstance(F.FactBase(KIND, inst).add(low, meter), str)
        self.assertEqual(meter.spent, {"check": sum(counted)})


class Separation(unittest.TestCase):
    def test_x3_and_max3_do_not_use_each_other(self):
        inst = panel(7, 1, 1, 20, "separate")[0]
        want = {t: [run(inst, t, K.edge_name(a, b))[0]["outcome"] for a, b in edges(7)] for t in ("MAX3", "X3", "X2")}

        def boom(*args, **kw):
            raise AssertionError("one test called into another")
        real = (K.max3_margin, K.jv_gain, T.exchange_candidates)
        try:
            K.max3_margin = K.jv_gain = boom
            for t in ("X3", "X2"):
                self.assertEqual([run(inst, t, K.edge_name(a, b))[0]["outcome"] for a, b in edges(7)], want[t])
            K.max3_margin, K.jv_gain = real[0], real[1]
            T.exchange_candidates = boom
            self.assertEqual([run(inst, "MAX3", K.edge_name(a, b))[0]["outcome"] for a, b in edges(7)], want["MAX3"])
        finally:
            K.max3_margin, K.jv_gain, T.exchange_candidates = real

    def test_no_code_reads_the_implication_table(self):
        users = []
        for name in ("core", "facts", "readonly", "replay", "tsp_check", "tsp_tests", "tsp_kind", "controllers",
                     "harness", "__init__"):
            text = read_bytes(S.os.path.join(S.FOLDER, name + ".py")).decode("utf-8")
            if "IMPLICATIONS" in text:
                users.append(name)
            if name != "tsp_kind":
                self.assertNotIn("Theorem X", text.replace("(Theorem X) are author evidence only", ""))
        self.assertEqual(users, ["tsp_kind"])
        unreviewed = [i for i in TK.IMPLICATIONS if (i["from"], i["to"]) == ("MAX3", "X3")]
        self.assertEqual(len(unreviewed), 1)
        self.assertIn("not to be relied on", unreviewed[0]["status"])

    def test_the_checker_imports_no_proposer(self):
        import ast
        tree = ast.parse(read_bytes(S.os.path.join(S.FOLDER, "tsp_check.py")))
        names = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                names |= {a.name for a in node.names}
            elif isinstance(node, ast.ImportFrom):
                names |= {("." * node.level) + (node.module or "") + ":" + a.name for a in node.names}
        self.assertEqual(names, {"collections:namedtuple", "fractions:Fraction", "itertools:combinations",
                                 "itertools:permutations", "skeinlab:tspcheck", ".core:Refusal", ".core:Refused",
                                 ".core:canon", ".core:rational", ".core:refused", ".core:sha256"})


if __name__ == "__main__":
    unittest.main()
