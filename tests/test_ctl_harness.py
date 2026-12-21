"""The harness (card 0021): budgets read unknown and never no, charges stay inside their caps and apart from wall
time, the log is append-only and chained, a logged run replays with the checker alone, the two trivial
controllers are sound and reproducible, a lying proposer gains nothing, no controller or proposer holds an object the
run reads again, so what one does to its objects changes no checked claim, history or summary (cards 0023, 0024 and
0026), the held-out split is looked at once
through skeinlab.holdout, and a second problem kind runs through the same harness unchanged."""
import copy
import heapq
import itertools
import json
import operator
import os
import shutil
import tempfile
import unittest
from fractions import Fraction

from skeinlab import tspinst as TI
from skeinlab.holdout import HeldOut, HoldoutError
from skeinlab.holdout import read_log as read_look_log
from skeinlab.util import append_text, canonical_json, read_lines, sha256_of_obj, write_text
from tests import ctl_support as S

core = S.core
K = S.module("tsp_check")
T = S.module("tsp_tests")
TK = S.module("tsp_kind")
C = S.module("controllers")
H = S.module("harness")
KIND = TK.TSPKind()
B7 = S.Brute(7)
E7 = list(itertools.combinations(range(7), 2))


def budget(action_cap=10 ** 7, run_cap=10 ** 9, check=10 ** 7, actions=1000, **over):
    b = {"per_action": {u: action_cap for u in TK.UNITS}, "per_run": {u: run_cap for u in TK.UNITS},
         "check_per_action": {"check": check}, "max_actions": actions}
    for key, caps in over.items():
        b[key] = dict(b[key], **caps)
    return b


def inst(i, n=7, lo=1, hi=20):
    return TI.make_instance(S.hash_matrix(n, lo, hi, "harness", i), True)


def truth(instance):
    cost = B7.costs(B7.vec(instance.c))
    opt, lab, _ = B7.labels(cost)
    return opt, {K.edge_name(a, b): lab[q] for q, (a, b) in enumerate(E7)}


def ladder():
    return C.FixedOrder(**C.COMPLETE)


class Soundness(unittest.TestCase):
    def assert_sound(self, instance, summary):
        opt, lab = truth(instance)
        for atom, reading in summary["atoms"].items():
            self.assertIn(reading, ("excluded", "witnessed", "unknown"))
            self.assertFalse(reading == "excluded" and lab[atom] != "E", atom)
            self.assertFalse(reading == "witnessed" and lab[atom] == "E", atom)
        if summary["upper"] is not None:
            self.assertGreaterEqual(Fraction(summary["upper"]), opt)
        if summary["lower"] is not None:
            self.assertLessEqual(Fraction(summary["lower"]), opt)
        if summary["closed"]:
            self.assertEqual(Fraction(summary["upper"]), opt)
        self.assertEqual(sum(summary["readings"].values()), len(summary["atoms"]))

    def test_the_trivial_controllers_are_sound_and_the_ladder_closes(self):
        for i in range(6):
            instance = inst(i)
            res = H.run(KIND, instance, ladder(), budget())
            s = res["summary"]
            self.assert_sound(instance, s)
            self.assertEqual((s["status"], s["closed"], s["readings"]["unknown"], s["refused"]), ("stopped", True, 0, 0))
            pairs = [(h["test"], h["target"]) for h in res["history"]]
            self.assertEqual(len(pairs), len(set(pairs)))                    # no pair twice
            for seed in (1, 2):
                r = H.run(KIND, instance, C.SeededRandom(seed), budget())
                self.assert_sound(instance, r["summary"])
                self.assertEqual(r["summary"]["readings"]["unknown"], 0)
                pairs = [(h["test"], h["target"]) for h in r["history"]]
                self.assertEqual(len(pairs), len(set(pairs)))

    def test_what_a_controller_sees_is_the_history(self):
        instance = inst(0)
        res = H.run(KIND, instance, ladder(), budget())
        public = KIND.describe(instance)
        seen = core.read_history(public, res["history"])
        self.assertEqual(seen["status"], res["summary"]["atoms"])            # the history carries every reading
        self.assertEqual(seen["upper"], Fraction(res["summary"]["upper"]))
        self.assertEqual(seen["lower"], Fraction(res["summary"]["lower"]))
        self.assertTrue(seen["closed"])
        calls = []

        def spy(pub, history):
            calls.append((pub, history))
            return None
        spy.ident = {"name": "spy"}
        H.run(KIND, instance, spy, budget())
        self.assertEqual(calls, [(public, ())])
        self.assertEqual(sorted(public), ["atoms", "data", "id", "kind", "tests"])

    def test_runs_are_reproducible_and_wall_time_is_apart(self):
        instance = inst(1)
        logs = [H.Log(), H.Log()]
        runs = [H.run(KIND, instance, C.SeededRandom(7), budget(), log=lg) for lg in logs]
        self.assertEqual(runs[0]["summary"], runs[1]["summary"])
        self.assertEqual(runs[0]["history"], runs[1]["history"])
        strip = lambda evs: [{k: v for k, v in e.items() if k not in ("wall_ns", "prev")} for e in evs]
        self.assertEqual(strip(logs[0].events), strip(logs[1].events))       # the logs differ in the clock only
        walls = [e["wall_ns"] for e in logs[0].events if e["event"] == "action"]
        self.assertTrue(walls and all(type(w) is int and w >= 0 for w in walls))
        self.assertNotIn("wall_ns", canonical_json(runs[0]["history"]))
        other = H.run(KIND, instance, C.SeededRandom(8), budget())
        self.assertNotEqual(other["summary"]["digest"], runs[0]["summary"]["digest"])
        self.assertEqual(logs[0].events[0]["controller"], {"name": "seeded-random", "seed": 7, "tests": None, "version": 1})


