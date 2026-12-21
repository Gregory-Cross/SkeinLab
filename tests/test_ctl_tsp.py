"""The TSP tests of the controller core against the definitions (card 0021): each test alone, against a
brute-force oracle written from the definitions (tests/ctl_support.Brute), with its certificate checked by
tsp_check, weakened certificates refused, each guard of the checker on its smallest false claim (card 0023),
preconditions and budgets read as unknown, and no test leaning on another. Every negative test names the guard
that must refuse by its exact reason (card 0024), so it fails when that guard is removed even if another guard
would still refuse."""
import copy
import itertools
import unittest
from fractions import Fraction

from skeinlab import tspcheck as TC
from skeinlab import tspinst as TI
from skeinlab.util import read_bytes
from tests import ctl_support as S

core = S.core
K = S.module("tsp_check")
T = S.module("tsp_tests")
TK = S.module("tsp_kind")
KIND = TK.TSPKind()
BIG = {u: 10 ** 8 for u in TK.UNITS}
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
    facts = core.FactBase(KIND, inst) if facts is None else facts
    res = KIND.run(inst, test, target, facts, core.Meter(BIG if caps is None else caps))
    return res, facts


def accept(facts, res):
    return [facts.add(claim, cert, core.Meter({"check": 10 ** 8})) for claim, cert in res["claims"]]


def edges(n):
    return list(itertools.combinations(range(n), 2))


class PinsReasons:
    """Card 0024: a negative test states the reason of the guard that must refuse, inside a subtest labelled with
    that reason, so a failure names the guard (the mutant table of card 0024 reads the labels)."""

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
                self.assertLessEqual(Fraction(res["claims"][0][0]["value"]), opt)
                self.assertEqual(res["evidence"]["value"], res["evidence"]["lp_value"])      # dual value = LP value
                for q, (a, b) in enumerate(edges(n)):
                    vals = {}
                    for test in ("TREE0", "SEC") + (("COMB",) if n == 7 else ()):
                        res, facts = run(inst, test, K.edge_name(a, b))
                        self.assertEqual(res["outcome"], "yes")
                        self.assertTrue(all(isinstance(i, str) for i in accept(facts, res)), (test, a, b))
                        self.assertLessEqual(Fraction(res["claims"][0][0]["value"]), through[q])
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
                    up, low = res["claims"][0][0], res["claims"][1][0]
                    self.assertEqual((Fraction(up["value"]), Fraction(low["value"])), (through[q], through[q]))
                    self.assertIn(K.edge_name(a, b), up["atoms"])
                    self.assertEqual(facts.numeric_bound(low["atoms"]), through[q])          # a number: no context
                    more = core.make_claim(low["scope"], "through", low["atoms"], value=through[q] + 1)
                    self.assert_reason("a marked tour is cheaper than the claim",
                                       core.FactBase(KIND, inst).add(more, {"kind": "enumeration"}))
                    pair = core.make_claim(low["scope"], "through", low["atoms"] + ["0-1" if (a, b) != (0, 1) else "0-2"],
                                           value=through[q])
                    self.assert_reason("this certificate proves a context-free claim about one edge",
                                       core.FactBase(KIND, inst).add(pair, {"kind": "enumeration"}))


