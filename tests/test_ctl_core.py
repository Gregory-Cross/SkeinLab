"""The problem-independent core (card 0021): claims, the meter, rule T and the five combination rules against
truth by enumeration on a second problem kind (solutions listed outright), the triage's counterexamples to the
literal rules C7, C2 and C6 (REVIEW.md section 1.2), the fact base, read-only records (card 0024), and where the
package lives.

Truth of a claim with a level (what rule T asserts): a numeric claim of level numeric holds on every solution;
one of level label holds on every optimal solution; a label claim is a statement about the optimal solutions."""
import copy
import importlib
import itertools
import json
import os
import pickle
import sys
import unittest
from fractions import Fraction

from skeinlab import stagekit
from skeinlab.tspinst import hv
from skeinlab.util import canonical_json
from tests import ctl_support as S

core = S.core
KIND = S.ExplicitKind()
ENUM = {"kind": "enum"}


def holds(inst, claim, level):
    sols = inst["solutions"]
    opt = min(v for v, _ in sols)
    if claim["form"] in ("lower", "through") and level == "label":
        atoms, val = set(claim["atoms"]), Fraction(claim["value"])
        return all(v >= val for v, a in sols if v == opt and atoms <= set(a))
    return KIND.true(inst, claim)


def hash_instance(i, prefix=""):
    """3 to 6 solutions over at most 5 atoms, values 0..4, by the hash rule."""
    sols = []
    for j in range(3 + hv(4, "ctl-core", i, "count")):
        atoms = [prefix + "abcde"[k] for k in range(5) if hv(5, "ctl-core", i, j, k) < 2]
        sols.append((hv(5, "ctl-core", i, j, "value"), atoms))
    return S.explicit(prefix + "h" + str(i), sols)


def stock(inst):
    """A fact base holding every true claim of a fixed finite pool: the claims of `sure` are true by construction,
    those of `maybe` enter iff true. Returns (facts, how many claims that are true by construction were refused)."""
    facts = core.FactBase(KIND, inst)
    scope, sols, atoms = facts.scope, inst["solutions"], inst["atoms"]
    opt = min(v for v, _ in sols)
    sure = [core.make_claim(scope, "upper", a, value=v) for v, a in sols]
    sure += [core.make_claim(scope, "lower", value=opt - d) for d in (0, 1)]
    maybe = [core.make_claim(scope, "excluded", [a]) for a in atoms]
    maybe += [core.make_claim(scope, "excluded", list(p)) for p in itertools.combinations(atoms, 2)]
    for a in atoms:
        vals = [v for v, s in sols if a in s]
        sure += [core.make_claim(scope, "through", [a], value=min(vals) - d) for d in (0, 1)]
    for b, x in itertools.permutations(atoms, 2):
        maybe.append(core.make_claim(scope, "cover", [b], parts=[[b, x]]))
        for y in atoms:
            if y not in (b, x) and x < y:
                maybe.append(core.make_claim(scope, "cover", [b], parts=[[b, x], [b, y]]))
    bad = 0
    for claim in sure:
        bad += 1 if core.refused(facts.add(claim, ENUM)) else 0
    for claim in maybe:
        facts.add(claim, ENUM)
    for x in list(facts.of_form("excluded")):                # bounds under a fixing: true only given the label
        if len(x["atoms"]) != 1:
            continue
        for a in atoms:
            vals = [v for v, s in sols if a in s and x["atoms"][0] not in s]
            claim = core.make_claim(scope, "through", [a], value=min(vals) if vals else 99, context=[x["id"]])
            bad += 1 if core.refused(facts.add(claim, ENUM)) else 0
        vals = [v for v, s in sols if x["atoms"][0] not in s]
        claim = core.make_claim(scope, "lower", value=min(vals), context=[x["id"]])
        bad += 1 if core.refused(facts.add(claim, ENUM)) else 0
    return facts, bad


class Claims(unittest.TestCase):
    def test_a_claim_is_its_content(self):
        c = core.make_claim("s", "through", ["b", "a", "a"], value=Fraction(6, 4), context=["z", "y"])
        self.assertEqual((c["atoms"], c["value"], c["context"]), (["a", "b"], "3/2", ["y", "z"]))
        self.assertIsNone(core.well_formed(c))
        self.assertEqual(c["id"], core.make_claim("s", "through", ["a", "b"], value="3/2", context=["y", "z"])["id"])
        for key, value in (("value", "6/4"), ("value", None), ("atoms", ["b", "a"]), ("form", "maybe"),
                           ("context", ["z", "y"]), ("parts", [["a"]]), ("id", "claim:0"), ("value", "x")):
            self.assertIsNotNone(core.well_formed(dict(c, **{key: value})), (key, value))
        self.assertIsNotNone(core.well_formed(dict(c, extra=1)))
        self.assertIsNotNone(core.well_formed({k: v for k, v in c.items() if k != "context"}))
        self.assertIsNotNone(core.well_formed(core.make_claim("s", "excluded", ["a"], value=1)))
        self.assertIsNotNone(core.well_formed(core.make_claim("s", "upper", ["a"])))
        self.assertIsNotNone(core.well_formed(core.make_claim("s", "cover", ["a"])))
        with self.assertRaises(ValueError):
            core.make_claim("s", "maybe")
        self.assertNotEqual(c["id"], core.make_claim("t", "through", ["a", "b"], value="3/2", context=["y", "z"])["id"])

    def test_values_are_rationals_written_as_strings(self):
        self.assertEqual(core.qstr(Fraction(-4, 6)), "-2/3")
        self.assertEqual(core.qval("7/2"), Fraction(7, 2))
        with self.assertRaises(ValueError):
            core.qval(Fraction(1, 2))
        with self.assertRaises(ValueError):
            core.qval("0.5x")

    def test_the_meter(self):
        m = core.Meter({"a": 3})
        m.add("a", 2)
        self.assertEqual(m.left("a"), 1)
        m.add("a")
        with self.assertRaises(core.BudgetHit) as hit:
            m.add("a")
        self.assertEqual(hit.exception.unit, "a")
        for call in (lambda: m.add("b"), lambda: m.left("b")):
            with self.assertRaises(ValueError):                      # no search without a stated bound
                call()


