"""The harness (card 0021; records of the unified core, card 0003 of Claude SkeinB2): budgets read unknown and never
no, charges stay inside their caps and apart from wall time, the log is append-only and chained, a logged run's
record log replays with the record kind alone (core.replay here, skeinctl/replay.py in a fresh process), every
admitted record is true, the two trivial controllers are sound and reproducible, a lying proposer gains nothing, no
controller or proposer holds an object the run reads again, so what one does to its objects changes no stored record,
history or summary (cards 0023, 0024 and 0026), the held-out split is looked at once through skeinlab.holdout, and a
second problem kind (the table kind of tests/ctl_support) runs through the same harness unchanged."""
import copy
import heapq
import itertools
import json
import operator
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from fractions import Fraction

from skeinlab import tspinst as TI
from skeinlab.holdout import HeldOut, HoldoutError
from skeinlab.holdout import read_log as read_look_log
from skeinlab.util import canonical_json, read_lines, sha256_of_obj, write_text
from tests import ctl_support as S

core = S.core
F = S.module("facts")
R = S.module("readonly")
K = S.module("tsp_check")
T = S.module("tsp_tests")
TK = S.module("tsp_kind")
C = S.module("controllers")
H = S.module("harness")
KIND = TK.TSPKind()
TABLE = S.TableProblem()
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


def tsp_true(instance, st):
    """The statement, counted over every tour on 7 cities by enumeration."""
    cost = B7.costs(B7.vec(instance.c))
    opt = min(cost)
    ins = {B7.eid(*K.parse_edge(a, 7)) for a in st["ctx"]["in"]}
    outs = {B7.eid(*K.parse_edge(a, 7)) for a in st["ctx"]["out"]}
    n = 0
    for w, mk in zip(cost, B7.tm):
        if any(not mk >> q & 1 for q in ins) or any(mk >> q & 1 for q in outs):
            continue
        if ("hi" in st["pred"] and w > st["pred"]["hi"]) or ("opt" in st["pred"] and w - opt > st["pred"]["opt"]):
            continue
        n += 1
    return n <= st["N"] if st["op"] == "<=" else n >= st["N"]


def ladder():
    return C.FixedOrder(**C.COMPLETE)


def replayed(events, kinds=(K.KIND,)):
    """core.replay over the record log of one run's events."""
    return core.replay(H.record_log(events), list(kinds))


def values(facts, rule):
    """h + 1 of the stored records by `rule`: the old claim values."""
    return [facts.statement(i)["pred"]["hi"] + 1 for i in facts.store.ids() if facts.store.record(i)["rule"] == rule]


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

    def test_every_admitted_record_is_true(self):
        # every record the store admitted in small runs, a proposer's or derived, counted over all 360 tours
        count = 0
        for i in range(3):
            instance = inst(i)
            for ctl in (ladder(), C.SeededRandom(i + 1)):
                facts = H.run(KIND, instance, ctl, budget())["facts"]
                for j in facts.store.ids():
                    self.assertTrue(tsp_true(instance, facts.statement(j)), facts.store.record(j))
                    count += 1
        self.assertGreater(count, 200)

    def test_what_a_controller_sees_is_the_history(self):
        instance = inst(0)
        res = H.run(KIND, instance, ladder(), budget())
        public = KIND.describe(instance)
        seen = F.read_history(public, res["history"])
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
                self.assertEqual((h["outcome"], h["records"]), ("unknown", []))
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
        self.assertEqual(tight["summary"]["readings"]["excluded"], 0)        # an unchecked record is no record
        self.assertNotIn("check", full["summary"]["charge"])                 # proposer and checker counted apart
        for h in full["history"]:                                            # XK: one check per marked tour
            if h["test"] == "X3" and h["outcome"] == "yes":
                self.assertEqual(h["check_charge"], {"check": 120})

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
    """A proposer that says every edge excluded, with a made-up witness."""

    def run(self, instance, test, target, facts, meter):
        if test != "JV":
            return TK.TSPKind.run(self, instance, test, target, facts, meter)
        r = next(r for r in range(7) if str(r) not in target.split("-"))
        return T.yes([T.record(facts.scope, [target], [], {"opt": 0}, "<=", 0, "JV", {"r": r})], {})