class ContextAndRestriction(PinsReasons, unittest.TestCase):
    NOT_EXACT = "the fixed edges are not exactly the edges the context excludes"
    def exclude_all(self, inst, facts, B, only=lambda q: True):
        cost = B.costs(B.vec(inst.c))
        _, lab, _ = B.labels(cost)
        for q, (a, b) in enumerate(edges(inst.n)):
            if lab[q] == "E" and only(q):
                res, _ = run(inst, "X3", K.edge_name(a, b), facts=facts)
                if res["outcome"] == "yes":
                    accept(facts, res)
        return cost, lab

    def test_a_bound_under_fixings_yields_labels_and_is_no_number(self):
        found = 0
        B = brute(7)
        for inst in panel(7, 12, 1, 20, "secf"):
            facts = core.FactBase(KIND, inst)
            cost, lab = self.exclude_all(inst, facts, B, only=lambda q: q % 2 == 0)   # exclude every other edge
            through = B.through(cost)
            for q, (a, b) in enumerate(edges(7)):
                if q % 2 == 0:
                    continue
                res, _ = run(inst, "SECF", K.edge_name(a, b), facts=facts)
                if res["outcome"] != "yes":
                    continue
                claim, cert = res["claims"][0]
                got = facts.add(claim, cert)
                self.assertIsInstance(got, str)
                self.assertTrue(claim["context"])
                self.assertEqual(facts.levels[got], "label")
                self.assertIsNone(facts.numeric_bound(claim["atoms"]))      # not usable as a number
                gone = sum(1 << k for k, f in enumerate(edges(7)) if facts.status(K.edge_name(*f)) == "excluded")
                allowed = [w for w, mk in zip(cost, B.tm) if mk >> q & 1 and not mk & gone]
                if allowed:                                                 # a bound on the tours it speaks of
                    self.assertLessEqual(Fraction(claim["value"]), min(allowed))
                if Fraction(claim["value"]) > through[q]:
                    found += 1                                              # and here it is not a bound on every tour
                    plain = core.make_claim(claim["scope"], "through", claim["atoms"], value=claim["value"])
                    self.assert_reason(self.NOT_EXACT, facts.add(plain, cert))   # the context cannot be dropped
        self.assertGreater(found, 0)

    def test_fixings_need_their_context(self):
        inst = panel(7, 1, 1, 20, "ctx")[0]
        facts = core.FactBase(KIND, inst)
        B = brute(7)
        cost, lab = self.exclude_all(inst, facts, B)
        target = next(K.edge_name(a, b) for q, (a, b) in enumerate(edges(7)) if lab[q] != "E")
        res, _ = run(inst, "SECF", target, facts=facts)
        claim, cert = res["claims"][0]
        self.assertTrue(claim["context"])
        short = core.make_claim(claim["scope"], "through", claim["atoms"], value=claim["value"],
                                context=claim["context"][1:])
        self.assert_reason(self.NOT_EXACT, facts.add(short, cert))
        other = core.FactBase(KIND, inst)                                    # a fact base without those labels
        self.assert_reason("the context of a checked claim must name excluded or required claims of the fact base",
                           other.add(claim, cert))                          # the core refuses it first
        self.assertIsInstance(facts.add(claim, cert), str)

    def test_restriction_closes_the_instance_from_the_elimination_side(self):
        B = brute(7)
        for inst in panel(7, 4, 1, 20, "rest"):
            facts = core.FactBase(KIND, inst)
            cost, lab = self.exclude_all(inst, facts, B)
            res, _ = run(inst, "REST", facts=facts)
            self.assertEqual(res["outcome"], "yes")
            got = accept(facts, res)
            self.assertTrue(all(isinstance(i, str) for i in got))
            low, cert = res["claims"][1]
            self.assertEqual(Fraction(low["value"]), min(cost))
            self.assertEqual(facts.levels[low["id"]], "label" if low["context"] else "numeric")
            facts.close()
            self.assertEqual(Fraction(facts.opt()["value"]), min(cost))
            for q, (a, b) in enumerate(edges(7)):
                reading = facts.status(K.edge_name(a, b))
                self.assertEqual(reading == "excluded", lab[q] == "E" and reading != "unknown")
                self.assertFalse(reading == "witnessed" and lab[q] == "E")
            if low["context"]:                                               # the enumeration needs its context
                bare = core.make_claim(low["scope"], "lower", value=low["value"])
                self.assert_reason(self.NOT_EXACT, core.FactBase(KIND, inst).add(bare, cert))