class LiteralRulesAreFalse(unittest.TestCase):
    """The triage's smallest counterexamples, and what the repaired rules conclude on them."""

    def test_c7_and_c2_a_bound_under_a_fixing_is_no_threshold(self):
        # s1 (5, {a, f}), s2 (3, {g}), s3 (10, {k}) as in REVIEW.md 1.2, and s4 (20, {a, h}) to make the bound finite
        inst = S.explicit("c7", [(5, "af"), (3, "g"), (10, "k"), (20, "ah")])
        facts = core.FactBase(KIND, inst)
        scope = facts.scope
        f_out = facts.add(core.make_claim(scope, "excluded", ["f"]), ENUM)             # the JV-like label: true
        up = facts.add(core.make_claim(scope, "upper", ["k"], value=10), ENUM)         # the incumbent s3
        literal = core.make_claim(scope, "through", ["a"], value=20)                   # "Excl(a, t) for t < 20"
        self.assertTrue(core.refused(facts.add(literal, ENUM)))                        # false: s1 has a, value 5
        given = core.make_claim(scope, "through", ["a"], value=20, context=[f_out])
        got = facts.add(given, ENUM)
        self.assertIsInstance(got, str)                                                # true given the label
        self.assertEqual(facts.levels[got], "label")
        self.assertIsNone(facts.numeric_bound(["a"]))                                  # and not a number
        lab = facts.derive("label_from_bound", [got, up])
        self.assertEqual((facts.claims[lab]["form"], facts.claims[lab]["atoms"]), ("excluded", ["a"]))
        self.assertTrue(KIND.true(inst, facts.claims[lab]))                            # the label is true
        # C2 read literally with sigma = "f forbidden": a cover whose claims are labels gives a label only
        cover = facts.add(core.make_claim(scope, "cover", ["a"], parts=[["a", "f"], ["a", "h"]]), ENUM)
        h_low = facts.add(core.make_claim(scope, "through", ["h"], value=20), ENUM)
        mixed = facts.derive("partition", [cover, f_out, h_low])
        self.assertTrue(core.refused(mixed))                                           # a label and a bound do not mix
        af = facts.add(core.make_claim(scope, "through", ["a", "f"], value=5), ENUM)
        num = facts.derive("partition", [cover, af, h_low])
        self.assertEqual((facts.claims[num]["value"], facts.levels[num]), ("5", "numeric"))   # the least threshold

    def test_c6_a_parts_exclusion_does_not_carry_at_the_global_incumbent(self):
        p1 = S.explicit("p1", [(1, ["a"]), (0, ["z"])])
        p2 = S.explicit("p2", [(0, ["p"]), (5, ["q"])])
        whole = S.product("whole", [p1, p2])
        f1, f2, fw = (core.FactBase(KIND, x) for x in (p1, p2, whole))
        prod = fw.add(core.make_claim(fw.scope, "product", parts=[f1.scope, f2.scope]), {"kind": "enum", "parts": [p1, p2]})
        self.assertIsInstance(prod, str)
        ex1 = f1.add(core.make_claim(f1.scope, "excluded", ["a"]), ENUM)               # Excl_1(a) at the part's optimum
        literal = core.make_claim(fw.scope, "through", ["a"], value=6)                 # "no solution with a below 6"
        self.assertFalse(KIND.true(whole, literal))                                    # (s, p) has a and value 1
        carried = fw.derive("decomposition", [prod, ex1], sources=[f1, f2])
        self.assertEqual(fw.claims[carried]["form"], "excluded")                       # the label, nothing more
        self.assertTrue(KIND.true(whole, fw.claims[carried]))
        th1 = f1.add(core.make_claim(f1.scope, "through", ["a"], value=1), ENUM)
        lo2 = f2.add(core.make_claim(f2.scope, "lower", value=0), ENUM)
        self.assertTrue(core.refused(fw.derive("decomposition", [prod, th1], sources=[f1, f2])))   # needs the bounds
        num = fw.derive("decomposition", [prod, th1, lo2], sources=[f1, f2])
        self.assertEqual((fw.claims[num]["value"], fw.levels[num]), ("1", "numeric"))  # Excl(a, t) for t < 1 + 0
        self.assertTrue(KIND.true(whole, fw.claims[num]))
        self.assertTrue(core.refused(fw.derive("decomposition", [prod, th1, lo2])))    # premises of no fact base given
        wrong = fw.add(core.make_claim(fw.scope, "product", parts=[f2.scope, f1.scope]), {"kind": "enum", "parts": [p1, p2]})
        self.assertTrue(core.refused(wrong))