K4 = [[0 if i == j else 1 for j in range(4)] for i in range(4)]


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
        self.assertTrue(all(h["outcome"] == "unknown" and not h["records"] for h in refused))
        self.assertEqual({h["stop"] for h in refused}, {"refused: test:JV.gain"})
        self.assertLessEqual(s["readings"]["excluded"], honest["summary"]["readings"]["excluded"])

    def test_records_come_only_with_yes(self):
        class Confused(TK.TSPKind):
            def run(self, instance, test, target, facts, meter):
                out = TK.TSPKind.run(self, instance, test, target, facts, meter)
                return dict(out, outcome="no") if out["records"] else out
        with self.assertRaises(ValueError):
            H.run(Confused(), inst(3), ladder(), budget())

    def test_a_proposer_does_not_reach_the_fact_base_from_its_view(self):
        # card 0023, SkeinRev card 0032 N3 (its out/latent32.txt, L2): K4 with unit costs, where every edge lies on
        # some optimal tour and on some other; a buggy NN tries to store excluded(0-1) with no check. The view holds
        # the record texts and the scope only (cards 0024, 0026, 0028): no fact base, store or kind is there to write,
        # and what it writes into its own view is lost with it
        k4 = TI.make_instance(K4, True)
        reached = []

        class Writes(TK.TSPKind):
            def run(self, instance, test, target, facts, meter):
                if test == "NN":
                    false = core.make_record(core.statement(K.NAME, facts.scope, core.context(["0-1"]), {"opt": 0},
                                                            "<=", 0), "test:JV", cert={"r": 2})
                    for name in ("_fb", "store", "kind", "add"):
                        try:
                            getattr(facts, name)
                            reached.append(name)
                        except AttributeError:
                            pass
                    object.__setattr__(facts, "_texts", facts._texts + (core.canon(false),))
                    reached.append(facts.status("0-1"))                          # its own view says so, and only it
                return TK.TSPKind.run(self, instance, test, target, facts, meter)
        order = C.FixedOrder(["NN"], ["JV"], label="nn-then-jv")
        res = H.run(Writes(), k4, order, budget())["summary"]
        honest = H.run(KIND, k4, order, budget())["summary"]                     # control: the same run, honest
        self.assertEqual(reached, ["excluded"])
        self.assertEqual((res["status"], res["atoms"]["0-1"]), ("stopped", "unknown"))
        self.assertEqual(res, honest)


class Script:
    """A controller that takes the given actions in order, then stops."""

    def __init__(self, *actions):
        self.actions, self.ident = actions, {"name": "script", "actions": [list(a) for a in actions], "version": 1}

    def __call__(self, public, history):
        return self.actions[len(history)] if len(history) < len(self.actions) else None


def t1():
    """SkeinRev card 0035's smallest case: a is optimal, b is not."""
    return S.table([(["a"], 0), (["b"], 5)])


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
    keys = ("test", "target", "outcome", "stop", "records", "derived", "evidence", "charge", "check_charge")
    actions = [e for e in H.read_log(path) if e["event"] == "action"]
    return [dict({k: e[k] for k in keys}, seq=n) for n, e in enumerate(actions, 1)]


def store_parts(facts):
    s = facts.store
    return [s._texts, s._stmt, s._by_stmt, s._order, s._inst_text]