class Budgets(unittest.TestCase):
    def x3_only(self):
        return C.FixedOrder(["NN"], ["X3"], label="x3-only")

    def test_a_budget_hit_reads_unknown_never_no(self):
        instance = inst(2)
        opt, lab = truth(instance)
        full = H.run(KIND, instance, self.x3_only(), budget())
        small = H.run(KIND, instance, self.x3_only(), budget(per_action={"tour": 200}))
        self.assertGreater(full["summary"]["readings"]["excluded"], 0)
        hits = [h for h in small["history"] if h["stop"] == "budget: tour"]
        self.assertTrue(hits)
        for h in small["history"]:
            if h["stop"] is not None:
                self.assertEqual((h["outcome"], h["claims"]), ("unknown", []))
            self.assertTrue(all(v <= 200 for u, v in h["charge"].items() if u == "tour"))
        by_full = {h["target"]: h["outcome"] for h in full["history"]}
        for h in small["history"]:                                           # whatever was answered agrees with the full run
            if h["outcome"] != "unknown":
                self.assertEqual(h["outcome"], by_full[h["target"]])
        yes_full = {h["target"] for h in full["history"] if h["outcome"] == "yes" and h["test"] == "X3"}
        lost = [h["target"] for h in small["history"] if h["target"] in yes_full and h["outcome"] == "unknown"]
        self.assertTrue(lost)                                                # a true exclusion, read unknown, not no
        for atom, reading in small["summary"]["atoms"].items():
            self.assertFalse(reading == "excluded" and lab[atom] != "E")
        self.assertEqual(small["summary"]["outcomes"]["unknown"], len(hits))

    def test_run_caps_and_action_caps_end_the_run(self):
        instance = inst(2)
        r = H.run(KIND, instance, self.x3_only(), budget(per_run={"tour": 1500}))
        self.assertEqual(r["summary"]["status"], "budget: tour")
        self.assertLessEqual(r["summary"]["charge"]["tour"], 1500)
        self.assertGreater(r["summary"]["readings"]["unknown"], 0)
        r = H.run(KIND, instance, ladder(), budget(actions=5))
        self.assertEqual((r["summary"]["status"], r["summary"]["actions"]), ("budget: actions", 5))
        r = H.run(KIND, instance, ladder(), budget(actions=0))
        self.assertEqual((r["summary"]["actions"], r["summary"]["readings"]["unknown"]), (0, 21))
        full = H.run(KIND, instance, ladder(), budget())
        b = budget()
        for h in full["history"]:
            self.assertTrue(all(v <= b["per_action"][u] for u, v in h["charge"].items()))
        total = {}
        for h in full["history"]:
            for u, v in h["charge"].items():
                total[u] = total.get(u, 0) + v
        self.assertEqual(total, full["summary"]["charge"])                   # the run's charge is the sum of its actions'

    def test_the_checker_has_its_own_budget(self):
        instance = inst(2)
        full = H.run(KIND, instance, self.x3_only(), budget())
        tight = H.run(KIND, instance, self.x3_only(), budget(check=50))
        self.assertGreater(full["summary"]["check_charge"]["check"], 50)
        stops = {h["stop"] for h in tight["history"] if h["test"] == "X3" and h["outcome"] == "unknown"}
        self.assertEqual(stops, {"budget: check"})
        self.assertEqual(tight["summary"]["readings"]["excluded"], 0)        # an unchecked claim is no claim
        self.assertNotIn("check", full["summary"]["charge"])                 # proposer and checker counted apart

    def test_a_budget_names_every_cap(self):
        good = budget()
        for bad in ({k: v for k, v in good.items() if k != "max_actions"}, dict(good, extra=1),
                    dict(good, max_actions=-1), dict(good, per_run={"tour": 5}),
                    dict(good, check_per_action={}), dict(good, per_action=dict(good["per_action"], tour=None))):
            with self.assertRaises(ValueError):
                H.run(KIND, inst(0), ladder(), bad)
        loose = budget()
        del loose["per_action"]["tour"], loose["per_run"]["tour"]
        with self.assertRaises(ValueError):                                  # X3 counts tours: no cap, no search
            H.run(KIND, inst(0), self.x3_only(), loose)


class Liar(TK.TSPKind):
    """A proposer that claims every edge excluded with a made-up witness."""

    def run(self, instance, test, target, facts, meter):
        if test != "JV":
            return TK.TSPKind.run(self, instance, test, target, facts, meter)
        claim = core.make_claim(facts.scope, "excluded", [target])
        return T.yes([(claim, {"kind": "jv", "r": next(r for r in range(7) if str(r) not in target.split("-"))})], {})


class Proposers(unittest.TestCase):
    def test_a_lying_proposer_gains_nothing(self):
        instance = inst(3)
        opt, lab = truth(instance)
        res = H.run(Liar(), instance, C.FixedOrder(["NN"], ["JV"], label="jv-only"), budget())
        honest = H.run(KIND, instance, C.FixedOrder(["NN"], ["JV"], label="jv-only"), budget())
        s = res["summary"]
        self.assertGreater(s["refused"], 0)
        for atom, reading in s["atoms"].items():
            self.assertFalse(reading == "excluded" and lab[atom] != "E")
        refused = [h for h in res["history"] if (h["stop"] or "").startswith("refused")]
        self.assertEqual(len(refused), s["refused"])
        self.assertTrue(all(h["outcome"] == "unknown" and not h["claims"] for h in refused))
        self.assertLessEqual(s["readings"]["excluded"], honest["summary"]["readings"]["excluded"])

    def test_claims_come_only_with_yes(self):
        class Confused(TK.TSPKind):
            def run(self, instance, test, target, facts, meter):
                out = TK.TSPKind.run(self, instance, test, target, facts, meter)
                return dict(out, outcome="no") if out["claims"] else out
        with self.assertRaises(ValueError):
            H.run(Confused(), inst(3), ladder(), budget())

    def test_a_proposer_that_writes_the_fact_base_stops_the_run(self):
        # card 0023, SkeinRev card 0032 N3 (its out/latent32.txt, L2): K4 with unit costs, where every edge lies on
        # some optimal tour and on some other; a buggy NN stores excluded(0-1) with no certificate, behind the view on
        # purpose (the view itself has no write). Card 0026: what it reaches is the copy the views read, and any
        # difference from the fact base stops the run, so nothing is left to make a label
        k4 = TI.make_instance([[0, 1, 1, 1], [1, 0, 1, 1], [1, 1, 0, 1], [1, 1, 1, 0]], True)

        class Writes(TK.TSPKind):
            def run(self, instance, test, target, facts, meter):
                if test == "NN":
                    false = core.read_only(core.make_claim(facts.scope, "excluded", ["0-1"]))
                    facts._fb._store(false, {"by": "bug"}, "label")
                return TK.TSPKind.run(self, instance, test, target, facts, meter)
        order = C.FixedOrder(["NN"], [], label="nn-only")
        with self.assertRaises(ValueError) as said:
            H.run(Writes(), k4, order, budget())
        self.assertIn("the test NN wrote the fact base", str(said.exception))
        honest = H.run(KIND, k4, order, budget())["summary"]                     # control: the same run, honest
        self.assertEqual((honest["status"], honest["atoms"]["0-1"]), ("stopped", "unknown"))


K4 = [[0 if i == j else 1 for j in range(4)] for i in range(4)]


class Script:
    """A controller that takes the given actions in order, then stops."""

    def __init__(self, *actions):
        self.actions, self.ident = actions, {"name": "script", "actions": [list(a) for a in actions], "version": 1}

    def __call__(self, public, history):
        return self.actions[len(history)] if len(history) < len(self.actions) else None


T1_SOLUTIONS = [(0, ["a"]), (5, ["b"])]                # SkeinRev card 0035's smallest case: a is optimal, b is not
T1_ACTIONS = (("BEST", None), ("THROUGH", "b"), ("BEST", None))
EXPLICIT_BUDGET = {"per_action": {"enum": 100}, "per_run": {"enum": 10 ** 4}, "check_per_action": {"check": 10},
                   "max_actions": 50}


class CountsDown(Script):
    """A Script that holds the caller's budget and counts it down to nothing in place, by base-class calls: a budget given
    as a read-only record is written too."""

    def __init__(self, caps, *actions):
        Script.__init__(self, *actions)
        self.caps = caps

    def __call__(self, public, history):
        dict.__setitem__(self.caps, "max_actions", 0)
        for unit in list(self.caps["per_run"]):
            dict.__setitem__(self.caps["per_run"], unit, 0)
        return Script.__call__(self, public, history)


def parts(x):
    """Every dict and list in x, through values, items and tuples: what code that holds x can write."""
    out, todo = [], [x]
    while todo:
        y = todo.pop()
        if isinstance(y, (dict, list)):
            out.append(y)
        if isinstance(y, (dict, list, tuple)):
            todo.extend(y.values() if isinstance(y, dict) else y)
    return out