class RuleT(unittest.TestCase):
    """Every conclusion the rules draw from true premises is true at its level, by enumeration."""
    PANEL = 60

    def test_the_three_closure_rules_and_partition(self):
        seen = {"label_from_bound": 0, "optimal": 0, "witnessed": 0, "partition": 0}
        label_numbers = false_as_numbers = 0
        for i in range(self.PANEL):
            inst = hash_instance(i)
            facts, bad = stock(inst)
            self.assertEqual(bad, 0)
            for cid in facts.order:
                self.assertTrue(holds(inst, facts.claims[cid], facts.levels[cid]))
            for _ in range(2):                                        # conclusions feed the rules once more
                claims = [facts.claims[c] for c in facts.order]
                by = {f: [c for c in claims if c["form"] == f] for f in core.FORMS}
                tries = [("label_from_bound", [t["id"], u["id"]], None) for t in by["through"] for u in by["upper"]]
                tries += [("optimal", [lo["id"], u["id"]], None) for lo in by["lower"] for u in by["upper"]]
                tries += [("witnessed", [o["id"], u["id"]], {"atom": a}) for o in by["opt"] for u in by["upper"]
                          for a in inst["atoms"]]
                for cover in by["cover"]:
                    choices = [sorted((c for c in by["through"] + by["excluded"] if c["atoms"]
                                       and set(c["atoms"]) <= set(part)),
                                      key=lambda c: (not c["context"], c["id"]))[:5] for part in cover["parts"]]
                    tries += [("partition", [cover["id"]] + [c["id"] for c in pick], None)
                              for pick in itertools.product(*choices)]
                self.assertLess(len(tries), 20000)                    # the enumeration's bound: never reached
                for rule, premises, params in tries:
                    got = facts.derive(rule, premises, params)
                    if core.refused(got):
                        continue
                    seen[rule] += 1
                    claim, level = facts.claims[got], facts.levels[got]
                    self.assertTrue(holds(inst, claim, level), (i, rule, claim))
                    self.assertEqual(claim["context"], sorted(set(premises)))
                    want = "label" if (claim["form"] in core.LABEL_FORMS
                                       or any(facts.levels[p] == "label" for p in premises)) else "numeric"
                    self.assertEqual(level, want)
                    if claim["form"] == "through" and level == "label":
                        label_numbers += 1
                        false_as_numbers += 0 if KIND.true(inst, dict(claim, context=[])) else 1
        self.assertTrue(all(v > 50 for v in seen.values()), seen)
        self.assertGreater(label_numbers, 0)
        self.assertGreater(false_as_numbers, 0)                       # the level is not a formality

    def test_decomposition(self):
        carried = {"excluded": 0, "through": 0}
        false_as_numbers = 0
        for i in range(self.PANEL):
            p1, p2 = hash_instance(2 * i, "x"), hash_instance(2 * i + 1, "y")
            whole = S.product("w" + str(i), [p1, p2])
            (f1, bad1), (f2, bad2) = stock(p1), stock(p2)
            self.assertEqual(bad1 + bad2, 0)
            fw = core.FactBase(KIND, whole)
            prod = fw.add(core.make_claim(fw.scope, "product", parts=[f1.scope, f2.scope]),
                          {"kind": "enum", "parts": [p1, p2]})
            self.assertIsInstance(prod, str)
            for mine, other in ((f1, f2), (f2, f1)):
                for c in mine.of_form("excluded") + mine.of_form("through"):
                    lows = [None] if c["form"] == "excluded" else other.of_form("lower")
                    for lo in lows:
                        got = fw.derive("decomposition", [prod, c["id"]] + ([] if lo is None else [lo["id"]]),
                                        sources=[f1, f2])
                        self.assertIsInstance(got, str)
                        claim, level = fw.claims[got], fw.levels[got]
                        self.assertTrue(holds(whole, claim, level), (i, claim))
                        carried[claim["form"]] += 1
                        if claim["form"] == "through" and level == "label":
                            false_as_numbers += 0 if KIND.true(whole, dict(claim, context=[])) else 1
                        else:
                            self.assertEqual(level, "label" if claim["form"] == "excluded" else "numeric")
        self.assertTrue(all(v > 100 for v in carried.values()), carried)
        self.assertGreater(false_as_numbers, 0)

    def test_rules_refuse_what_they_do_not_prove(self):
        inst = S.explicit("r", [(2, "ab"), (2, "c"), (4, "ad"), (7, "e")])
        facts = core.FactBase(KIND, inst)
        s = facts.scope
        add = lambda *a, **k: facts.add(core.make_claim(s, *a, **k), ENUM)
        up2, up4 = add("upper", ["c"], value=2), add("upper", ["a", "d"], value=4)
        th_d, th_e, lo = add("through", ["d"], value=4), add("through", ["e"], value=7), add("lower", value=2)
        lo1 = add("lower", value=1)
        self.assertTrue(core.refused(facts.derive("label_from_bound", [th_d, up4])))      # 4 is not above 4
        self.assertIsInstance(facts.derive("label_from_bound", [th_d, up2]), str)
        self.assertTrue(core.refused(facts.derive("label_from_bound", [up2, th_d])))
        self.assertTrue(core.refused(facts.derive("label_from_bound", [th_d])))
        self.assertTrue(core.refused(facts.derive("optimal", [lo1, up2])))                # a gap is not a proof
        self.assertTrue(core.refused(facts.derive("optimal", [lo, up4])))
        o = facts.derive("optimal", [lo, up2])
        self.assertEqual(facts.claims[o]["value"], "2")
        self.assertTrue(core.refused(facts.derive("witnessed", [o, up4], {"atom": "a"})))  # not an optimal solution
        self.assertTrue(core.refused(facts.derive("witnessed", [o, up2], {"atom": "a"})))  # the atom is not in it
        self.assertTrue(core.refused(facts.derive("witnessed", [o, up2])))
        self.assertIsInstance(facts.derive("witnessed", [o, up2], {"atom": "c"}), str)
        self.assertTrue(core.refused(facts.derive("no-such-rule", [o])))
        self.assertTrue(core.refused(facts.derive("optimal", ["claim:missing", up2])))
        cover = add("cover", ["a"], parts=[["a", "b"], ["a", "d"]])
        self.assertTrue(core.refused(facts.derive("partition", [cover, th_d])))            # one claim per part
        self.assertTrue(core.refused(facts.derive("partition", [cover, th_e, th_d])))      # not about its part
        self.assertTrue(core.refused(facts.derive("partition", [th_d, th_d])))
        self.assertTrue(core.refused(add("cover", ["a"], parts=[["a", "b"]])))             # not a cover: s3 has a, d
        other = core.FactBase(KIND, S.explicit("elsewhere", [(1, "a")]))
        far = other.add(core.make_claim(other.scope, "upper", ["a"], value=1), ENUM)
        self.assertTrue(core.refused(facts.derive("optimal", [lo1, far], sources=[other])))   # another instance