class Isolation(unittest.TestCase):
    """Cards 0023 and 0024 (SkeinRev card 0033, F1): no controller or proposer can change a stored record, and one
    that edits its own objects changes nothing stored. Card 0026 (SkeinRev card 0037, F1): nor the history, the
    summary or the log, by any write, because the run reads again no object that they hold. The instance is K4 with
    unit costs (every tour costs 4, so every edge lies on an optimal tour and no exclusion is true), or SkeinRev card
    0035's t1()."""

    def test_the_run_reads_no_object_that_a_controller_or_a_proposer_holds(self):
        # by identity, so for every way of writing at once, over all the run returns (the public description and the
        # budget are not in it: the next three tests and the instance's test hold those to what happens). One subtest
        # per crossing. A proposer's records are plain values (a read-only record is no value of SPEC 3.1: A1 refuses
        # it, W.value), its evidence a read-only record
        given = {}

        class Holds(Script):
            def __init__(self):
                Script.__init__(self, *T1_ACTIONS)
                self.ident = R.read_only({"name": "holds", "tags": ["t"]})
                given["ident"] = self.ident

            def __call__(self, public, history):
                action = Script.__call__(self, public, history)
                given["history"] = history
                if action is None or action[0] != "BEST":
                    return action
                target = R.read_only([["any"]])                                 # BEST ignores its target
                given.setdefault("action", []).append(target)
                return action[0], target

        class Lends(S.TableProblem):
            def run(self, inst, test, target, facts, meter):
                out = S.TableProblem.run(self, inst, test, target, facts, meter)
                evidence = R.read_only({"trail": ["first"]})
                given.setdefault("target", []).append(target)
                given.setdefault("shown records", []).extend(facts.records())
                given.setdefault("returned records", []).extend(out["records"])
                given.setdefault("evidence", []).append(evidence)
                return dict(out, evidence=evidence)
        log = H.Log()
        res = H.run(Lends(), t1(), Holds(), EXPLICIT_BUDGET, log=log, certificates="full")
        self.assertEqual(res["summary"]["atoms"], {"a": "unknown", "b": "excluded"})
        held = [res["history"], res["summary"], log.events] + store_parts(res["facts"])
        self.assertEqual(sorted(given), ["action", "evidence", "history", "ident", "returned records", "shown records",
                                         "target"])
        mine = {id(y): y for y in parts(held)}
        for part, objects in given.items():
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
                    action = (action[0], R.read_only([["any"]]))
                    self.gave.append(action[1])
                return action
        k4 = TI.make_instance(K4, True)
        four = (("NN", None), ("TREE0", "0-1"), ("TREE0", "2-3"), ("JV", "0-1"))
        for kind, inst, caps, actions, rk in ((KIND, k4, budget(), four, K.KIND),
                                              (TABLE, t1(), EXPLICIT_BUDGET, T1_ACTIONS, S.TABLE_KIND)):
            runs = []
            for on in (False, True):
                log = H.Log()
                res = H.run(kind, inst, Empties(on, *actions), caps, log=log, certificates="full")
                self.assertEqual(res["summary"]["digest"], sha256_of_obj(res["history"]))
                self.assertTrue(replayed(log.events, [rk])["ok"])
                facts = res["facts"]
                runs.append((res["summary"], res["history"], [facts.store.text(i) for i in facts.store.ids()],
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
        self.assertTrue(replayed(log.events)["ok"])

    def test_a_controller_that_counts_its_budget_down_leaves_the_runs_budget(self):
        # a policy that plans inside its budget is built with the budget the run gets; here it counts down in it, a
        # plain budget or a read-only one (SkeinRev card 0039, N4)
        for caps in (copy.deepcopy(EXPLICIT_BUDGET), R.read_only(EXPLICIT_BUDGET)):
            s = H.run(TABLE, t1(), CountsDown(caps, *T1_ACTIONS), caps)["summary"]
            self.assertEqual((s["status"], s["actions"]), ("stopped", 3))
            self.assertEqual((caps["max_actions"], caps["per_run"]), (0, {"enum": 0}))     # it did count down

    def test_every_run_of_a_comparison_has_the_budget_of_the_call(self):
        # SkeinRev card 0039, N1: run copied the budget, but compare handed the caller's own to the next run, so the
        # controller after the one that counts down ended at once, with nothing read
        items = [("k" + str(i), S.table([(["a"], 0), (["b"], 5 + i)])) for i in range(2)]
        plain = Script(*T1_ACTIONS)
        alone = H.compare(TABLE, items, [plain], EXPLICIT_BUDGET)
        self.assertEqual([r["summary"]["readings"]["excluded"] for r in alone], [1, 1])
        for caps in (copy.deepcopy(EXPLICIT_BUDGET), R.read_only(EXPLICIT_BUDGET)):
            both = H.compare(TABLE, items, [CountsDown(caps, *T1_ACTIONS), plain], caps)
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
            both = H.compare(TABLE, given, order, EXPLICIT_BUDGET)
            self.assertEqual([r["key"] for r in both], ["k0", "k1", "k0", "k1"])
            self.assertEqual(both[2:], alone)

    def test_a_controller_cannot_write_its_inputs(self):
        # SkeinRev's logs/mut33.txt: NN, then TREE0 on an edge e off NN's tour (Cnt[e+ ; hi = 3] <= 0), then the
        # controller writes 99 into that record's bound in its history and asks for one more action. It also drops e
        # from its public description (which once dropped e from the run's summary) and edits the observation and its
        # record list. Each write must raise TypeError: "catches" records them and goes on, "raises" lets the first one
        # stop the run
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
                    tour = history[0]["records"][0]["stmt"]["ctx"]["in"]
                    self.e = next(a for a in public["atoms"] if a not in tour)
                    return "TREE0", self.e
                if len(history) == 2:
                    th = history[1]["records"][0]
                    if self.mode == "raises":
                        th["stmt"]["pred"]["hi"] = 99
                    if self.mode == "catches":
                        self.attempt("record", lambda: operator.setitem(th["stmt"]["pred"], "hi", 99))
                        self.attempt("public", lambda: public["atoms"].remove(self.e))
                        self.attempt("observation", lambda: operator.setitem(history[1], "stop", "edited"))
                        self.attempt("record list", lambda: history[1]["records"].append(th))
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
            self.assertEqual(values(res["facts"], "test:ONETREE"), [4])
            digests[mode] = s["digest"]
            self.assertTrue(replayed(log.events)["ok"])                             # the full log replays
        self.assertEqual(ctl.refused, ["record", "public", "observation", "record list"])
        self.assertEqual(digests["catches"], digests["reads"])                     # the same run, as recorded

    def test_a_proposer_cannot_write_through_its_view(self):
        # card 0024, after card 0028: at its first JV, a proposer tries every write a slip could make through what it
        # is given. A record it reads is a fresh parse (writing it changes nothing later); the view has no fact base,
        # store, certificate map or other attribute to reach, and takes no new one. "catches" records each refusal and
        # goes on; "raises" lets the first stop the run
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
                    th = next(r for r in facts.records() if r["rule"] == "test:ONETREE")
                    if self.mode == "raises":
                        facts.store
                    self.attempt("record", lambda: operator.setitem(th["stmt"]["pred"], "hi", 99))
                    self.attempt("store", lambda: facts.store)
                    self.attempt("fact base", lambda: facts._fb)
                    self.attempt("new attribute", lambda: setattr(facts, "claims", {}))
                    self.attempt("scope", lambda: setattr(facts, "scope", "tsp:x"))
                    self.attempt("records again", lambda: facts.records()[0]["stmt"]["ctx"]["in"].append("0-1"))
                return TK.TSPKind.run(self, instance, test, target, facts, meter)
        inst = TI.make_instance(K4, True)
        order = C.FixedOrder(["NN"], ["TREE0", "JV"], label="tree0-then-jv")
        with self.assertRaises(AttributeError):
            H.run(Pokes("raises"), inst, order, budget())
        kinds = {mode: Pokes(mode) for mode in ("reads", "catches")}
        runs = {mode: H.run(kinds[mode], inst, order, budget()) for mode in kinds}
        self.assertEqual(runs["catches"]["summary"]["digest"], runs["reads"]["summary"]["digest"])
        self.assertTrue(set(values(runs["catches"]["facts"], "test:ONETREE")) == {4})
        self.assertEqual(runs["catches"]["summary"]["readings"], {"excluded": 0, "witnessed": 0, "unknown": 6})
        self.assertEqual(kinds["catches"].refused, [("store", "AttributeError"), ("fact base", "AttributeError"),
                                                    ("new attribute", "AttributeError"), ("scope", "AttributeError")])

    def test_a_proposer_that_edits_a_record_it_returned_changes_nothing_stored(self):
        # a buggy TREE0 keeps the record it returned and, at the next action, writes 99 into its bound; were the
        # record stored as that object, close() would derive excluded(e). A1 admits a fresh parse of its text
        # (and it writes into the evidence it returned, which the history kept, so the digest drifted from the log)
        class Keeps(TK.TSPKind):
            kept, notes = [], []

            def run(self, instance, test, target, facts, meter):
                for rec in self.kept:
                    rec["stmt"]["pred"]["hi"] = 99
                for ev in self.notes:
                    ev["edited"] = "later"
                    ev["trail"].append("later")                         # inside it too (SkeinRev card 0035, T1)
                out = TK.TSPKind.run(self, instance, test, target, facts, meter)
                if test == "TREE0":
                    out = dict(out, evidence=dict(out["evidence"], trail=["first"]))
                    self.kept.extend(out["records"])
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
        self.assertTrue(Keeps.kept and all(r["stmt"]["pred"]["hi"] == 99 for r in Keeps.kept))  # the edits happened
        self.assertTrue(Keeps.notes and all(ev["edited"] == ev["trail"][-1] == "later" for ev in Keeps.notes))
        self.assertEqual(s["readings"], {"excluded": 0, "witnessed": 0, "unknown": 6})
        self.assertTrue(set(values(res["facts"], "test:ONETREE")) == {4})
        self.assertEqual([canonical_json(h["evidence"]) for h in res["history"]],
                         [canonical_json(e["evidence"]) for e in logged])

    def test_a_proposer_that_edits_inside_a_record_it_returned_changes_nothing_stored(self):
        # SkeinRev card 0035 T1 (its M2): solutions ({a}, 0) and ({b}, 5), actions BEST, THROUGH b, BEST. The proposer
        # keeps the record Cnt[b+ ; hi = 4] <= 0 it returned and, at its next call, writes a inside its context. Had the
        # store kept the proposer's list, it would hold Cnt[a+ ; hi = 4] <= 0, and close() could derive excluded(a),
        # although a is optimal
        class KeepsInside(S.TableProblem):
            kept = []

            def run(self, inst, test, target, facts, meter):
                for rec in self.kept:
                    rec["stmt"]["ctx"]["in"][0] = "a"
                out = S.TableProblem.run(self, inst, test, target, facts, meter)
                if test == "THROUGH":
                    self.kept.extend(out["records"])
                return out
        res = H.run(KeepsInside(), t1(), Script(*T1_ACTIONS), EXPLICIT_BUDGET)
        honest = H.run(TABLE, t1(), Script(*T1_ACTIONS), EXPLICIT_BUDGET)
        self.assertEqual([r["stmt"]["ctx"]["in"] for r in KeepsInside.kept], [["a"]])      # the edit happened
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
                self.t, self.ident = R.read_only([]), {"name": "edits", "version": 1}

            def __call__(self, public, history):
                if history:
                    list.append(self.t, "later")
                    self.ident["name"] = "renamed"
                return (["BEST"], self.t) if len(history) < 2 else None

        class Touches(S.TableProblem):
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
                return S.TableProblem.run(self, inst, name, target, facts, meter)
        ctl = Edits()
        d = tempfile.mkdtemp(prefix="skeinlab-ctl-")
        try:
            path = os.path.join(d, "log.jsonl")
            res = H.run(Touches(), t1(), ctl, EXPLICIT_BUDGET, log=H.Log(path))
            events, logged = H.read_log(path), logged_history(path)
        finally:
            shutil.rmtree(d)
        self.assertEqual(Touches.refused, ["BEST", "BEST"])
        self.assertEqual([h["target"] for h in res["history"]], [[], ["meanwhile", "later"]])
        self.assertEqual([h["test"] for h in res["history"]], [["BEST"], ["BEST"]])
        self.assertEqual(res["summary"]["digest"], sha256_of_obj(logged))
        self.assertEqual((events[0]["controller"], events[-1]["controller"]), ({"name": "edits", "version": 1},) * 2)

    def test_a_write_to_the_view_changes_nothing_stored(self):
        # SkeinRev card 0035 P6 and card 0037 F2 (its P5, P6, P8 to P10): actions BEST, THROUGH b, BEST. At its third
        # call the proposer writes into its view: by heapq on a record it was shown, by a base-class call, or by
        # replacing the view's texts with a false record's (excluded(a), although ({a}, 0) is optimal) or with none.
        # Before card 0028 a write behind the view (under _fb) could reach the copy the views read, and the run had to
        # find it; now the view leads nowhere (test_a_proposer_cannot_write_through_its_view), so each run is the honest
        # one. A write undone within the call likewise
        def false_text(view):
            return core.canon(S.record(S.stmt(view.scope, ["a"], (), {"opt": 0}, "<=", 0)))
        writes = {
            "a shown record, by heapq": lambda v: heapq.heapreplace(v.records()[0]["stmt"]["ctx"]["in"], "b"),
            "a shown record, by a base-class call": lambda v: dict.__setitem__(v.records()[0]["stmt"], "N", 9),
            "the texts, replaced by a false record": lambda v: object.__setattr__(v, "_texts", (false_text(v),)),
            "the texts, emptied": lambda v: object.__setattr__(v, "_texts", ()),
            "the texts, a false record added": lambda v: object.__setattr__(v, "_texts", v._texts + (false_text(v),))}

        class Writes(S.TableProblem):
            write, seen = None, []

            def run(self, inst, test, target, facts, meter):
                if test == "BEST" and facts.records() and self.write is not None:
                    self.write(facts)
                    self.seen.append(facts.status("a"))
                return S.TableProblem.run(self, inst, test, target, facts, meter)
        honest = H.run(TABLE, t1(), Script(*T1_ACTIONS), EXPLICIT_BUDGET)["summary"]   # control
        self.assertEqual(honest["atoms"], {"a": "unknown", "b": "excluded"})
        for name, write in writes.items():
            kind, log = Writes(), H.Log()
            kind.write = write
            with self.subTest(write=name):
                s = H.run(kind, t1(), Script(*T1_ACTIONS), EXPLICIT_BUDGET, log=log)["summary"]
                self.assertEqual(s, honest)
                self.assertEqual([e["event"] for e in log.events], ["start", "action", "action", "action", "end"])
        self.assertEqual(Writes.seen, ["unknown", "unknown", "excluded", "unknown", "excluded"])   # its own view only

    def test_a_proposer_does_not_reach_the_checker_through_the_view(self):
        # card 0028, section 4: the copy behind the view held the run's own kind, so a proposer could replace its check
        # and have any record accepted. Now the view holds texts and the scope only. K4 with unit costs: every edge lies
        # on an optimal tour, so excluded(0-1) is false
        class Swaps(TK.TSPKind):
            seen = []

            def run(self, instance, test, target, facts, meter):
                Swaps.seen.append([(s, type(getattr(facts, s)).__name__) for s in type(facts).__slots__])
                Swaps.seen.append((hasattr(facts, "__dict__"), all(type(t) is str for t in facts._texts)))
                for name in ("_fb", "kind", "store", "_store", "checker"):
                    try:
                        getattr(facts, name).check = lambda *args: ["ok", 0, 0]
                    except AttributeError:                   # nothing there; the false record is made all the same
                        pass
                return T.yes([T.record(facts.scope, [target], [], {"opt": 0}, "<=", 0, "JV", {"r": 2})], {})
        s = H.run(Swaps(), TI.make_instance(K4, True), Script(("JV", "0-1")), budget())["summary"]
        self.assertEqual((s["atoms"]["0-1"], s["refused"]), ("unknown", 1))
        self.assertEqual(Swaps.seen, [[("_scope", "str"), ("_texts", "tuple")], (False, True)])

    def test_a_certificate_is_checked_as_the_log_shows_it(self):
        # SkeinRev card 0041, section 3: a certificate that answers differently from one reading to the next. On these
        # four cities the tour 0-1-2-3 costs 4 and every other tour 6. The certificate names it while the checker reads
        # the cost, and 0-2-1-3 while it reads the edges, so Cnt[edges of 0-2-1-3 ; hi = 4] >= 1 entered; ROOT proves
        # Cnt[root ; hi = 3] <= 0, and 0-2 then read witnessed, although no optimal tour uses it. Card 0029, then A1 of
        # SPEC 3.4: a record is admitted from its canonical text, and a certificate that is no value of SPEC 3.1 (an
        # object of a subclass, a Fraction, a float, one that holds itself) has none: it is refused, W.value or
        # A.malformed, read by [] not even once, and does not stop the run
        class TwoTours(dict):
            reads = 0

            def __getitem__(self, key):
                if key == "tour":
                    self.reads += 1
                    return [0, 1, 2, 3] if self.reads == 1 else [0, 2, 1, 3]
                return dict.__getitem__(self, key)

        class Gives(TK.TSPKind):
            certificate, edges, id_cert = None, ["0-2", "0-3", "1-2", "1-3"], {"tour": [0, 2, 1, 3]}

            def run(self, instance, test, target, facts, meter):
                if test != "NN":
                    return TK.TSPKind.run(self, instance, test, target, facts, meter)
                st = core.statement(K.NAME, facts.scope, core.context(self.edges), {"hi": 4}, ">=", 1)
                body = {"stmt": st, "rule": "test:TOUR", "params": {}, "inputs": [], "cert": self.id_cert}
                self.given = dict(body, id=core.record_id(body), cert=self.certificate)
                return T.yes([self.given], {})
        ring = TI.make_instance([[0, 1, 2, 1], [1, 0, 1, 2], [2, 1, 0, 1], [1, 2, 1, 0]], True)
        inside = {}
        inside["tour"] = inside
        two = TwoTours(tour=[0, 1, 2, 3])
        for certificate, why in ((two, "W.value"), ({"tour": Fraction(1)}, "W.value"),
                                 ({"tour": json.loads("0.5")}, "W.value"), (inside, "A.malformed")):
            kind = Gives()
            kind.certificate = certificate
            with self.subTest(certificate=type(certificate).__name__ + " " + why):
                res = H.run(kind, ring, Script(("NN", None), ("ROOT", None)), budget())
                s = res["summary"]
                self.assertEqual(res["history"][0]["stop"], "refused: " + why)
                self.assertEqual((s["upper"], s["lower"], s["refused"], s["readings"]["unknown"]), (None, "4", 1, 6))
        self.assertEqual(two.reads, 0)
        # control: a plain certificate is checked as the log shows it. The tour 0-2-1-3 costs 6, so its record with
        # hi = 4 is refused by its cost; 0-1-2-3 with its own edges enters, and the logged text is the record given
        kind, log = Gives(), H.Log()
        kind.certificate = {"tour": [0, 2, 1, 3]}
        res = H.run(kind, ring, Script(("NN", None)), budget(), log=log, certificates="full")
        self.assertEqual(res["history"][0]["stop"], "refused: test:TOUR.cost")
        kind, log = Gives(), H.Log()
        kind.certificate, kind.edges = {"tour": [0, 1, 2, 3]}, ["0-1", "0-3", "1-2", "2-3"]
        kind.id_cert = kind.certificate
        res = H.run(kind, ring, Script(("NN", None), ("ROOT", None)), budget(), log=log, certificates="full")
        body = {k: v for k, v in kind.given.items() if k != "id"}
        given = dict(body, id=core.record_id(body))
        texts = [e["texts"] for e in log.events if e["event"] == "action"]
        self.assertEqual(texts[0][0], core.canon(given))
        self.assertTrue(replayed(log.events)["ok"])
        self.assertEqual((res["summary"]["upper"], res["summary"]["lower"], res["summary"]["closed"]), ("4", "4", True))

    def test_a_stored_record_that_does_not_match_its_id_is_found_at_the_end(self):
        # Claude A's option (4) on SkeinRev card 0035, 4.3. No proposer reaches the store (cards 0026, 0028), so this
        # stands for a fault in trusted code: the test takes hold of the fact base as run makes it, and rewrites the
        # stored text of a record under its id, keeping its statement (so the readings and close() see nothing): its
        # text no longer hashes to its id, and Store.verify at the end of the run finds it
        made = []

        class Caught(F.FactBase):
            def __init__(self, kind, inst, cache=None):
                F.FactBase.__init__(self, kind, inst, cache)
                made.append(self)
        for rule in ("test:TRUE", "OPTSUB"):                     # through enters by its test, excluded by a rule
            class Faulty(S.TableProblem):
                def run(self, inst, test, target, facts, meter):
                    store = made[-1].store
                    for i in (store.ids() if test == "BEST" else []):
                        rec = store.record(i)
                        if rec["rule"] == rule:
                            store._texts[i] = core.canon(dict(rec, rule="WEAKEN" if rule != "WEAKEN" else "SUM"))
                    return S.TableProblem.run(self, inst, test, target, facts, meter)
            log, real = H.Log(), H.FactBase
            H.FactBase = Caught
            try:
                with self.subTest(rule=rule):
                    with self.assertRaises(ValueError) as said:
                        H.run(Faulty(), t1(), Script(*T1_ACTIONS), EXPLICIT_BUDGET, log=log)
                    self.assertIn("a stored record was changed in place or replaced", str(said.exception))
                    self.assertEqual([e["event"] for e in log.events], ["start", "action", "action", "action"])
            finally:
                H.FactBase = real
        self.assertEqual(len(made), 2)

    def test_an_instance_that_a_proposer_changes_stops_the_run(self):
        # SkeinRev card 0037 N7 (its P16): this kind's instance holds a list, against facts.ProblemKind. A proposer
        # that drops the solution ({a}, 0) once made the checker accept lower(5), although the optimum is 0; now the
        # store reads the instance it registered at the start (its canonical text), so the record is refused, and the
        # run still stops at its end. And a kind that describes an instance once and keeps the record: a proposer that
        # empties it would empty the summary, did the run not read its own copy of the description
        class Drops(S.TableProblem):
            def run(self, inst, test, target, facts, meter):
                del inst["sols"][0]
                return S.TableProblem.run(self, inst, test, target, facts, meter)

        class Describes(S.TableProblem):
            kept = None

            def describe(self, inst):
                if self.kept is None:
                    self.kept = R.read_only(S.TableProblem.describe(self, inst))
                return self.kept

            def run(self, inst, test, target, facts, meter):
                list.clear(self.kept["atoms"])
                return S.TableProblem.run(self, inst, test, target, facts, meter)
        for kind, line in ((Drops(), ("refused: test:TRUE.interval", [])), (Describes(), (None, [0]))):
            log = H.Log()
            with self.subTest(kind=type(kind).__name__):
                with self.assertRaises(ValueError) as said:
                    H.run(kind, t1(), Script(("FLOOR", None)), EXPLICIT_BUDGET, log=log)
                self.assertIn("the instance changed during the run", str(said.exception))
                self.assertEqual([(e["event"], e.get("stop"), [x["stmt"]["pred"]["hi"] + 1 for x in e.get("records", [])])
                                  for e in log.events], [("start", None, []), ("action",) + line])


REPLAY = os.path.join(S.FOLDER, "replay.py")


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

    def test_a_logged_run_replays_with_the_record_kind_alone(self):
        # SPEC 9.2, 9.3: the record log (header, instance line, every record text in the order of admission) is
        # admitted again into an empty store, with no proposer
        instance = inst(4)
        res = H.run(KIND, instance, ladder(), budget(), log=H.Log(self.path), certificates="full")
        events = H.read_log(self.path)
        lines = H.record_log(events)
        facts = res["facts"]
        self.assertEqual(lines[1], facts.store.instance_line(facts.scope))
        self.assertEqual(lines[2:], [facts.store.text(i) for i in facts.store.ids()])

        def boom(*args, **kw):
            raise AssertionError("replay ran a proposer")
        real = TK.TSPKind.run
        try:
            TK.TSPKind.run = boom
            got = core.replay(lines, [K.KIND])
        finally:
            TK.TSPKind.run = real
        self.assertTrue(got["ok"], got)
        r, s = got["store"].readings(facts.scope), res["summary"]
        self.assertEqual(got["store"].ids(), facts.store.ids())
        self.assertEqual({a: r.status(a) for a in s["atoms"]}, s["atoms"])         # the summary's readings
        self.assertEqual((str(r.upper[0]), str(r.lower[0]), r.closed), (s["upper"], s["lower"], s["closed"]))
        recs = [core.parse(t) for t in lines[2:]]

        def first(test):
            return next(k for k, x in enumerate(recs) if test(x))
        jv = first(lambda x: x["rule"] in ("test:JV", "test:MAX3"))
        sec = first(lambda x: x["rule"] == "test:SUBTOUR" and x["stmt"]["ctx"]["in"])
        derived = first(lambda x: x["rule"] in ("OPTSUB", "SUM") and x["stmt"]["ctx"]["in"])
        other = TI.make_instance(S.hash_matrix(7, 1, 20, "harness", 5), True)
        for change, at, label in (("certificate", jv, recs[jv]["rule"] + ".witness"),
                                  ("value", sec, "test:SUBTOUR.bound"), ("derived", derived, None),
                                  ("instance", -1, "S.scope")):
            bad = list(lines)
            if change == "certificate":                                 # an end of the edge is no witness
                x = recs[jv]
                bad[jv + 2] = core.canon(core.make_record(x["stmt"], x["rule"], x["params"], x["inputs"],
                                                          {"r": int(x["stmt"]["ctx"]["in"][0].split("-")[0])}))
            elif change == "value":
                x = recs[sec]
                st = dict(x["stmt"], pred={"hi": x["stmt"]["pred"]["hi"] + 1})
                bad[sec + 2] = core.canon(core.make_record(st, x["rule"], x["params"], x["inputs"], x["cert"]))
            elif change == "derived":
                x = recs[derived]
                e = x["stmt"]["ctx"]["in"][0]
                ctx = dict(x["stmt"]["ctx"], **{"in": sorted(set(x["stmt"]["ctx"]["in"]) - {e} | {"0-1" if e != "0-1"
                                                                                                  else "0-2"})})
                st = dict(x["stmt"], ctx=ctx)
                bad[derived + 2] = core.canon(core.make_record(st, x["rule"], x["params"], x["inputs"], x["cert"]))
            else:
                ofb = F.FactBase(KIND, other)
                bad[1] = ofb.store.instance_line(ofb.scope)
                at = 0
            with self.subTest(change=change):
                got = core.replay(bad, [K.KIND])
                self.assertFalse(got["ok"])
                self.assertEqual(got["line"], at + 3 if change != "instance" else 3)
                if label is not None:
                    self.assertEqual(got["label"], label)
                else:
                    self.assertTrue(got["label"].startswith(x["rule"] + "."), got["label"])
        with self.assertRaises(H.LogError):                             # a run cut before its end line
            H.record_log(events[:-1])
        digest_only = H.Log()
        H.run(KIND, instance, ladder(), budget(), log=digest_only)
        with self.assertRaises(H.LogError):                             # logged without its records
            H.record_log(digest_only.events)
        self.assertTrue(all("texts" not in e for e in digest_only.events if e["event"] == "action"))
        ids = lambda evs: [[x["id"] for x in e["records"] + e["derived"]] for e in evs if e["event"] == "action"]
        self.assertEqual(ids(digest_only.events), ids(events))          # an id hashes the record, certificate and all

    def small_record_log(self):
        """One small run's record log, written as SPEC 9.2 says (ASCII, every line ending in LF); its records."""
        log = H.Log()
        H.run(KIND, inst(4), C.FixedOrder(["NN", "ROOT"], ["JV", "X3"], label="small"), budget(), log=log,
              certificates="full")
        lines = H.record_log(log.events)
        return lines, [core.parse(t) for t in lines[2:]]

    def write_log(self, name, lines):
        path = os.path.join(self.dir, name)
        with open(path, "wb") as f:
            f.write(("\n".join(lines) + "\n").encode("ascii"))
        return path

    def replay_py(self, path, cwd, prefix=os.path.join(REPLAY, "no-bytecode-cache"), script=REPLAY):
        """(exit status, the JSON lines printed) of replay.py on one log, in a fresh process."""
        out = subprocess.run([sys.executable, "-I", "-X", "pycache_prefix=" + prefix, script, path], cwd=cwd,
                             capture_output=True, timeout=300)
        return out.returncode, [json.loads(x) for x in out.stdout.decode("ascii").splitlines()]

    def test_a_record_log_replays_in_a_fresh_process(self):
        # SPEC 9.3: skeinctl/replay.py, started as it requires, replays one small run's record log (exit 0) and refuses
        # the same log with one bound raised (exit 1). Started from a folder outside the repository (see the next test)
        lines, recs = self.small_record_log()
        k = next(k for k, x in enumerate(recs) if x["rule"] == "test:SUBTOUR")
        st = dict(recs[k]["stmt"], pred={"hi": recs[k]["stmt"]["pred"]["hi"] + 1})
        bad = list(lines)
        bad[k + 2] = core.canon(core.make_record(st, recs[k]["rule"], recs[k]["params"], recs[k]["inputs"], recs[k]["cert"]))
        rows = []
        for name, text in (("good.log", lines), ("bad.log", bad)):
            status, printed = self.replay_py(self.write_log(name, text), cwd=self.dir)
            self.assertIn("ok", printed[-1], printed[-1])
            rows.append((status, printed[-1]))
            self.assertEqual(sorted(printed[0]["ran"]), ["skeinctl/core.py", "skeinctl/tsp_check.py", "skeinlab/tspcheck.py"])
        (good_status, good), (bad_status, wrong) = rows
        self.assertEqual((good_status, good["ok"], good["records"], good["code_matches"]), (0, True, len(recs), True))
        self.assertEqual((bad_status, wrong["ok"], wrong["line"], wrong["label"]),
                         (1, False, k + 3, "test:SUBTOUR.bound"))

    def test_replay_runs_as_its_docstring_says_from_the_repository_root(self):
        # replay.py's docstring: python -I -X pycache_prefix=skeinctl/replay.py/no-bytecode-cache skeinctl/replay.py LOG,
        # from the repository root. A replay.py that read the spec origins "built-in" and "frozen" of the standard
        # modules as paths relative to the working folder refused there (exit 2); found by this test, fixed
        lines, recs = self.small_record_log()
        status, printed = self.replay_py(self.write_log("good.log", lines), cwd=S.ROOT,
                                         prefix="skeinctl/replay.py/no-bytecode-cache", script="skeinctl/replay.py")
        self.assertEqual((status, printed[-1].get("ok"), printed[-1].get("records")), (0, True, len(recs)), printed[-1])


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
        caps, log = R.read_only(budget()), H.Log(self.run_log)          # a read-only budget is copied too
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

    def test_the_table_kind_runs_and_reads_true(self):
        # an atom of some solution and of no optimal one reads excluded (THROUGH, then D1), one of no solution unknown
        # (THROUGH answers no). BEST states the least solution with every other atom out; D5's OPTSUB carries the count
        # from that context to a+, so the atoms of the stated solution read witnessed, as with the explicit kind before
        ctl = C.FixedOrder(["BEST", "FLOOR"], ["THROUGH"], label="table-order")
        caps = {"per_action": {"enum": 100}, "per_run": {"enum": 10 ** 4}, "check_per_action": {"check": 10},
                "max_actions": 50}
        for i in range(20):
            sols = [([a for k, a in enumerate("abcd") if (i + j + k * j) % 3 == 0], 1 + (i * j) % 5) for j in range(1, 6)]
            instance = S.table(sols, "abcd")
            log = H.Log()
            res = H.run(TABLE, instance, ctl, caps, log=log, certificates="full")
            s = res["summary"]
            opt = min(v for _, v in sols)
            best = [set(a) for a, v in sols if v == opt]
            stated = min((v, sorted(a)) for a, v in sols)[1]
            self.assertTrue(s["closed"])
            self.assertEqual((Fraction(s["upper"]), Fraction(s["lower"])), (opt, opt))
            for atom, reading in s["atoms"].items():
                in_some, in_best = any(atom in a for a, _ in sols), any(atom in a for a in best)
                want = ("witnessed" if atom in stated else
                        "excluded" if in_some and not in_best else "unknown")
                self.assertEqual(reading, want, (i, atom))
            inst_ = S.table_decode(instance)
            self.assertTrue(all(S.table_true(inst_, res["facts"].statement(j)) for j in res["facts"].store.ids()))
            self.assertTrue(replayed(log.events, [S.TABLE_KIND])["ok"])
            tiny = H.run(TABLE, instance, ctl, dict(caps, per_run={"enum": 5}))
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
        uncached = [H.run(KIND, i, ladder(), budget(), cache=False)["summary"] for _, i in items]
        self.assertEqual([r["summary"] for r in results[:3]], uncached)            # SPEC 9.4: the cache changes nothing


if __name__ == "__main__":
    unittest.main()