def wipe(x):
    """Empty every dict and list in x by a base-class call, which no read-only record can refuse."""
    for y in parts(x):
        (dict if isinstance(y, dict) else list).clear(y)


def logged_history(path):
    """The history as the log wrote it: each action line's observation, with seq counted among the actions."""
    keys = ("test", "target", "outcome", "stop", "claims", "derived", "evidence", "charge", "check_charge")
    actions = [e for e in H.read_log(path) if e["event"] == "action"]
    return [dict({k: e[k] for k in keys}, seq=n) for n, e in enumerate(actions, 1)]


class Isolation(unittest.TestCase):
    """Cards 0023 and 0024 (SkeinRev card 0033, F1): no controller or proposer can change a checked claim, and one
    that edits its own objects changes nothing checked. Card 0026 (SkeinRev card 0037, F1): nor the history, the
    summary or the log, by any write, because the run reads again no object that they hold. The instance is K4 with
    unit costs (every tour costs 4, so every edge lies on an optimal tour and no exclusion is true), or SkeinRev card
    0035's T1_SOLUTIONS."""

    def test_the_run_reads_no_object_that_a_controller_or_a_proposer_holds(self):
        # by identity, so for every way of writing at once, over all the run returns (the public description and the
        # budget are not in it: the next three tests and the instance's test hold those to what happens). Everything
        # handed in is a read-only record already, which core.read_only alone returns as it is, still shared. One
        # subtest per crossing
        given = {}

        class Holds(Script):
            def __init__(self):
                Script.__init__(self, *T1_ACTIONS)
                self.ident = core.read_only({"name": "holds", "tags": ["t"]})
                given["ident"] = self.ident

            def __call__(self, public, history):
                action = Script.__call__(self, public, history)
                given["history"] = history
                if action is None or action[0] != "BEST":
                    return action
                target = core.read_only([["any"]])                                 # BEST ignores its target
                given.setdefault("action", []).append(target)
                return action[0], target

        class Lends(S.ExplicitKind):
            def run(self, inst, test, target, facts, meter):
                out = S.ExplicitKind.run(self, inst, test, target, facts, meter)
                claims = [(core.read_only(c), core.read_only(dict(cert, note=["n"]))) for c, cert in out["claims"]]
                evidence = core.read_only({"trail": ["first"]})
                given.setdefault("target", []).append(target)
                given.setdefault("shown claims", []).extend(facts.claims.values())
                given.setdefault("shown certificates", []).extend(facts.certificate(i) for i in facts.order)
                given.setdefault("returned claims", []).extend(c for c, _ in claims)
                given.setdefault("returned certificates", []).extend(c for _, c in claims)
                given.setdefault("evidence", []).append(evidence)
                return dict(out, claims=claims, evidence=evidence)
        log = H.Log()
        res = H.run(Lends(), S.explicit("own", T1_SOLUTIONS), Holds(), EXPLICIT_BUDGET, log=log, certificates="full")
        facts = res["facts"]
        held = [res["history"], res["summary"], log.events, facts.claims, facts.levels, facts.order,
                [{k: v for k, v in h.items() if k != "certificate"} for h in facts.how.values()]]
        certificates = [h.get("certificate") for h in facts.how.values()]
        self.assertEqual(sorted(given), ["action", "evidence", "history", "ident", "returned certificates",
                                         "returned claims", "shown certificates", "shown claims", "target"])
        for part, objects in given.items():
            # facts.how keeps the certificate it was given (no rule reads it), so that crossing is held to the rest
            mine = {id(y): y for y in parts(held + ([] if part == "returned certificates" else certificates))}
            with self.subTest(part=part):
                self.assertTrue(parts(objects))
                self.assertEqual([y for y in parts(objects) if id(y) in mine], [])

    def test_a_controller_that_empties_everything_it_holds_changes_nothing(self):
        # SkeinRev card 0037 F1, by the bluntest writes there are: base-class calls, which no record refuses. At each
        # call the controller decides, then empties all it was given and all it gave before
        class Empties(Script):
            def __init__(self, on, *actions):
                Script.__init__(self, *actions)
                self.on, self.ident, self.gave = on, {"name": "empties", "tags": ["t"]}, []

            def __call__(self, public, history):
                action = Script.__call__(self, public, history)
                if self.on:
                    wipe([public, history, self.ident, self.gave])
                if action is not None and action[0] == "BEST":
                    action = (action[0], core.read_only([["any"]]))
                    self.gave.append(action[1])
                return action
        k4, instance = TI.make_instance(K4, True), S.explicit("wipe", T1_SOLUTIONS)
        four = (("NN", None), ("TREE0", "0-1"), ("TREE0", "2-3"), ("JV", "0-1"))
        for kind, inst, caps, actions in ((KIND, k4, budget(), four),
                                          (S.ExplicitKind(), instance, EXPLICIT_BUDGET, T1_ACTIONS)):
            runs = []
            for on in (False, True):
                log = H.Log()
                res = H.run(kind, inst, Empties(on, *actions), caps, log=log, certificates="full")
                self.assertEqual(res["summary"]["digest"], sha256_of_obj(res["history"]))
                H.replay(kind, inst, log.events)
                runs.append((res["summary"], res["history"], res["facts"].claims,
                             [{k: v for k, v in e.items() if k not in ("wall_ns", "prev")} for e in log.events]))
            self.assertEqual(runs[1], runs[0])
            self.assertEqual(sorted(runs[1][0]["atoms"]), kind.describe(inst)["atoms"])

    def test_a_controller_may_use_its_atom_list_as_a_heap(self):
        # SkeinRev card 0037 F1's smallest case, as ordinary code writes it: the open edges are a heap, taken straight
        # from the public description. heapq calls no method of the list, so nothing is refused; the list is the
        # controller's own, so it works as a queue and the run keeps its six atoms
        class Heap:
            ident = {"name": "heap", "version": 1}

            def __call__(self, public, history):
                if not history:
                    return "NN", None
                return ("JV", heapq.heappop(public["atoms"])) if public["atoms"] else None
        k4 = TI.make_instance(K4, True)
        log = H.Log()
        res = H.run(KIND, k4, Heap(), budget(), log=log, certificates="full")
        atoms = ["0-1", "0-2", "0-3", "1-2", "1-3", "2-3"]
        self.assertEqual([h["target"] for h in res["history"]], [None] + atoms)
        self.assertEqual(res["summary"]["atoms"], {a: "unknown" for a in atoms})
        self.assertEqual(res["summary"]["readings"], {"excluded": 0, "witnessed": 0, "unknown": 6})
        H.replay(KIND, k4, log.events)

    def test_a_controller_that_counts_its_budget_down_leaves_the_runs_budget(self):
        # a policy that plans inside its budget is built with the budget the run gets; here it counts down in it, a
        # plain budget or a read-only one (SkeinRev card 0039, N4)
        for caps in (copy.deepcopy(EXPLICIT_BUDGET), core.read_only(EXPLICIT_BUDGET)):
            s = H.run(S.ExplicitKind(), S.explicit("caps", T1_SOLUTIONS), CountsDown(caps, *T1_ACTIONS), caps)["summary"]
            self.assertEqual((s["status"], s["actions"]), ("stopped", 3))
            self.assertEqual((caps["max_actions"], caps["per_run"]), (0, {"enum": 0}))     # it did count down

    def test_every_run_of_a_comparison_has_the_budget_of_the_call(self):
        # SkeinRev card 0039, N1: run copied the budget, but compare handed the caller's own to the next run, so the
        # controller after the one that counts down ended at once, with nothing read
        items = [("k" + str(i), S.explicit("cmp" + str(i), T1_SOLUTIONS)) for i in range(2)]
        plain = Script(*T1_ACTIONS)
        alone = H.compare(S.ExplicitKind(), items, [plain], EXPLICIT_BUDGET)
        self.assertEqual([r["summary"]["readings"]["excluded"] for r in alone], [1, 1])
        for caps in (copy.deepcopy(EXPLICIT_BUDGET), core.read_only(EXPLICIT_BUDGET)):
            both = H.compare(S.ExplicitKind(), items, [CountsDown(caps, *T1_ACTIONS), plain], caps)
            self.assertEqual([r["summary"]["actions"] for r in both], [3, 3, 3, 3])
            self.assertEqual(both[2:], alone)
        # card 0028: the first controller used up items given as an iterator, and one that holds the caller's list of
        # items or of controllers and empties it left the later controllers nothing
        class Empties(Script):
            def __init__(self, held):
                Script.__init__(self, *T1_ACTIONS)
                self.held = held

            def __call__(self, public, history):
                self.held.clear()
                return Script.__call__(self, public, history)
        held, ctls = list(items), []
        ctls += [Empties(ctls), plain]
        for given, order in ((iter(items), [plain, plain]), (held, [Empties(held), plain]), (items, ctls)):
            both = H.compare(S.ExplicitKind(), given, order, EXPLICIT_BUDGET)
            self.assertEqual([r["key"] for r in both], ["k0", "k1", "k0", "k1"])
            self.assertEqual(both[2:], alone)

    def test_a_controller_cannot_write_its_inputs(self):
        # SkeinRev's logs/mut33.txt: NN, then TREE0 on an edge e off NN's tour (through(e, 4)), then the controller
        # writes 5 into that claim's value in its history and asks for one more action; with the claim shared and
        # changeable, close() derived excluded(e). It also drops e from its public description (which once dropped
        # e from the run's summary) and edits the observation and its claim list. Each write must raise
        # TypeError: "catches" records them and goes on, "raises" lets the first one stop the run
        class Writer:
            def __init__(self, mode):
                self.mode, self.e, self.refused = mode, None, []
                self.ident = {"name": "controller-" + mode, "version": 1}

            def attempt(self, name, change):
                try:
                    change()
                except TypeError:
                    self.refused.append(name)

            def __call__(self, public, history):
                if len(history) == 0:
                    return "NN", None
                if len(history) == 1:
                    tour = history[0]["claims"][0]["atoms"]
                    self.e = next(a for a in public["atoms"] if a not in tour)
                    return "TREE0", self.e
                if len(history) == 2:
                    th = next(c for c in history[1]["claims"] if c["form"] == "through")
                    if self.mode == "raises":
                        th["value"] = "5"
                    if self.mode == "catches":
                        self.attempt("claim", lambda: operator.setitem(th, "value", "5"))
                        self.attempt("public", lambda: public["atoms"].remove(self.e))
                        self.attempt("observation", lambda: operator.setitem(history[1], "stop", "edited"))
                        self.attempt("claim list", lambda: history[1]["claims"].append(th))
                    return "JV", self.e
                return None
        inst = TI.make_instance(K4, True)
        with self.assertRaises(TypeError):
            H.run(KIND, inst, Writer("raises"), budget())
        digests = {}
        for mode in ("reads", "catches"):
            ctl, log = Writer(mode), H.Log()
            res = H.run(KIND, inst, ctl, budget(), log=log, certificates="full")
            s = res["summary"]
            self.assertEqual((s["status"], len(s["atoms"]), s["atoms"][ctl.e]), ("stopped", 6, "unknown"), mode)
            self.assertEqual([c["value"] for c in res["facts"].of_form("through")], ["4"])
            digests[mode] = s["digest"]
            H.replay(KIND, inst, log.events)                                       # the full log replays
        self.assertEqual(ctl.refused, ["claim", "public", "observation", "claim list"])
        self.assertEqual(digests["catches"], digests["reads"])                     # the same run, as recorded

    def test_a_proposer_cannot_write_through_the_fact_base(self):
        # card 0024: at its first JV, a proposer tries every write a slip could make through what it is given: a
        # stored claim in place, the claims and levels mappings, a list inside a claim, the order, the fact base's
        # private store and its certificates. "catches" records each refusal and goes on; "raises" lets the first
        # write stop the run
        class Pokes(TK.TSPKind):
            def __init__(self, mode):
                self.mode, self.refused = mode, []

            def attempt(self, name, change):
                try:
                    change()
                except (TypeError, AttributeError) as why:
                    self.refused.append((name, type(why).__name__))

            def run(self, instance, test, target, facts, meter):
                if test == "JV" and self.mode != "reads" and not self.refused:
                    th, up = facts.of_form("through")[0], facts.best_upper()
                    if self.mode == "raises":
                        th["value"] = "5"
                    self.attempt("claim", lambda: operator.setitem(th, "value", "5"))
                    self.attempt("claims", lambda: operator.setitem(facts.claims, th["id"], dict(th, value="5")))
                    self.attempt("levels", lambda: operator.setitem(facts.levels, th["id"], "label"))
                    self.attempt("atoms", lambda: th["atoms"].append("0-1"))
                    self.attempt("order", lambda: facts.order.append(th["id"]))
                    self.attempt("store", lambda: facts._store(th, {"by": "bug"}, "label"))
                    self.attempt("how", lambda: facts.how[up["id"]].clear())
                    self.attempt("certificate", lambda: facts.certificate(up["id"])["tour"].reverse())
                return TK.TSPKind.run(self, instance, test, target, facts, meter)
        inst = TI.make_instance(K4, True)
        order = C.FixedOrder(["NN"], ["TREE0", "JV"], label="tree0-then-jv")
        with self.assertRaises(TypeError):
            H.run(Pokes("raises"), inst, order, budget())
        kinds = {mode: Pokes(mode) for mode in ("reads", "catches")}
        runs = {mode: H.run(kinds[mode], inst, order, budget()) for mode in kinds}
        self.assertEqual(runs["catches"]["summary"]["digest"], runs["reads"]["summary"]["digest"])
        self.assertTrue(all(c["value"] == "4" for c in runs["catches"]["facts"].of_form("through")))
        self.assertEqual(runs["catches"]["summary"]["readings"], {"excluded": 0, "witnessed": 0, "unknown": 6})
        self.assertEqual(kinds["catches"].refused, [
            ("claim", "TypeError"), ("claims", "TypeError"), ("levels", "TypeError"), ("atoms", "TypeError"),
            ("order", "AttributeError"), ("store", "AttributeError"), ("how", "AttributeError"),
            ("certificate", "TypeError")])

    def test_a_proposer_that_edits_a_claim_it_returned_changes_nothing_checked(self):
        # a buggy TREE0 keeps the claim it returned and, at the next action, writes 5 into its value; before the
        # fix the fact base stored that very object, and close() derived excluded(e). The size guard of N3 does
        # not see this: no claim is added
        # (and it writes into the evidence it returned, which the history kept, so the digest drifted from the log)
        class Keeps(TK.TSPKind):
            kept, notes = [], []

            def run(self, instance, test, target, facts, meter):
                for claim in self.kept:
                    claim["value"] = "5"
                for ev in self.notes:
                    ev["edited"] = "later"
                    ev["trail"].append("later")                         # inside it too (SkeinRev card 0035, T1)
                out = TK.TSPKind.run(self, instance, test, target, facts, meter)
                if test == "TREE0":
                    out = dict(out, evidence=dict(out["evidence"], trail=["first"]))
                    self.kept.extend(c for c, _ in out["claims"])
                    self.notes.append(out["evidence"])
                return out
        inst = TI.make_instance(K4, True)
        order = C.FixedOrder(["NN"], ["TREE0", "JV"], label="tree0-then-jv")
        d = tempfile.mkdtemp(prefix="skeinlab-ctl-")
        try:
            path = os.path.join(d, "log.jsonl")
            res = H.run(Keeps(), inst, order, budget(), log=H.Log(path))
            logged = [e for e in H.read_log(path) if e["event"] == "action"]       # as written at each action
        finally:
            shutil.rmtree(d)
        s = res["summary"]
        self.assertTrue(Keeps.kept and all(c["value"] == "5" for c in Keeps.kept))    # the edits happened
        self.assertTrue(Keeps.notes and all(ev["edited"] == ev["trail"][-1] == "later" for ev in Keeps.notes))
        self.assertEqual(s["readings"], {"excluded": 0, "witnessed": 0, "unknown": 6})
        self.assertTrue(all(c["value"] == "4" for c in res["facts"].of_form("through")))
        self.assertEqual([canonical_json(h["evidence"]) for h in res["history"]],
                         [canonical_json(e["evidence"]) for e in logged])

    def test_a_proposer_that_edits_inside_a_claim_it_returned_changes_nothing_checked(self):
        # SkeinRev card 0035 T1 (its M2): solutions ({a}, 0) and ({b}, 5), actions BEST, THROUGH b, BEST. The proposer
        # keeps the through([b], 5) it returned and, at its next call, writes a inside its atoms. Had the fact base
        # kept the proposer's list (a shallow copy), it would hold through([a], 5), and close() could derive
        # excluded(a), although a is optimal
        class KeepsInside(S.ExplicitKind):
            kept = []

            def run(self, inst, test, target, facts, meter):
                for claim in self.kept:
                    claim["atoms"][0] = "a"
                out = S.ExplicitKind.run(self, inst, test, target, facts, meter)
                if test == "THROUGH":
                    self.kept.extend(c for c, _ in out["claims"])
                return out
        instance = S.explicit("t1", T1_SOLUTIONS)
        res = H.run(KeepsInside(), instance, Script(*T1_ACTIONS), EXPLICIT_BUDGET)
        honest = H.run(S.ExplicitKind(), instance, Script(*T1_ACTIONS), EXPLICIT_BUDGET)
        self.assertEqual([c["atoms"] for c in KeepsInside.kept], [["a"]])            # the edit happened
        s = res["summary"]
        self.assertEqual((s["atoms"], s["digest"]), (honest["summary"]["atoms"], honest["summary"]["digest"]))
        self.assertEqual((s["atoms"]["a"] == "excluded", s["atoms"]["b"]), (False, "excluded"))

    def test_an_action_and_an_ident_are_recorded_as_given(self):
        # SkeinRev card 0035 C1 (its P7): the controller returns ("BEST", t) for a list t that it keeps, then appends
        # to t and renames itself in its ident; the proposer tries to append to the target it is given. The action
        # is copied when it is received and the ident once at the start (cards 0024 and 0026), so the proposer's write
        # is refused, the history and its digest are as logged, and the start and end lines name one controller.
        # Card 0026: t is a read-only record written by base-class calls, the proposer pushes on its target with heapq
        # too, and it has hold of the controller (a policy and a test may share state) and writes t while it runs.
        # The test's name is a list here, which no shipped kind uses: the proposer pushes on that as well
        class Edits:
            def __init__(self):
                self.t, self.ident = core.read_only([]), {"name": "edits", "version": 1}

            def __call__(self, public, history):
                if history:
                    list.append(self.t, "later")
                    self.ident["name"] = "renamed"
                return (["BEST"], self.t) if len(history) < 2 else None

        class Touches(S.ExplicitKind):
            refused = []

            def run(self, inst, test, target, facts, meter):
                try:
                    target.append("proposer")
                except TypeError:
                    self.refused.append(test[0])
                name = test[0]
                heapq.heappush(target, "proposer")
                heapq.heappush(test, "proposer")
                list.append(ctl.t, "meanwhile")
                return S.ExplicitKind.run(self, inst, name, target, facts, meter)
        ctl = Edits()
        d = tempfile.mkdtemp(prefix="skeinlab-ctl-")
        try:
            path = os.path.join(d, "log.jsonl")
            res = H.run(Touches(), S.explicit("c1", T1_SOLUTIONS), ctl, EXPLICIT_BUDGET, log=H.Log(path))
            events, logged = H.read_log(path), logged_history(path)
        finally:
            shutil.rmtree(d)
        self.assertEqual(Touches.refused, ["BEST", "BEST"])
        self.assertEqual([h["target"] for h in res["history"]], [[], ["meanwhile", "later"]])
        self.assertEqual([h["test"] for h in res["history"]], [["BEST"], ["BEST"]])
        self.assertEqual(res["summary"]["digest"], sha256_of_obj(logged))
        self.assertEqual((events[0]["controller"], events[-1]["controller"]), ({"name": "edits", "version": 1},) * 2)

    def test_a_write_past_the_view_stops_the_run_before_it_makes_a_label(self):
        # SkeinRev card 0035 P6 and card 0037 F2 and section 1 (its P5, P6, P8 to P10): actions BEST, THROUGH b, BEST. At
        # its third call the proposer writes past the view, by heapq on a claim it was shown, by a base-class call, or
        # behind the view under _fb. Every way to leave one of the four records different is here: an entry added,
        # removed, replaced under its id, replaced by a false claim under that claim's own id with every size kept,
        # and edited in place. The run must stop at that call, naming the records, before close() can use any of it
        def false_claim(fb):
            return core.read_only(core.make_claim(fb.scope, "through", ["a"], value=5))      # ({a}, 0) is a solution

        def swap(fb, i):
            c = false_claim(fb)
            for record in (fb.claims, fb.levels, fb.how):
                record[c["id"]] = record.pop(i)
            fb.claims[c["id"]] = c
            fb.order[fb.order.index(i)] = c["id"]
        writes = {
            "claims, added": lambda facts, i: operator.setitem(facts._fb.claims, "claim:x", false_claim(facts._fb)),
            "claims, removed": lambda facts, i: facts._fb.claims.pop(i),
            "claims, replaced": lambda facts, i: operator.setitem(facts._fb.claims, i, false_claim(facts._fb)),
            "claims, atoms edited by heapq": lambda facts, i: heapq.heapreplace(facts.of_form("through")[0]["atoms"], "a"),
            "claims, value edited": lambda facts, i: dict.__setitem__(facts.claims[i], "value", "9"),
            "claims, id edited": lambda facts, i: dict.__setitem__(facts.claims[i], "id", "claim:x"),
            "levels, added": lambda facts, i: operator.setitem(facts._fb.levels, "claim:x", "label"),
            "levels, removed": lambda facts, i: facts._fb.levels.pop(i),
            "levels, replaced": lambda facts, i: operator.setitem(facts._fb.levels, i, "label"),
            "order, added": lambda facts, i: facts._fb.order.append(i),
            "order, removed": lambda facts, i: facts._fb.order.remove(i),
            "order, replaced": lambda facts, i: facts._fb.order.reverse(),
            "how, added": lambda facts, i: operator.setitem(facts._fb.how, "claim:x", {"by": "bug"}),
            "how, removed": lambda facts, i: facts._fb.how.pop(i),
            "how, replaced": lambda facts, i: operator.setitem(facts._fb.how[i], "by", "bug"),
            "claims, levels, order, how, swapped": lambda facts, i: swap(facts._fb, i)}

        class Writes(S.ExplicitKind):
            write, undo = None, None

            def run(self, inst, test, target, facts, meter):
                through = [c["id"] for c in facts.of_form("through")]
                if test == "BEST" and through and self.write is not None:
                    self.write(facts, through[0])
                    if self.undo is not None:
                        self.undo(facts, through[0])
                return S.ExplicitKind.run(self, inst, test, target, facts, meter)
        instance = S.explicit("past", T1_SOLUTIONS)
        for name, write in writes.items():
            kind, log = Writes(), H.Log()
            kind.write = write
            with self.subTest(write=name):
                with self.assertRaises(ValueError) as said:
                    H.run(kind, instance, Script(*T1_ACTIONS), EXPLICIT_BUDGET, log=log)
                records = [r for r in ("claims", "levels", "order", "how") if r in name.split(", ")]
                self.assertIn("the test BEST wrote the fact base it was shown (" + ", ".join(records) + ")",
                              str(said.exception))
                self.assertEqual([e["event"] for e in log.events], ["start", "action", "action"])
        honest = H.run(S.ExplicitKind(), instance, Script(*T1_ACTIONS), EXPLICIT_BUDGET)["summary"]   # control
        kind = Writes()                                 # and a write undone within the call: nothing to find, or to fear
        kind.write, kind.undo = (writes["claims, atoms edited by heapq"],
                                 lambda facts, i: heapq.heapreplace(facts.claims[i]["atoms"], "b"))
        undone = H.run(kind, instance, Script(*T1_ACTIONS), EXPLICIT_BUDGET)["summary"]
        self.assertEqual(undone, honest)
        self.assertEqual(honest["atoms"], {"a": "unknown", "b": "excluded"})

    def test_a_proposer_does_not_reach_the_checker_through_the_view(self):
        # card 0028, section 4: the copy behind the view held the run's own kind, so a proposer could replace its check
        # and have any claim accepted. K4 with unit costs: every edge lies on an optimal tour, so excluded(0-1) is false
        class Swaps(TK.TSPKind):
            def run(self, instance, test, target, facts, meter):
                try:
                    facts._fb.kind.check = lambda *args: None
                except AttributeError:                       # no kind there; the false claim is made all the same
                    pass
                return T.yes([(core.make_claim(facts.scope, "excluded", [target]), {"kind": "jv", "r": 2})], {})
        s = H.run(Swaps(), TI.make_instance(K4, True), Script(("JV", "0-1")), budget())["summary"]
        self.assertEqual((s["atoms"]["0-1"], s["refused"]), ("unknown", 1))

    def test_a_certificate_is_checked_as_the_log_shows_it(self):
        # SkeinRev card 0041, section 3: a certificate that answers differently from one reading to the next. On these
        # four cities the tour 0-1-2-3 costs 4 and every other tour 6. The certificate names it while the checker reads
        # the cost, and 0-2-1-3 while it reads the edges, so upper(4) entered with the edges of 0-2-1-3; ROOT proves
        # lower(4), and 0-2 then read witnessed, although no optimal tour uses it. Card 0029: a certificate that is no
        # JSON record cannot be copied; it is refused, as before, and does not stop the run
        class TwoTours(dict):
            reads = 0

            def __getitem__(self, key):
                if key == "tour":
                    self.reads += 1
                    return [0, 1, 2, 3] if self.reads == 1 else [0, 2, 1, 3]
                return dict.__getitem__(self, key)

        class Gives(TK.TSPKind):
            def run(self, instance, test, target, facts, meter):
                if test != "NN":
                    return TK.TSPKind.run(self, instance, test, target, facts, meter)
                claim = core.make_claim(facts.scope, "upper", ["0-2", "0-3", "1-2", "1-3"], value=4)
                return T.yes([(claim, self.certificate)], {})
        ring = TI.make_instance([[0, 1, 2, 1], [1, 0, 1, 2], [2, 1, 0, 1], [1, 2, 1, 0]], True)
        inside = {"kind": "tour"}
        inside["tour"] = inside
        for certificate, why in (
                (TwoTours(kind="tour", tour=[0, 1, 2, 3]), "the claim's atoms are not the tour's edges"),
                ({"kind": "tour", "tour": Fraction(1)}, "malformed certificate"),
                ({"kind": "tour", "tour": json.loads("0.5")}, "malformed certificate"),
                (inside, "malformed certificate")):
            kind = Gives()
            kind.certificate = certificate
            with self.subTest(certificate=repr(certificate)):               # reads nothing by []
                res = H.run(kind, ring, Script(("NN", None), ("ROOT", None)), budget())
                s = res["summary"]
                self.assertEqual(res["history"][0]["stop"], "refused: " + why)
                self.assertEqual((s["upper"], s["lower"], s["refused"], s["readings"]["unknown"]), (None, "4", 1, 6))

    def test_a_claim_of_the_fact_base_that_does_not_match_its_id_is_found_at_the_end(self):
        # Claude A's option (4) on SkeinRev card 0035, 4.3. No proposer reaches the fact base itself (card 0026), so
        # this stands for a fault in trusted code: the test takes hold of the fact base as run makes it, and writes a
        # into the atoms of a stored claim in both copies, so that differs() has nothing to see. The claim's id field
        # still equals its key (SkeinRev card 0037, N2): only its content no longer matches
        made = []

        class Caught(core.FactBase):
            def __init__(self, kind, inst):
                core.FactBase.__init__(self, kind, inst)
                made.append(self)
        for form in ("through", "excluded"):
            class Faulty(S.ExplicitKind):
                def run(self, inst, test, target, facts, meter):
                    fb = made[-1]
                    for i in [c["id"] for c in fb.of_form(form) if test == "BEST"]:
                        for copy_of in (fb, fb.shown):
                            list.__setitem__(copy_of.claims[i]["atoms"], 0, "a")
                    return S.ExplicitKind.run(self, inst, test, target, facts, meter)
            log, real = H.Log(), H.FactBase
            H.FactBase = Caught
            try:
                with self.subTest(form=form):                     # through enters by the checker, excluded by a rule
                    with self.assertRaises(ValueError) as said:
                        H.run(Faulty(), S.explicit("trip", T1_SOLUTIONS), Script(*T1_ACTIONS), EXPLICIT_BUDGET, log=log)
                    self.assertIn("a stored claim was changed in place or replaced", str(said.exception))
                    self.assertEqual([e["event"] for e in log.events], ["start", "action", "action", "action"])
            finally:
                H.FactBase = real

    def test_an_instance_that_a_proposer_changes_stops_the_run(self):
        # SkeinRev card 0037 N7 (its P16): this kind's instance holds a list, against core.ProblemKind. A proposer
        # that drops the solution ({a}, 0) makes the checker accept lower(5), although the optimum is 0. And a kind that
        # describes an instance once and keeps the record: a proposer that empties it would empty the summary, did
        # the run not read its own copy of the description
        class Drops(S.ExplicitKind):
            def run(self, inst, test, target, facts, meter):
                del inst["solutions"][0]
                return S.ExplicitKind.run(self, inst, test, target, facts, meter)

        class Describes(S.ExplicitKind):
            kept = None

            def describe(self, inst):
                if self.kept is None:
                    self.kept = core.read_only(S.ExplicitKind.describe(self, inst))
                return self.kept

            def run(self, inst, test, target, facts, meter):
                list.clear(self.kept["atoms"])
                return S.ExplicitKind.run(self, inst, test, target, facts, meter)
        for kind, lower in ((Drops(), "5"), (Describes(), "0")):
            log = H.Log()
            with self.subTest(kind=type(kind).__name__):
                with self.assertRaises(ValueError) as said:
                    H.run(kind, S.explicit("n7", T1_SOLUTIONS), Script(("FLOOR", None)), EXPLICIT_BUDGET, log=log)
                self.assertIn("the instance changed during the run", str(said.exception))
                self.assertEqual([(e["event"], [c["value"] for c in e.get("claims", [])]) for e in log.events],
                                 [("start", []), ("action", [lower])])             # accepted, but no summary says so