class WeakenedCertificates(PinsReasons, unittest.TestCase):
    """Each certificate, changed in one way that makes it prove less, is refused; malformed ones are refused too.
    Card 0024: each refusal is pinned to the guard that must make it; the control is the unchanged certificate,
    which differs from each changed one only in what that guard reads, and is accepted."""
    FAILS = {"JV": "the third-city rule fails for this witness", "MAX3": "the three-star test fails for this witness"}
    NOT_WITHIN = "an improving tour is not within {} removed edges"
    MALFORMED = "malformed certificate"

    def setUp(self):
        self.B = brute(7)
        self.inst = next(i for i in panel(7, 30, 1, 20, "weak") if self.rich(i))
        self.facts = core.FactBase(KIND, self.inst)

    def rich(self, inst):
        cv = self.B.vec(inst.c)
        return (any(any(g > 0 for _, g in self.B.jv(cv, a, b)) for a, b in edges(7))
                and any(not any(m > 0 for _, m in self.B.max3(cv, a, b)) for a, b in edges(7)))

    def first_yes(self, test):
        for a, b in edges(7):
            res, _ = run(self.inst, test, K.edge_name(a, b))
            if res["outcome"] == "yes":
                return (a, b), res["claims"][0]
        raise AssertionError("no edge passes " + test)

    def add(self, claim, cert):
        """What a fresh fact base answers: the claim's id, or a refusal."""
        return core.FactBase(KIND, self.inst).add(claim, cert)

    def accepts(self, claim, cert):
        self.assertIsInstance(self.add(claim, cert), str)

    def test_jv_and_max3_witnesses(self):
        for test, kind in (("JV", "jv"), ("MAX3", "max3")):
            (a, b), (claim, cert) = self.first_yes(test)
            self.accepts(claim, cert)
            cv = self.B.vec(self.inst.c)
            table = self.B.jv(cv, a, b) if test == "JV" else self.B.max3(cv, a, b)
            self.assertTrue(any(val > 0 for _, val in table) and any(not val > 0 for _, val in table))
            for r, val in table:
                if val > 0:
                    self.accepts(claim, {"kind": kind, "r": r})
                else:
                    self.assert_reason(self.FAILS[test], self.add(claim, {"kind": kind, "r": r}))
            for r in (a, b, -1, 7, "2", None):
                self.assert_reason("the witness must be a third city", self.add(claim, {"kind": kind, "r": r}))
            self.assert_reason(self.MALFORMED, self.add(claim, {"kind": kind}))
            self.assert_reason("id does not match content", self.add(dict(claim, atoms=["0-9"]), cert))  # the core's
            two = core.make_claim(claim["scope"], "excluded", claim["atoms"] + ["5-6" if claim["atoms"] != ["5-6"] else "4-6"])
            self.assert_reason("this certificate proves a context-free claim about one edge", self.add(two, cert))

    def test_exchange_certificates(self):
        for test in ("X2", "X3"):
            (a, b), (claim, cert) = self.first_yes(test)
            self.accepts(claim, cert)
            marked = list(K.marked_tours(7, a, b))
            self.assertEqual(len(cert["moves"]), 120)
            every = "the certificate must name one improving tour for each of the (n-2)! marked tours"
            reasons = {"same": self.NOT_WITHIN.format(cert["k"]), "far": self.NOT_WITHIN.format(cert["k"]),
                       "dearer": "an improving tour is not strictly cheaper",
                       "notatour": "an improving tour is not a tour", "short": every, "k": every}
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
                             if K.tour_cost(self.inst.c, s) >= K.tour_cost(self.inst.c, marked[best])]
                    self.assertTrue(worse)
                    bad["moves"][best] = list(worse[0])
                elif change == "short":
                    bad["moves"] = bad["moves"][:-1]
                elif change == "notatour":
                    bad["moves"][7] = [0, 1, 2, 3, 4, 5, 5]
                else:
                    bad["k"] = 4
                if bad != cert:
                    self.assert_reason(reasons[change], self.add(claim, bad))
        # a 3-exchange does not prove X2. On this instance the X3 certificate uses no 3-exchange, so it does prove X2
        # (test_an_exchange_certificate_keeps_to_its_k has the case where it does not); card 0021 asserted only the
        # first branch, so nothing was asserted here
        (a, b), (claim, cert3) = self.first_yes("X3")
        if any(len(K.tour_edges(t) - K.tour_edges(m)) == 3 for t, m in zip(K.marked_tours(7, a, b), cert3["moves"])):
            self.assert_reason(self.NOT_WITHIN.format(2), self.add(claim, dict(cert3, k=2)))
        else:
            self.accepts(claim, dict(cert3, k=2))

    def test_bound_certificates(self):
        e = K.edge_name(0, 1)
        below = {"TREE0": "the 1-tree bound is below the claim", "SEC": "the Lagrangian bound is below the claim",
                 "COMB": "the Lagrangian bound is below the claim"}
        for test in ("TREE0", "SEC", "COMB"):
            res, _ = run(self.inst, test, e)
            claim, cert = res["claims"][0]
            self.accepts(claim, cert)
            more = core.make_claim(claim["scope"], "through", claim["atoms"], value=Fraction(claim["value"]) + 1)
            self.assert_reason(below[test], self.add(more, cert))          # one more than the certificate gives
            less = core.make_claim(claim["scope"], "through", claim["atoms"], value=Fraction(claim["value"]) - 1)
            self.accepts(less, cert)                                       # a weaker claim is still proved
            self.assert_reason(self.MALFORMED, self.add(claim, {"kind": cert["kind"]}))
            key = "p" if test == "TREE0" else "pi"
            for bad in ("one half", "1/0"):                                # card 0026 (SkeinRev card 0037, N5): refused,
                self.assert_reason(self.MALFORMED,                         # not raised on (ValueError, ZeroDivisionError)
                                   self.add(claim, dict(cert, **{key: [bad] + cert[key][1:]})))
        res, _ = run(self.inst, "SEC", e)
        claim, cert = res["claims"][0]
        self.assertTrue(cert["mu"])
        neg = dict(cert, mu=["-1"] + cert["mu"][1:])
        self.assert_reason("a cut multiplier is negative", self.add(claim, neg))                       # skeinlab's
        self.assert_reason("the fixed edges are not exactly the edges the context excludes",
                           self.add(claim, dict(cert, fixed=["2-3"])))                                 # no context
        self.assert_reason("a cut must be a set of distinct cities with 1 <= |S| <= n - 1",
                           self.add(claim, dict(cert, cuts=cert["cuts"] + [[0, 0]], mu=cert["mu"] + ["1"])))
        bad_comb = {"handle": [0, 1, 2], "teeth": [[0, 3], [1, 4], [5, 6]], "nu": "1"}  # a tooth misses the handle
        self.assert_reason("a tooth must meet the handle and its complement",
                           self.add(claim, dict(cert, combs=[bad_comb])))
        overlap = {"handle": [0, 1, 2], "teeth": [[0, 3], [0, 4], [2, 5]], "nu": "1"}
        self.assert_reason("the teeth must be pairwise disjoint", self.add(claim, dict(cert, combs=[overlap])))
        # a valid comb with a large multiplier proves only a weaker bound, so the claim is refused, not accepted wrongly
        good = {"handle": [0, 1, 2], "teeth": [[0, 3], [1, 4], [2, 5]], "nu": "1000"}
        got = K.subtour_bound(self.inst, dict(cert, combs=[good]), forced=(0, 1))
        self.assertLessEqual(got, self.B.through(self.B.costs(self.B.vec(self.inst.c)))[0])

    def test_the_lagrangian_bound_is_the_package_checker_plus_the_forced_term(self):
        for a, b in edges(7)[:6]:
            res, _ = run(self.inst, "SEC", K.edge_name(a, b))
            cert = res["claims"][0][1]
            old = TC.check_subtour_cert(self.inst, {k: cert[k] for k in ("pi", "cuts", "mu")})
            self.assertEqual(K.subtour_bound(self.inst, cert, forced=(a, b)),
                             old["bound"] + max(Fraction(0), old["r"][(a, b)]))
            use = TC.fixings(self.inst, old["bound"], old["r"], 10 ** 9)[(a, b)][0]          # lemma L3c, with its ceiling
            self.assertEqual(int(res["claims"][0][0]["value"]), use)

    def test_tours_and_wrong_forms(self):
        res, facts = run(self.inst, "NN")
        claim, cert = res["claims"][0]
        self.accepts(claim, cert)
        dearer = core.make_claim(claim["scope"], "upper", claim["atoms"], value=Fraction(claim["value"]) - 1)
        self.assert_reason("the tour's cost is not the claimed value", self.add(dearer, cert))
        fewer = core.make_claim(claim["scope"], "upper", claim["atoms"][1:], value=claim["value"])
        self.assert_reason("the claim's atoms are not the tour's edges", self.add(fewer, cert))
        off = next(K.edge_name(a, b) for a, b in edges(7) if K.edge_name(a, b) not in claim["atoms"])
        more = core.make_claim(claim["scope"], "upper", claim["atoms"] + [off], value=claim["value"])
        self.assert_reason("the claim's atoms are not the tour's edges", self.add(more, cert))    # no tour has 8 edges
        self.assert_reason("not a sequence of n cities", self.add(claim, {"kind": "tour", "tour": [0, 1, 2, 3, 4, 5]}))
        self.assert_reason("no checker for a upper claim with a jv certificate",
                           self.add(claim, {"kind": "jv", "r": 2}))
        self.assert_reason(self.MALFORMED, self.add(claim, None))
        req = core.make_claim(claim["scope"], "required", ["0-1"])
        self.assert_reason("no checker for a required claim with a jv certificate",
                           self.add(req, {"kind": "jv", "r": 2}))                  # no certificate proves that form
        other = core.make_claim("tsp:somewhere-else", "upper", claim["atoms"], value=claim["value"])
        self.assert_reason("the claim is about another instance", self.add(other, cert))   # the core's