class AcceptsAnything(core.ProblemKind):
    """A faulty kind, to show the fact base stops on a contradiction rather than read through it."""
    name = "faulty"

    def describe(self, inst):
        return {"kind": self.name, "id": "faulty:x", "atoms": ["a", "b"], "tests": [], "data": None}

    def check(self, inst, claim, certificate, context, meter):
        return None


class Facts(unittest.TestCase):
    def test_what_enters_and_what_does_not(self):
        inst = S.explicit("f", [(2, "ab"), (3, "c"), (9, "ad")])
        facts = core.FactBase(KIND, inst)
        s = facts.scope
        up = core.make_claim(s, "upper", ["c"], value=3)
        self.assertEqual(facts.add(up, ENUM), up["id"])
        self.assertEqual(facts.add(up, None), up["id"])                                  # already checked: no recheck
        self.assertEqual(facts.how[up["id"]], {"by": "check", "certificate": ENUM})
        self.assertTrue(core.refused(facts.add(dict(up, value="4"), ENUM)))              # id does not match content
        self.assertTrue(core.refused(facts.add(core.make_claim("explicit:g", "upper", ["c"], value=3), ENUM)))
        self.assertTrue(core.refused(facts.add(core.make_claim(s, "upper", ["c"], value=2), ENUM)))   # false
        ctx_missing = core.make_claim(s, "through", ["a"], value=9, context=["claim:nowhere"])
        self.assertTrue(core.refused(facts.add(ctx_missing, ENUM)))
        ctx_numeric = core.make_claim(s, "through", ["a"], value=9, context=[up["id"]])
        self.assertTrue(core.refused(facts.add(ctx_numeric, ENUM)))                      # a context names labels

        class Sloppy(S.ExplicitKind):
            def check(self, inst, claim, certificate, context, meter):
                return True
        self.assertTrue(core.refused(core.FactBase(Sloppy(), inst).add(up, ENUM)))       # neither None nor a refusal

    def test_a_claim_is_copied_before_it_is_checked(self):
        # card 0026 (SkeinRev card 0037, N6): a claim object whose items() is not what its keys give. The true
        # through(b, 5) is what [] reads; the false through(a, 5) is what a copy gets. Tested by [] and then copied to
        # be stored, it put the false claim into the fact base
        inst = S.explicit("n6", [(0, "a"), (5, "b")])
        facts = core.FactBase(KIND, inst)
        true, false = (core.make_claim(facts.scope, "through", [a], value=5) for a in "ba")

        class TwoFaced(dict):
            def items(self):
                return false.items()
        got = facts.add(TwoFaced(true), ENUM)
        self.assertTrue(core.refused(got), got)
        self.assertEqual((got.reason, facts.claims), ("false by enumeration", {}))       # one object: the false one

        class Doubled(dict):                             # SkeinRev card 0039, N4: true by [], malformed as copied
            def items(self):
                return dict(true, atoms=["b", "b"]).items()
        got = facts.add(Doubled(true), ENUM)
        self.assertTrue(core.refused(got), got)
        self.assertEqual((got.reason, facts.claims), ("atoms must be a sorted list of distinct names", {}))
        self.assertEqual(facts.add(dict(true), ENUM), true["id"])                        # control

        # SkeinRev card 0037 P15: a form that equals two strings. Its text is "through", and through(b, 5) is false, for
        # ({b}, 0) is a solution; but it also equals "upper", which ({b}, 5) proves
        class TwoForms(str):
            __hash__ = str.__hash__

            def __eq__(self, other):
                return str.__eq__(self, other) or other == "upper"
        twice = core.FactBase(KIND, S.explicit("p15", [(0, "b"), (5, "b")]))
        claim = core.make_claim(twice.scope, "through", ["b"], value=5)
        self.assertTrue(KIND.true(twice.inst, dict(claim, form=TwoForms("through"))))    # as the kind's checker reads it
        got = twice.add(dict(claim, form=TwoForms("through")), ENUM)
        self.assertTrue(core.refused(got), got)
        self.assertEqual((got.reason, twice.claims), ("false by enumeration", {}))

    def test_a_claim_that_is_no_record_is_refused_not_raised_on(self):
        inst = S.explicit("rec", [(0, "a"), (5, "b")])
        facts = core.FactBase(KIND, inst)
        good = core.make_claim(facts.scope, "through", ["b"], value=5)
        cover = core.make_claim(facts.scope, "cover", ["a"], parts=[["a"]])
        record = "a claim is a record of JSON values"
        fields = "a claim has exactly the fields scope, form, atoms, value, context, parts, id"
        inside = ["b"]
        inside.append(inside)                            # a claim that contains itself (SkeinRev card 0039, N2)
        for bad, reason in ((dict(good, atoms=inside), record), (dict(good, value=json.loads("0.5")), record),
                            (dict(good, value=Fraction(5)), record), (dict(good, atoms={"b"}), record),
                            (dict(cover, parts=[{1: 2}]), record), (None, fields), ({1: 2}, fields),
                            (dict(good, value="five"), "value is not a rational"),
                            (dict(good, value="1/0"), "value is not a rational")):
            with self.subTest(claim=repr(bad)[:60]):
                got = facts.add(bad, ENUM)
                self.assertTrue(core.refused(got), got)
                self.assertEqual(got.reason, reason)
        self.assertEqual(facts.claims, {})
        self.assertEqual(facts.add(good, ENUM), good["id"])                              # control

    def test_a_view_reads_a_second_copy_kept_in_step(self):
        # card 0026 (SkeinRev card 0037, F2): claims stored before and after the view is made are in both copies; the
        # copies are equal and share no claim, so a write past the read-only records changes what the view reads and
        # nothing the rules read
        inst = S.explicit("view", [(0, "a"), (5, "b"), (7, "c")])
        facts = core.FactBase(KIND, inst)
        add = lambda form, atoms, v: facts.add(core.make_claim(facts.scope, form, atoms, value=v), ENUM)
        self.assertEqual(facts.differs(), [])                                            # no view yet
        th = add("through", ["b"], 5)
        view = facts.view()
        add("upper", ["a"], 0)
        facts.close()
        self.assertEqual(facts.differs(), [])
        self.assertEqual([c["form"] for c in facts.claims.values()], ["through", "upper", "excluded"])
        self.assertEqual((dict(view.claims), dict(view.levels), list(view.order)),
                         (facts.claims, facts.levels, facts.order))
        for i in facts.order:
            mine, shown = facts.claims[i], view.claims[i]
            self.assertFalse({id(x) for x in (mine, mine["atoms"], mine["context"])}
                             & {id(x) for x in (shown, shown["atoms"], shown["context"])})
        list.__setitem__(view.claims[th]["atoms"], 0, "a")
        self.assertEqual((view.claims[th]["atoms"], facts.claims[th]["atoms"]), (["a"], ["b"]))
        self.assertEqual((facts.differs(), facts.status("a"), facts.status("b")), (["claims"], "unknown", "excluded"))
        list.__setitem__(facts.view().claims[th]["atoms"], 0, "b")                       # every view reads the one copy
        self.assertEqual(facts.differs(), [])
        out = facts.order[-1]                                                            # excluded(b), by a rule
        premises = list(facts.how[out]["premises"])
        list.clear(view._fb.how[out]["premises"])                                       # SkeinRev card 0039, N4
        self.assertEqual((facts.how[out]["premises"], facts.differs()), (premises, ["how"]))
        self.assertEqual(len(premises), 2)

    def test_a_context_holds_only_excluded_and_required_claims(self):
        # card 0023, SkeinRev card 0032 N2 (its out/latent32.txt, L1): read witnessed(a) as "the solutions that
        # contain a", and through(b, 5) under it is true; with the incumbent 0 it would exclude b, yet b lies in the
        # optimal solution ({b}, 0)
        inst = S.explicit("n2", [(0, "a"), (0, "b"), (5, "ab")])
        asked = []

        class ReadsWitnessed(S.ExplicitKind):
            def check(self, inst, claim, certificate, context, meter):
                asked.append(claim["id"])
                wit = {c["atoms"][0] for c in context if c["form"] == "witnessed"}
                if claim["form"] == "through" and wit:
                    family = [v for v, a in inst["solutions"] if wit | set(claim["atoms"]) <= set(a)]
                    return None if all(v >= Fraction(claim["value"]) for v in family) else core.Refused("false")
                return S.ExplicitKind.check(self, inst, claim, certificate, context, meter)
        kind = ReadsWitnessed()
        facts = core.FactBase(kind, inst)
        s = facts.scope
        wa = facts.add(core.make_claim(s, "witnessed", ["a"]), ENUM)
        self.assertIsInstance(wa, str)                                                   # true: ({a}, 0) is optimal
        bound = core.make_claim(s, "through", ["b"], value=5, context=[wa])
        self.assertIsNone(kind.check(inst, bound, ENUM, [facts.claims[wa]], None))       # this checker would accept it
        asked.clear()
        got = facts.add(bound, ENUM)
        self.assertTrue(core.refused(got))
        self.assertEqual(got.reason, "the context of a checked claim must name excluded or required claims of the "
                                     "fact base")
        self.assertEqual(asked, [])                                                      # refused before any check
        facts.add(core.make_claim(s, "upper", ["a"], value=0), ENUM)
        facts.add(core.make_claim(s, "lower", value=0), ENUM)
        facts.close()
        self.assertEqual(facts.status("b"), "unknown")                                   # b is not excluded
        at_opt = core.make_claim(s, "through", ["b"], value=5, context=[facts.opt()["id"]])
        self.assertTrue(core.refused(facts.add(at_opt, ENUM)))                           # nor is opt a context
        # controls: excluded and required contexts still enter
        pair = facts.add(core.make_claim(s, "excluded", ["a", "b"]), ENUM)
        self.assertIsInstance(facts.add(core.make_claim(s, "through", ["a"], value=0, context=[pair]), ENUM), str)
        inst2 = S.explicit("n2r", [(0, "ac"), (4, "b")])
        facts2 = core.FactBase(S.ExplicitKind(), inst2)
        req = facts2.add(core.make_claim(facts2.scope, "required", ["a"]), ENUM)
        under = facts2.add(core.make_claim(facts2.scope, "through", ["b"], value=99, context=[req]), ENUM)
        self.assertIsInstance(under, str)
        self.assertEqual(facts2.levels[under], "label")

    def test_the_staircase_turns_stored_bounds_into_labels_when_the_incumbent_improves(self):
        inst = S.explicit("st", [(2, "ab"), (3, "c"), (9, "ad"), (5, "e")])
        facts = core.FactBase(KIND, inst)
        s = facts.scope
        for a, v in (("d", 9), ("e", 5), ("c", 3)):
            facts.add(core.make_claim(s, "through", [a], value=v), ENUM)
        self.assertEqual(facts.close(), [])                                              # no incumbent: nothing follows
        facts.add(core.make_claim(s, "upper", ["e"], value=5), ENUM)
        first = facts.close()
        self.assertEqual([facts.claims[i]["atoms"] for i in first], [["d"]])             # 9 > 5; 5 > 5 is false
        self.assertEqual(facts.status("e"), "unknown")
        facts.add(core.make_claim(s, "upper", ["a", "b"], value=2), ENUM)
        second = [facts.claims[i] for i in facts.close()]
        self.assertEqual(sorted(c["atoms"][0] for c in second if c["form"] == "excluded"), ["c", "e"])
        self.assertIsNone(facts.opt())                                                   # no lower bound yet
        facts.add(core.make_claim(s, "lower", value=2), ENUM)
        third = [facts.claims[i] for i in facts.close()]
        self.assertEqual([c["form"] for c in third], ["opt", "witnessed", "witnessed"])
        self.assertEqual({a: facts.status(a) for a in inst["atoms"]},
                         {"a": "witnessed", "b": "witnessed", "c": "excluded", "d": "excluded", "e": "excluded"})
        self.assertEqual(facts.close(), [])
        for cid in facts.order:
            self.assertTrue(holds(inst, facts.claims[cid], facts.levels[cid]))
        self.assertEqual(facts.how[third[0]["id"]]["rule"], "optimal")
        self.assertEqual((facts.best_upper()["value"], facts.best_lower()["value"]), ("2", "2"))
        self.assertEqual(facts.numeric_bound(["d"]), 9)

    def test_a_contradiction_stops_the_run(self):
        facts = core.FactBase(AcceptsAnything(), None)
        facts.add(core.make_claim("faulty:x", "upper", ["a"], value=3), None)
        facts.add(core.make_claim("faulty:x", "lower", value=4), None)
        with self.assertRaises(core.Inconsistent):
            facts.close()
        facts = core.FactBase(AcceptsAnything(), None)
        facts.add(core.make_claim("faulty:x", "upper", ["a"], value=3), None)
        facts.add(core.make_claim("faulty:x", "lower", value=3), None)
        facts.add(core.make_claim("faulty:x", "excluded", ["a"]), None)
        with self.assertRaises(core.Inconsistent):
            facts.close()

    def test_read_history_reads_claims_only(self):
        public = {"atoms": ["a", "b"]}
        ex = core.make_claim("s", "excluded", ["a"])
        pair = core.make_claim("s", "excluded", ["a", "b"])
        hist = [{"test": "T", "target": "a", "claims": [ex, pair], "derived": []},
                {"test": "U", "target": None, "claims": [core.make_claim("s", "upper", ["b"], value=7)],
                 "derived": [core.make_claim("s", "lower", value=5)]},
                {"test": "U2", "target": None, "claims": [core.make_claim("s", "upper", ["b"], value=9)], "derived": []}]
        seen = core.read_history(public, hist)
        self.assertEqual(seen["status"], {"a": "excluded", "b": "unknown"})
        self.assertEqual((seen["upper"], seen["lower"], seen["closed"]), (7, 5, False))
        self.assertEqual(seen["tried"], {("T", "a"), ("U", None), ("U2", None)})