class Logs(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="skeinlab-ctl-")
        self.path = os.path.join(self.dir, "run.jsonl")

    def tearDown(self):
        shutil.rmtree(self.dir)

    def test_the_log_is_chained_and_only_grows(self):
        instance = inst(4)
        H.run(KIND, instance, ladder(), budget(), log=H.Log(self.path))
        first = list(read_lines(self.path))
        H.run(KIND, instance, C.SeededRandom(3), budget(), log=H.Log(self.path))    # a new object continues the file
        lines = list(read_lines(self.path))
        self.assertEqual(lines[:len(first)], first)
        events = H.read_log(self.path)
        self.assertEqual([e["seq"] for e in events], list(range(1, len(lines) + 1)))
        self.assertEqual([e["event"] for e in events].count("start"), 2)
        self.assertEqual(events[0]["budget"], budget())
        self.assertEqual(events[0]["instance"], TI.instance_id(instance))
        for change in ("edit", "drop", "swap", "append-unchained"):
            bad = list(lines)
            if change == "edit":
                bad[3] = bad[3].replace('"outcome":"yes"', '"outcome":"no"', 1).replace('"outcome":"no"', '"outcome":"yes"', 1) \
                    if '"outcome":"no"' in bad[3] else bad[3].replace('"outcome":"yes"', '"outcome":"no"', 1)
            elif change == "drop":
                del bad[2]
            elif change == "swap":
                bad[2], bad[3] = bad[3], bad[2]
            else:
                bad.append(canonical_json({"event": "start", "seq": len(bad) + 1, "prev": ""}) + "\n")
            self.assertNotEqual(bad, lines, change)
            other = os.path.join(self.dir, change + ".jsonl")
            write_text(other, "".join(bad))
            with self.assertRaises(H.LogError):
                H.read_log(other)
        self.assertEqual(H.read_log(os.path.join(self.dir, "absent.jsonl")), [])

    def test_a_logged_run_replays_with_the_checker_alone(self):
        instance = inst(4)
        log = H.Log(self.path)
        res = H.run(KIND, instance, ladder(), budget(), log=log, certificates="full")
        events = H.read_log(self.path)
        facts = H.replay(KIND, instance, events)
        self.assertEqual({a: facts.status(a) for a in res["summary"]["atoms"]}, res["summary"]["atoms"])
        self.assertEqual(sorted(facts.claims), sorted(res["facts"].claims))

        def boom(*args, **kw):
            raise AssertionError("replay ran a proposer")
        real = TK.TSPKind.run
        try:
            TK.TSPKind.run = boom
            H.replay(KIND, instance, events)
        finally:
            TK.TSPKind.run = real
        with_claims = [i for i, e in enumerate(events) if e["event"] == "action" and e["claims"]]
        lp = next(i for i in with_claims if events[i]["test"] == "SEC")
        jv = next(i for i in with_claims if events[i]["certificates"][0]["kind"] in ("jv", "max3"))
        derived = next(i for i, e in enumerate(events) if e["event"] == "action" and e["derived"])
        for change in ("certificate", "value", "derived", "reading", "instance", "truncated"):
            bad = copy.deepcopy(events)
            if change == "certificate":
                c = bad[jv]["certificates"][0]
                c["r"] = int(bad[jv]["target"].split("-")[0])               # an end of the edge is no witness
            elif change == "value":
                old = bad[lp]["claims"][0]
                bad[lp]["claims"][0] = core.make_claim(old["scope"], "through", old["atoms"],
                                                       value=Fraction(old["value"]) + 1)
            elif change == "derived":
                old = bad[derived]["derived"][0]
                bad[derived]["derived"][0] = core.make_claim(old["scope"], old["form"], ["0-1"] if old["atoms"] != ["0-1"]
                                                            else ["0-2"], value=old["value"], context=old["context"])
            elif change == "reading":
                atom = next(a for a, r in bad[-1]["atoms"].items() if r == "witnessed")
                bad[-1]["atoms"][atom] = "excluded"
            elif change == "instance":
                with self.assertRaises(H.ReplayError):
                    H.replay(KIND, inst(5), bad)
                continue
            else:
                bad = bad[:-1]
            with self.assertRaises(H.ReplayError, msg=change):
                H.replay(KIND, instance, bad)
        # card 0026 (SkeinRev card 0037, idea 1): the end line speaks of every atom the kind names, and its counts are
        # those of its atoms. A line that left an atom out replayed before
        atom = next(iter(events[-1]["atoms"]))
        kept = {a: r for a, r in events[-1]["atoms"].items() if a != atom}
        fewer = dict(events[-1]["readings"])
        fewer[events[-1]["atoms"][atom]] -= 1
        self.assertEqual((events[-1]["closed"], events[-1]["lower"]), (True, events[-1]["upper"]))
        above, below = (core.qstr(Fraction(events[-1]["upper"]) + d) for d in (1, -1))
        for change, line in (("an atom left out", {"atoms": kept, "readings": fewer}),
                             ("a count", {"readings": dict(events[-1]["readings"], unknown=1)}),
                             # SkeinRev card 0039, N4: the bounds and the closed flag
                             ("no upper", {"upper": None}), ("another upper", {"upper": above}),
                             ("no lower", {"lower": None}), ("another lower", {"lower": below}),
                             ("not closed", {"closed": False})):
            with self.subTest(change=change), self.assertRaises(H.ReplayError):
                H.replay(KIND, instance, events[:-1] + [dict(events[-1], **line)])
        digest_only = H.Log()
        H.run(KIND, instance, ladder(), budget(), log=digest_only)
        with self.assertRaises(H.ReplayError):
            H.replay(KIND, instance, digest_only.events)
        self.assertTrue(all("certificates" not in e for e in digest_only.events if e["event"] == "action"))
        self.assertEqual([e["certificate_sha256"] for e in digest_only.events if e["event"] == "action"],
                         [e["certificate_sha256"] for e in events if e["event"] == "action"])