UNIT4 = [[0 if i == j else 1 for j in range(4)] for i in range(4)]


class TrustedGuards(PinsReasons, unittest.TestCase):
    """Card 0023 (SkeinRev card 0032, N1): each guard of the trusted checker that no other test reached, on the
    reviewer's smallest case. The oracle shows each claim false; the checker must refuse it with that guard's own
    reason, so the test fails if the guard is removed. Each control changes only what the guard reads, and passes.
    Card 0024: then the guards that keep a certificate to its form, which no test reached either. Without one of
    these the claim is still refused (as a malformed certificate, or by a later guard) or is true, so they are not
    what makes the checker sound; each is pinned on a claim that is true, so that only its own guard refuses it.
    Card 0026 (SkeinRev card 0037, N1): a guard may be a disjunction, and a test of the whole guard can miss the loss
    of one half. Five halves whose loss would let in a false claim are pinned on SkeinRev's smallest cases, each shown
    false here by enumeration, four of them in this class (the fifth is an atom too many in test_tours_and_wrong_forms)."""

    def verdict(self, c, form, atoms=(), value=None, cert=None, context=()):
        inst = inst_of(c)
        claim = core.make_claim(KIND.describe(inst)["id"], form, atoms, value=value,
                                context=[x["id"] for x in context])
        return K.check(inst, claim, cert, list(context))

    def assert_refused_by(self, got, reason):
        self.assert_reason(reason, got)

    def excluded(self, c, *names):
        scope = KIND.describe(inst_of(c))["id"]
        return [core.make_claim(scope, "excluded", [e]) for e in names]

    def test_n1a_an_exchange_move_must_be_strictly_cheaper(self):
        # K4 with unit costs: all three tours are optimal and 0-1 lies on two, so excluded(0-1) is false; each marked
        # tour's move is another tour, two edges away, of equal cost
        B = brute(4)
        self.assertEqual(B.labels(B.costs(B.vec(UNIT4)))[1][B.eid(0, 1)], "O")
        cert = {"kind": "xk", "k": 2, "moves": [[0, 2, 1, 3], [0, 2, 1, 3]]}
        self.assertEqual([len(K.tour_edges(t) - K.tour_edges((0, 2, 1, 3))) for t in K.marked_tours(4, 0, 1)], [2, 2])
        self.assert_refused_by(self.verdict(UNIT4, "excluded", ["0-1"], cert=cert),
                               "an improving tour is not strictly cheaper")
        dear = [row[:] for row in UNIT4]
        dear[0][1] = dear[1][0] = 2                                     # control: the same moves are now cheaper
        self.assertEqual(B.labels(B.costs(B.vec(dear)))[1][B.eid(0, 1)], "E")
        self.assertIsNone(self.verdict(dear, "excluded", ["0-1"], cert=cert))

    def test_an_exchange_certificate_keeps_to_its_k(self):
        # (N1, low priority: not a soundness condition, but a policy that credits "X2 succeeded" needs it) every
        # move below is a strictly cheaper tour three edges away: it proves X3, not X2
        n, B = 5, brute(5)
        c = [[0 if i == j else 1 for j in range(n)] for i in range(n)]
        c[0][1] = c[1][0] = 100
        moves = [list(next(s for s in B.tv if (0, 1) not in K.tour_edges(s)
                           and len(K.tour_edges(t) - K.tour_edges(s)) == 3)) for t in K.marked_tours(n, 0, 1)]
        cert = {"kind": "xk", "k": 3, "moves": moves}
        self.assertIsNone(self.verdict(c, "excluded", ["0-1"], cert=cert))
        self.assert_refused_by(self.verdict(c, "excluded", ["0-1"], cert=dict(cert, k=2)),
                               "an improving tour is not within 2 removed edges")

    def test_n1b_the_one_tree_bound_adds_twice_the_sum_of_p(self):
        # K4 with unit costs and p = (-1, -1, -1, -1): the bound is 4 for every edge, and 2 sum p = -8, so with that
        # term's sign flipped (or the term dropped) the bound would be 20 (or 12) and through(e, 5) would pass,
        # although every tour costs 4
        B = brute(4)
        through = B.through(B.costs(B.vec(UNIT4)))
        cert = {"kind": "one-tree", "root": 0, "p": ["-1"] * 4}
        for a, b in edges(4):
            e = K.edge_name(a, b)
            self.assertEqual(through[B.eid(a, b)], 4)
            self.assert_refused_by(self.verdict(UNIT4, "through", [e], value=5, cert=cert),
                                   "the 1-tree bound is below the claim")
            self.assertIsNone(self.verdict(UNIT4, "through", [e], value=4, cert=cert))          # control

    def test_n1c_a_bound_under_fixings_takes_excluded_claims_as_context(self):
        # n = 5 with one optimal tour, 0-1-2-4-3 of cost 33, so 0-1 and 0-3 are required. With 0-3 left out the least
        # tour through 0-1 costs 37, which the LP certificate below proves. Under the context witnessed(0-3) the
        # claim through(0-1, 37) would let close() exclude 0-1, a required edge
        c = [[0, 7, 7, 2, 7], [7, 0, 15, 16, 11], [7, 15, 0, 9, 6], [2, 16, 9, 0, 3], [7, 11, 6, 3, 0]]
        B = brute(5)
        cost = B.costs(B.vec(c))
        opt, lab, count = B.labels(cost)
        self.assertEqual((opt, count, lab[B.eid(0, 1)], lab[B.eid(0, 3)]), (33, 1, "R", "R"))
        self.assertEqual(min(w for w, mk in zip(cost, B.tm) if mk >> B.eid(0, 1) & 1 and not mk >> B.eid(0, 3) & 1), 37)
        cert = {"kind": "subtour", "pi": ["2", "10", "5", "3", "0"], "cuts": [[3, 4]], "mu": ["1"], "combs": [],
                "fixed": ["0-3"]}
        scope = KIND.describe(inst_of(c))["id"]
        witnessed = core.make_claim(scope, "witnessed", ["0-3"])
        self.assert_refused_by(self.verdict(c, "through", ["0-1"], value=37, cert=cert, context=[witnessed]),
                               "the context of a bound must consist of excluded claims about one edge each")
        excluded = core.make_claim(scope, "excluded", ["0-3"])                  # control: the form the guard wants
        self.assertIsNone(self.verdict(c, "through", ["0-1"], value=37, cert=cert, context=[excluded]))
        # card 0026: and about one edge. The tours of this K4 cost 6 (0-1-3-2), 8 and 10; no optimal tour has both 0-1
        # and 0-3, so excluded({0-1, 0-3}) is true. Read as excluded(0-1) it would leave the tour of cost 10 alone,
        # and lower(10) would pass, although the optimum is 6
        c = [[0, 1, 2, 3], [1, 0, 3, 2], [2, 3, 0, 1], [3, 2, 1, 0]]
        B = brute(4)
        cost = B.costs(B.vec(c))
        self.assertEqual(sorted(cost), [6, 8, 10])
        both = (1 << B.eid(0, 1)) | (1 << B.eid(0, 3))
        self.assertEqual([w for w, mk in zip(cost, B.tm) if mk & both == both], [8])
        pair = core.make_claim(KIND.describe(inst_of(c))["id"], "excluded", ["0-1", "0-3"])
        cert = {"kind": "restricted", "fixed": ["0-1"]}
        self.assert_refused_by(self.verdict(c, "lower", value=10, cert=cert, context=[pair]),
                               "the context of a bound must consist of excluded claims about one edge each")
        self.assertIsNone(self.verdict(c, "lower", value=6, cert=dict(cert, fixed=["0-3"]),
                                       context=self.excluded(c, "0-3")))                      # control: a true context

    def test_n1d_comb_teeth_are_disjoint_and_cross_the_handle(self):
        # pi = 0 and nu = 1, with costs equal to the comb's coefficients, so the certificate's bound is exactly 10;
        # a tour through the edge costs 8. The last row is the control: a valid comb, where every tour costs >= 10
        for n, handle, teeth, e, least, reason in (
                (4, [0, 1], [[0, 2], [1, 3], [0, 2]], (0, 1), 8, "the teeth must be pairwise disjoint"),
                (4, [0, 1], [[0, 2], [1, 3], [1, 3]], (0, 1), 8, "the teeth must be pairwise disjoint"),    # card 0026:
                (4, [0, 1], [[0, 2], [0, 2], [1, 3]], (0, 1), 8, "the teeth must be pairwise disjoint"),    # every pair
                (5, [0, 1, 2], [[0, 3], [1, 4], [2]], (0, 2), 8, "a tooth must meet the handle and its complement"),
                (6, [0, 1, 2], [[0, 3], [1, 4], [2, 5]], (0, 1), 10, None)):
            sets = [handle] + teeth
            c = [[sum(1 for s in sets if (u in s) != (v in s)) for v in range(n)] for u in range(n)]
            B = brute(n)
            self.assertEqual(B.through(B.costs(B.vec(c)))[B.eid(*e)], least)
            cert = {"kind": "subtour", "pi": ["0"] * n, "cuts": [], "mu": [], "fixed": [],
                    "combs": [{"handle": handle, "teeth": teeth, "nu": "1"}]}
            got = self.verdict(c, "through", [K.edge_name(*e)], value=10, cert=cert)
            if reason is None:
                self.assertIsNone(got)
            else:
                self.assert_refused_by(got, reason)

    def test_n1e_the_restricted_enumeration_bounds_by_its_least_tour(self):
        # n = 4, OPT 47: lower(48) with no fixed edge is false
        c = [[0, 17, 9, 16], [17, 0, 16, 11], [9, 16, 0, 10], [16, 11, 10, 0]]
        self.assertEqual(min(brute(4).costs(brute(4).vec(c))), 47)
        cert = {"kind": "restricted", "fixed": []}
        self.assert_refused_by(self.verdict(c, "lower", value=48, cert=cert),
                               "a tour avoiding the fixed edges is cheaper")
        self.assertIsNone(self.verdict(c, "lower", value=47, cert=cert))                     # control

    # card 0024: the form guards. K4 with unit costs: every tour costs 4

    def test_a_one_tree_certificate_is_about_one_edge_and_well_formed(self):
        cert = {"kind": "one-tree", "root": 0, "p": ["0"] * 4}                  # the forced 1-tree weighs 4
        self.assertIsNone(self.verdict(UNIT4, "through", ["0-1"], value=4, cert=cert))           # control
        self.assert_refused_by(self.verdict(UNIT4, "through", ["0-1", "2-3"], value=4, cert=cert),
                               "this certificate proves a context-free claim about one edge")
        for bad in (dict(cert, root=4), dict(cert, p=["0"] * 3)):
            self.assert_refused_by(self.verdict(UNIT4, "through", ["0-1"], value=4, cert=bad),
                                   "malformed 1-tree certificate")
        # card 0026: no potential too many either. A fifth one enters the bound's 2 sum p and no edge's weight, so it
        # would prove through(0-1, 6)
        self.assert_refused_by(self.verdict(UNIT4, "through", ["0-1"], value=6, cert=dict(cert, p=["0"] * 4 + ["1"])),
                               "malformed 1-tree certificate")

    def test_a_context_free_certificate_takes_no_context(self):
        # card 0026 (SkeinRev card 0037, N4): form rules, not soundness (a claim proved without its context is true under
        # it). Each certificate is accepted without the context, which is all the guard reads
        dear = [row[:] for row in UNIT4]
        dear[0][1] = dear[1][0] = 9                                     # 0-1 lies on no optimal tour
        free, xk = "this certificate proves a context-free claim about one edge", [[0, 2, 1, 3], [0, 2, 1, 3]]
        tour = {"kind": "tour", "tour": [0, 1, 2, 3]}
        for c, form, atoms, value, cert, reason in (
                (UNIT4, "upper", ["0-1", "0-3", "1-2", "2-3"], 4, tour, "the tour's cost is not the claimed value"),
                (dear, "excluded", ["0-1"], None, {"kind": "jv", "r": 2}, free),
                (dear, "excluded", ["0-1"], None, {"kind": "max3", "r": 2}, free),
                (dear, "excluded", ["0-1"], None, {"kind": "xk", "k": 2, "moves": xk}, free),
                (UNIT4, "through", ["0-1"], 4, {"kind": "one-tree", "root": 0, "p": ["0"] * 4}, free),
                (UNIT4, "through", ["0-1"], 4, {"kind": "enumeration"}, free)):
            self.assertIsNone(self.verdict(c, form, atoms, value=value, cert=cert), cert["kind"])
            self.assert_refused_by(self.verdict(c, form, atoms, value=value, cert=cert,
                                                context=self.excluded(c, "0-2")), reason)

    def test_fixed_edges_are_distinct_edge_names(self):
        cert = {"kind": "subtour", "pi": ["0"] * 4, "cuts": [], "mu": [], "combs": [], "fixed": []}   # bound 1
        self.assertIsNone(self.verdict(UNIT4, "through", ["0-1"], value=1, cert=cert))           # control
        for fixed in (["0-2", "0-2"], "0-2"):
            self.assert_refused_by(self.verdict(UNIT4, "through", ["0-1"], value=1, cert=dict(cert, fixed=fixed)),
                                   "fixed must be a list of distinct edge names")
        self.assert_refused_by(self.verdict(UNIT4, "through", ["0-1"], value=1, cert=dict(cert, fixed=["0-9"])),
                               "a fixed edge is not an edge")

    def test_a_subtour_bound_is_about_one_edge_or_about_every_tour(self):
        cert = {"kind": "subtour", "pi": ["0"] * 4, "cuts": [], "mu": [], "combs": [], "fixed": []}
        self.assertIsNone(self.verdict(UNIT4, "through", ["0-1"], value=1, cert=cert))           # controls
        self.assertIsNone(self.verdict(UNIT4, "lower", value=0, cert=cert))
        self.assert_refused_by(self.verdict(UNIT4, "through", ["0-1", "2-3"], value=1, cert=cert),
                               "a through claim checked here is about one edge")
        self.assert_refused_by(self.verdict(UNIT4, "lower", ["0-1"], value=0, cert=cert),
                               "a lower claim checked here has no atoms and no fixed edge")
        self.assert_refused_by(self.verdict(UNIT4, "lower", value=0, cert=dict(cert, fixed=["0-2"]),
                                            context=self.excluded(UNIT4, "0-2")),
                               "a lower claim checked here has no atoms and no fixed edge")

    def test_the_forced_edge_is_not_fixed(self):
        cert = {"kind": "subtour", "pi": ["0"] * 4, "cuts": [], "mu": [], "combs": []}
        self.assertIsNone(self.verdict(UNIT4, "through", ["0-1"], value=1, cert=dict(cert, fixed=["0-2"]),
                                       context=self.excluded(UNIT4, "0-2")))                    # control
        self.assert_refused_by(self.verdict(UNIT4, "through", ["0-1"], value=1, cert=dict(cert, fixed=["0-1"]),
                                            context=self.excluded(UNIT4, "0-1")),
                               "the fixed edges must be distinct edges other than the forced one")

    def test_the_forced_edge_is_an_edge(self):
        # card 0026 (SkeinRev card 0037, N2): check cannot reach this guard, since parse_edge gives u < v < n. It is
        # what stops a direct caller that names an edge the other way round
        cert = {"pi": ["0"] * 4, "cuts": [], "mu": []}
        self.assertEqual(K.subtour_bound(inst_of(UNIT4), cert, forced=(0, 1)), 1)                # control
        self.assert_refused_by(K.subtour_bound(inst_of(UNIT4), cert, forced=(1, 0)), "the forced edge is not an edge")

    def test_the_restricted_enumeration_proves_a_lower_claim_over_some_tour(self):
        cert = {"kind": "restricted", "fixed": []}
        self.assertIsNone(self.verdict(UNIT4, "lower", value=4, cert=cert))                     # control
        for form, atoms in (("through", ["0-1"]), ("lower", ["0-1"])):
            self.assert_refused_by(self.verdict(UNIT4, form, atoms, value=4, cert=cert),
                                   "the restricted enumeration proves a lower claim")
        self.assertIsNone(self.verdict(UNIT4, "lower", value=4, cert=dict(cert, fixed=["0-1"]),
                                       context=self.excluded(UNIT4, "0-1")))                    # control: 0-2-1-3
        self.assert_refused_by(self.verdict(UNIT4, "lower", value=4, cert=dict(cert, fixed=["0-1", "0-2"]),
                                            context=self.excluded(UNIT4, "0-1", "0-2")),      # city 0 keeps one edge
                               "no tour avoids the fixed edges")

    def test_a_comb_has_three_teeth_of_distinct_cities(self):
        # n = 6 with costs equal to the comb's coefficients (test_n1d's control): the valid comb proves 10
        handle, teeth = [0, 1, 2], [[0, 3], [1, 4], [2, 5]]
        c = [[sum(1 for s in [handle] + teeth if (u in s) != (v in s)) for v in range(6)] for u in range(6)]
        cert = {"kind": "subtour", "pi": ["0"] * 6, "cuts": [], "mu": [], "fixed": []}

        def comb(t):
            return dict(cert, combs=[{"handle": handle, "teeth": t, "nu": "1"}])
        self.assertIsNone(self.verdict(c, "through", ["0-1"], value=10, cert=comb(teeth)))      # control
        self.assert_refused_by(self.verdict(c, "through", ["0-1"], value=10, cert=comb(teeth[:2])),
                               "a comb has three teeth")
        # card 0026: and not four. n = 8, each cost the number of the four teeth an edge crosses: the least tour costs 8,
        # but with one multiplier more, for the fifth cut, the comb's constant 10 - 4 * 2 would prove lower(10)
        four = [[0, 4], [1, 5], [2, 6], [3, 7]]
        c8 = [[sum(1 for s in four if (u in s) != (v in s)) for v in range(8)] for u in range(8)]
        self.assertEqual(min(brute(8).costs(brute(8).vec(c8))), 8)
        self.assert_refused_by(self.verdict(c8, "lower", value=10, cert=dict(cert, pi=["0"] * 8, mu=["0"], combs=[
            {"handle": [0, 1, 2, 3], "teeth": four, "nu": "1"}])), "a comb has three teeth")
        for t in ([[0, 3], [1, 4], [2, 6]], [[0, 3], [1, 4], [2, 5, 5]]):
            self.assert_refused_by(self.verdict(c, "through", ["0-1"], value=10, cert=comb(t)),
                                   "a comb's sets are lists of distinct cities")