class ReadOnlyRecords(unittest.TestCase):
    """Card 0024: core.read_only gives a record that refuses every change in place, is equal to the value it was
    made from and has the same canonical JSON, shares nothing changeable with it, and copies back to plain values."""
    # what dict and list have beyond object, split into what reads and what changes in place; a method a later
    # interpreter adds fails the first test until it is sorted here
    DICT_READS = {"__class_getitem__", "__contains__", "__getitem__", "__iter__", "__len__", "__or__", "__reversed__",
                  "__ror__", "copy", "fromkeys", "get", "items", "keys", "values"}
    DICT_CHANGES = {"__setitem__": ("k", 1), "__delitem__": ("a",), "__ior__": ({"k": 1},), "clear": (), "pop": ("a",),
                    "popitem": (), "setdefault": ("k", 1), "update": ({"k": 1},)}
    LIST_READS = {"__add__", "__class_getitem__", "__contains__", "__getitem__", "__iter__", "__len__", "__mul__",
                  "__reversed__", "__rmul__", "copy", "count", "index"}
    LIST_CHANGES = {"__setitem__": (0, 9), "__delitem__": (0,), "__iadd__": ([9],), "__imul__": (2,), "append": (9,),
                    "extend": ([9],), "insert": (0, 9), "pop": (), "remove": (1,), "clear": (), "sort": (),
                    "reverse": ()}

    def record(self):
        return {"a": [3, 1, 2], "b": {"c": "x", "d": [None, True]}, "t": (4, [5]), "s": "y"}

    def test_every_change_in_place_is_refused(self):
        self.assertEqual(set(dir(dict)) - set(dir(object)) - self.DICT_READS, set(self.DICT_CHANGES))
        self.assertEqual(set(dir(list)) - set(dir(object)) - self.LIST_READS, set(self.LIST_CHANGES))
        rec = self.record()
        ro = core.read_only(rec)
        before = canonical_json(ro)
        for name, args in self.DICT_CHANGES.items():
            for target in (ro, ro["b"]):
                with self.subTest(name=name), self.assertRaises(TypeError):
                    getattr(target, name)(*args)
        for name, args in self.LIST_CHANGES.items():
            for target in (ro["a"], ro["b"]["d"], ro["t"][1]):
                with self.subTest(name=name), self.assertRaises(TypeError):
                    getattr(target, name)(*(args if name != "remove" else (target[0],)))
        self.assertEqual(canonical_json(ro), before)
        self.assertEqual(ro, rec)

    def test_it_is_the_same_value_and_shares_nothing(self):
        rec = self.record()
        ro = core.read_only(rec)
        self.assertEqual((ro, canonical_json(ro)), (rec, canonical_json(rec)))
        self.assertIsInstance(ro["t"], tuple)                                      # a tuple stays a tuple
        self.assertIs(core.read_only(ro), ro)                                      # already read-only: as it is
        rec["a"].append(7)
        rec["b"]["d"][0] = "changed"
        rec["t"][1].append(6)
        self.assertEqual(canonical_json(ro), canonical_json(self.record()))       # the record did not move
        for back in (copy.deepcopy(ro), pickle.loads(pickle.dumps(ro))):
            self.assertEqual((type(back), type(back["a"]), type(back["b"]["d"])), (dict, list, list))
            self.assertEqual(back, self.record())
            back["a"].append(8)                                                    # plain again: the caller's
        self.assertEqual(type(copy.copy(ro)), dict)
        for bad in ({"a": {1, 2}}, {"a": Fraction(1, 2)}, [object()]):
            with self.assertRaises(TypeError):
                core.read_only(bad)

    def test_anew_shares_nothing_with_a_read_only_record_either(self):
        # card 0026: read_only alone keeps a read-only record, or a read-only part of one, shared. That is no copy
        # against a write that calls no method (heapq, a base-class call); anew=True is, at every depth
        def parts(x):
            inside = [v for v in (x.values() if isinstance(x, dict) else x) if isinstance(v, (dict, list, tuple))]
            return [y for v in inside for y in parts(v)] + ([x] if isinstance(x, (dict, list)) else [])
        ro = core.read_only(self.record())
        self.assertEqual(len(parts(ro)), 5)
        self.assertIs(core.read_only({"k": ro["a"]})["k"], ro["a"])
        for x in (ro, (ro, [ro["b"]]), self.record()):
            new = core.read_only(x, anew=True)
            self.assertEqual(new, x)
            self.assertFalse({id(y) for y in parts(new)} & {id(y) for y in parts(x)})
            self.assertTrue(all(isinstance(y, (core.ReadOnlyDict, core.ReadOnlyList)) for y in parts(new)))
        text, number = type("Text", (str,), {}), type("Number", (int,), {})        # and no object of a subclass
        new = core.read_only({text("k"): [text("v"), number(3), True, None]}, anew=True)
        self.assertEqual(new, {"k": ["v", 3, True, None]})
        self.assertEqual([type(y) for y in list(new) + new["k"]], [str, str, int, bool, type(None)])

    def test_a_record_made_directly_holds_only_read_only_values_and_init_changes_nothing(self):
        # card 0024 after SkeinRev card 0035 T1: a shallow record (read-only on top, a plain list or dict inside)
        # cannot be made, so read_only, which returns a read-only record as it is, never passes on a changeable value
        for bad in ([("a", [1])], [("a", {"b": 1})], [("a", (1, [2]))], [("a", Fraction(1, 2))]):
            with self.subTest(made="dict"), self.assertRaises(TypeError):
                core.ReadOnlyDict(bad)
        for bad in ([[1]], [{"b": 1}], [(1, [2])], [object()]):
            with self.subTest(made="list"), self.assertRaises(TypeError):
                core.ReadOnlyList(bad)
        made = core.ReadOnlyDict([("a", core.ReadOnlyList([1, (2, "x")])), ("b", None), ("c", True)])
        self.assertEqual(made, {"a": [1, (2, "x")], "b": None, "c": True})
        ro, rl = core.read_only({"a": 1}), core.read_only([1])
        ro.__init__({"b": 2})                                                      # a second __init__ call
        rl.__init__([2, 3])
        self.assertEqual((ro, rl), ({"a": 1}, [1]))