class HeldOutSplit(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="skeinlab-ctl-")
        self.run_log = os.path.join(self.dir, "run.jsonl")
        self.look_log = os.path.join(self.dir, "looks.jsonl")
        self.made = []

    def tearDown(self):
        shutil.rmtree(self.dir)

    def spec(self, salt="ctl-heldout-test"):
        return {"purpose": "controller harness test", "families": ["F4"], "n": 6, "count": 3, "salt": salt,
                "generator": TI.GENERATOR_VERSION}

    def generate(self, salt="ctl-heldout-test"):
        self.made.append(salt)
        return [(["F4", 6, i], TI.family_instance("F4", salt, 6, i)) for i in range(3)]

    def make_split(self, ids):
        self.frozen_at_creation = set(ids)
        self.assertEqual(self.made, [])                                      # nothing exists before the look
        return HeldOut.b1_instances(self.spec(), self.generate, self.look_log, ids)

    def test_frozen_then_one_look_then_runs(self):
        ctls = [ladder(), C.SeededRandom(5)]
        log = H.Log(self.run_log)
        split_id, results = H.heldout(KIND, self.make_split, ctls, budget(), log)
        self.assertEqual(self.made, ["ctl-heldout-test"])
        self.assertEqual(len(results), 6)
        self.assertTrue(all(r["summary"]["split"] == split_id for r in results))
        events = H.read_log(self.run_log)
        kinds = [e["event"] for e in events]
        look_at = kinds.index("look")
        self.assertEqual(kinds[:look_at], ["frozen", "frozen"])              # frozen before the look, runs after
        self.assertNotIn("start", kinds[:look_at])
        self.assertEqual(sorted(e["query"] for e in events[:look_at]), sorted(self.frozen_at_creation))
        self.assertEqual(events[look_at]["queries"], sorted(H.query_id(KIND, c, budget()) for c in ctls))
        looks = read_look_log(self.look_log)
        self.assertEqual([e["event"] for e in looks], ["created", "look"])
        self.assertEqual(looks[1]["queries"], events[look_at]["queries"])
        self.assertEqual(looks[1]["split"], split_id)
        with self.assertRaises(HoldoutError):                                # the same split, a second time
            H.heldout(KIND, self.make_split_again, ctls, budget(), log)
        self.assertEqual(self.made, ["ctl-heldout-test"])                    # and nothing was generated again
        self.assertEqual([e["event"] for e in H.read_log(self.run_log)].count("look"), 1)

    def make_split_again(self, ids):
        return HeldOut.b1_instances(self.spec(), self.generate, self.look_log, ids)

    def test_every_held_out_run_has_a_frozen_controller_and_the_frozen_budget(self):
        # SkeinRev card 0039, N1: a controller that counts the caller's budget down left the later runs a budget that no
        # query froze; so did code of the caller's that runs after the freezing, here make_split (card 0028). And
        # controllers given as an iterator were all used up by the freezing: the one look was spent and nothing ran
        caps, log = core.read_only(budget()), H.Log(self.run_log)       # a read-only budget is copied too
        actions = (("NN", None), ("ROOT", None))
        ctls = [CountsDown(caps, *actions), C.FixedOrder(["NN"], [], label="nn")]

        def make_split(ids):
            dict.__setitem__(caps, "max_actions", 1)
            return self.make_split(ids)
        _, results = H.heldout(KIND, make_split, iter(ctls), caps, log)
        self.assertEqual([r["summary"]["actions"] for r in results], [2, 2, 2, 1, 1, 1])
        events = H.read_log(self.run_log)
        frozen = [canonical_json([e["controller"], e["budget"]]) for e in events if e["event"] == "frozen"]
        started = [canonical_json([e["controller"], e["budget"]]) for e in events if e["event"] == "start"]
        self.assertEqual(started, [f for f in frozen for _ in range(3)])
        self.assertEqual(events[0]["budget"], budget())

    def test_a_look_needs_frozen_queries(self):
        log = H.Log(self.run_log)

        def unfrozen(ids):
            return HeldOut.b1_instances(self.spec("other"), lambda: self.generate("other"), self.look_log, set())
        with self.assertRaises(HoldoutError):
            H.heldout(KIND, unfrozen, [ladder()], budget(), log)
        self.assertEqual(self.made, [])
        self.assertNotIn("look", [e["event"] for e in H.read_log(self.run_log)])
        with self.assertRaises(HoldoutError):                                # no controller: nothing frozen, no look
            H.heldout(KIND, self.make_split_again, [], budget(), log)
        self.assertEqual(self.made, [])

    def test_a_changed_budget_or_controller_is_another_query(self):
        a = H.query_id(KIND, ladder(), budget())
        self.assertNotEqual(a, H.query_id(KIND, ladder(), budget(actions=999)))
        self.assertNotEqual(a, H.query_id(KIND, C.SeededRandom(1), budget()))
        self.assertNotEqual(H.query_id(KIND, C.SeededRandom(1), budget()), H.query_id(KIND, C.SeededRandom(2), budget()))
        self.assertEqual(a, H.query_id(KIND, ladder(), budget()))