class PreconditionsAndBudgets(PinsReasons, unittest.TestCase):
    def test_outside_a_precondition_reads_unknown(self):
        asym = TI.make_instance([[0, 1, 2, 3], [4, 0, 5, 6], [7, 8, 0, 9], [1, 2, 3, 0]], False)
        three = TI.make_instance([[0, 1, 2], [1, 0, 3], [2, 3, 0]], True)
        for inst in (asym, three):
            for test, target in (("JV", "0-1"), ("NN", None), ("ROOT", None)):
                res, _ = run(inst, test, target)
                self.assertEqual((res["outcome"], res["claims"]), ("unknown", []))
                self.assertTrue(res["stop"].startswith("precondition"))
        claim = core.make_claim(KIND.describe(asym)["id"], "excluded", ["0-1"])
        self.assert_reason("the TSP checker takes a symmetric integer instance on at least 4 cities",
                           K.check(asym, claim, {"kind": "jv", "r": 2}, []))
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
            self.assertEqual((res["outcome"], res["stop"], res["claims"]), ("unknown", "budget: " + unit, []))
            res, _ = run(inst, test, "0-1")
            self.assertIn(res["outcome"], ("yes", "no"))
        for unit, caps in (("pivot", dict(BIG, pivot=1)), ("pivot", dict(BIG, pivot=12)), ("round", dict(BIG, round=1))):
            res, _ = run(panel(8, 1, 1, 20, "root-budget")[0], "ROOT", caps=caps)
            self.assertEqual((res["outcome"], res["stop"], res["claims"]), ("unknown", "budget: " + unit, []), caps[unit])
        missing = {u: 10 for u in TK.UNITS if u != "tour"}
        with self.assertRaises(ValueError):                             # a search with no stated bound is refused
            run(inst, "X3", "0-1", caps=missing)

    def test_charges_are_functions_of_the_instance_and_action(self):
        inst = panel(7, 1, 1, 20, "charge")[0]
        for test in ("JV", "MAX3", "X2", "X3", "TREE0", "SEC", "COMB"):
            spent = []
            for _ in range(2):
                meter = core.Meter(BIG)
                KIND.run(inst, test, "2-5", core.FactBase(KIND, inst), meter)
                spent.append(dict(meter.spent))
            self.assertEqual(spent[0], spent[1])
            self.assertTrue(spent[0] and all(type(v) is int and v > 0 for v in spent[0].values()))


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
        for name in ("core", "tsp_check", "tsp_tests", "tsp_kind", "controllers", "harness", "__init__"):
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
        self.assertEqual(names, {"fractions:Fraction", "itertools:combinations", "itertools:permutations",
                                 "skeinlab:tspcheck", ".core:Refused", ".core:qval", ".core:refused"})


if __name__ == "__main__":
    unittest.main()