class Layout(unittest.TestCase):
    """Card 0023 (SkeinRev card 0032, N5 option b): the core is the top-level package skeinctl beside skeinlab/,
    imported by its own name, and the stage runner accepts a process that holds it
    (stagekit.loaded_origins_refusal)."""

    def test_imported_by_its_own_name_beside_the_pipeline(self):
        import skeinctl
        self.assertIs(sys.modules[S.PACKAGE], skeinctl)
        self.assertEqual(os.path.normcase(os.path.dirname(os.path.abspath(skeinctl.__file__))),
                         os.path.normcase(os.path.abspath(S.FOLDER)))
        self.assertEqual(os.path.normcase(os.path.dirname(os.path.abspath(S.FOLDER))), os.path.normcase(S.ROOT))
        self.assertIs(core, sys.modules[S.PACKAGE + ".core"])
        self.assertEqual([n for n in sys.modules if n.split(".")[0] == "skeinlab_controller"
                          or n.startswith("skeinlab.controller")], [])
        self.assertIsNone(stagekit.loaded_origins_refusal(S.ROOT))

    def test_the_old_place_is_gone(self):
        # no folder skeinlab/controller is left, so the name skeinlab.controller finds nothing: not even an empty
        # namespace package, which the stage runner would refuse
        self.assertFalse(os.path.exists(os.path.join(S.ROOT, "skeinlab", "controller")))
        with self.assertRaises(ModuleNotFoundError):
            importlib.import_module("skeinlab.controller")
        self.assertIsNone(stagekit.loaded_origins_refusal(S.ROOT))

    def test_the_float_guard_reads_the_package_as_pipeline_code(self):
        # test_float_guard applies its json rule only under skeinlab/; the controller parses no JSON either
        from tests.test_float_guard import violations
        files = sorted(f for f in os.listdir(S.FOLDER) if f.endswith(".py"))
        self.assertEqual(files, ["__init__.py", "controllers.py", "core.py", "harness.py", "tsp_check.py",
                                 "tsp_kind.py", "tsp_tests.py"])
        for f in files:
            self.assertEqual(violations(os.path.join(S.FOLDER, f), pipeline=True), [], f)

    def test_the_controller_modules_import_no_floating_point_and_no_random_source(self):
        import ast
        from skeinlab.util import read_bytes
        allowed = {"copy", "fractions", "itertools", "time", "types", "skeinlab", "skeinlab.util", "skeinlab.tspcheck",
                   "skeinlab.tspbounds", "skeinlab.tspinst", "skeinlab.lp"}
        for name in ("__init__", "core", "tsp_check", "tsp_tests", "tsp_kind", "controllers", "harness"):
            tree = ast.parse(read_bytes(S.os.path.join(S.FOLDER, name + ".py")))
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    got = {a.name for a in node.names}
                elif isinstance(node, ast.ImportFrom) and node.level == 0:
                    got = {node.module}
                else:
                    continue
                self.assertTrue(got <= allowed, (name, got))
            if name not in ("harness",):
                self.assertNotIn("time", {a.name for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names})


if __name__ == "__main__":
    unittest.main()