class SecondKind(unittest.TestCase):
    """A problem kind with nothing of TSP in it runs through the same core and harness: no core change."""

    def test_the_explicit_kind_runs_and_reads_true(self):
        kind = S.ExplicitKind()
        ctl = C.FixedOrder(["BEST", "FLOOR"], ["THROUGH"], label="explicit-order")
        caps = {"per_action": {"enum": 100}, "per_run": {"enum": 10 ** 4}, "check_per_action": {"check": 10},
                "max_actions": 50}
        for i in range(20):
            sols = [(1 + (i * j) % 5, [a for k, a in enumerate("abcd") if (i + j + k * j) % 3 == 0]) for j in range(1, 6)]
            instance = S.explicit("k" + str(i), sols)
            log = H.Log()
            res = H.run(kind, instance, ctl, caps, log=log, certificates="full")
            s = res["summary"]
            opt = min(v for v, _ in instance["solutions"])
            best = [set(a) for v, a in instance["solutions"] if v == opt]
            self.assertTrue(s["closed"])
            self.assertEqual(Fraction(s["upper"]), opt)
            for atom, reading in s["atoms"].items():
                in_some = any(atom in a for a in best)
                self.assertEqual(reading, "witnessed" if atom in min(instance["solutions"])[1]
                                 else ("unknown" if in_some else "excluded"))
            H.replay(kind, instance, log.events)
            tiny = H.run(kind, instance, ctl, dict(caps, per_run={"enum": 5}))
            self.assertEqual(tiny["summary"]["status"], "budget: enum")

    def test_compare_and_tabulate(self):
        items = [(["dev", i], inst(i)) for i in range(3)]
        ctls = [ladder(), C.SeededRandom(1)]
        results = H.compare(KIND, items, ctls, budget())
        self.assertEqual([r["key"] for r in results], [k for _ in ctls for k, _ in items])
        table = H.tabulate(results)
        self.assertEqual([row["controller"] for row in table], [c.ident for c in ctls])
        for row, ctl in zip(table, ctls):
            mine = [r["summary"] for r in results if r["summary"]["controller"] == ctl.ident]
            self.assertEqual(row["instances"], 3)
            self.assertEqual(row["actions"], sum(s["actions"] for s in mine))
            self.assertEqual(row["closed"], sum(1 for s in mine if s["closed"]))
            self.assertEqual(sum(row["readings"].values()), 63)
            self.assertEqual(row["charge"].get("tour", 0), sum(s["charge"].get("tour", 0) for s in mine))
            self.assertEqual(sum(row["statuses"].values()), 3)


if __name__ == "__main__":
    unittest.main()
