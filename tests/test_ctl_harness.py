"""The harness (card 0021): budgets read unknown and never no, charges stay inside their caps and apart from wall
time, the log is append-only and chained, a logged run replays with the checker alone, the two trivial
controllers are sound and reproducible, a lying proposer gains nothing, a controller or proposer that writes what
it holds changes no checked claim (card 0023), the held-out split is looked at once
through skeinlab.holdout, and a second problem kind runs through the same harness unchanged."""
import copy
import itertools
import os
import shutil
import tempfile
import unittest
from fractions import Fraction

from skeinlab import tspinst as TI
from skeinlab.holdout import HeldOut, HoldoutError
from skeinlab.holdout import read_log as read_look_log
from skeinlab.util import append_text, canonical_json, read_lines, write_text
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
        # some optimal tour and on some other; a buggy NN stores excluded(0-1) with no certificate
        k4 = TI.make_instance([[0, 1, 1, 1], [1, 0, 1, 1], [1, 1, 0, 1], [1, 1, 1, 0]], True)

        class Writes(TK.TSPKind):
            def run(self, instance, test, target, facts, meter):
                if test == "NN":
                    facts._store(core.make_claim(facts.scope, "excluded", ["0-1"]), {"by": "bug"}, "label")
                return TK.TSPKind.run(self, instance, test, target, facts, meter)
        order = C.FixedOrder(["NN"], [], label="nn-only")
        with self.assertRaises(ValueError) as said:
            H.run(Writes(), k4, order, budget())
        self.assertIn("wrote the fact base", str(said.exception))
        honest = H.run(KIND, k4, order, budget())["summary"]                     # control: the same run, honest
        self.assertEqual((honest["status"], honest["atoms"]["0-1"]), ("stopped", "unknown"))


K4 = [[0 if i == j else 1 for j in range(4)] for i in range(4)]


class Isolation(unittest.TestCase):
    """Card 0023 (SkeinRev card 0033, F1): nothing a controller or a proposer still holds is a checked claim. The
    instance is K4 with unit costs: every tour costs 4, so every edge lies on an optimal tour and no exclusion is
    true."""

    def test_a_controller_that_writes_its_inputs_changes_nothing_checked(self):
        # SkeinRev's logs/mut33.txt: NN, then TREE0 on an edge e off NN's tour (through(e, 4)), then the controller
        # writes 5 into that claim's value in its history and asks for one more action; before the fix close()
        # derived excluded(e). It also drops e from its public description, which before the fix dropped e from
        # the run's summary
        class Writer:
            def __init__(self, write):
                self.write, self.e = write, None
                self.ident = {"name": "writer" if write else "reader", "version": 1}

            def __call__(self, public, history):
                if len(history) == 0:
                    return "NN", None
                if len(history) == 1:
                    tour = history[0]["claims"][0]["atoms"]
                    self.e = next(a for a in public["atoms"] if a not in tour)
                    return "TREE0", self.e
                if len(history) == 2:
                    th = next(c for c in history[1]["claims"] if c["form"] == "through")
                    if self.write:
                        th["value"] = str(int(history[0]["claims"][0]["value"]) + 1)
                        public["atoms"].remove(self.e)
                        self.saw = (th["value"], len(public["atoms"]))
                    return "JV", self.e
                if self.write:
                    th = next(c for c in history[1]["claims"] if c["form"] == "through")
                    self.later = (th["value"], len(public["atoms"]))
                return None
        inst = TI.make_instance(K4, True)
        digests = {}
        for write in (False, True):
            ctl, log = Writer(write), H.Log()
            res = H.run(KIND, inst, ctl, budget(), log=log, certificates="full")
            s = res["summary"]
            self.assertEqual((s["status"], len(s["atoms"]), s["atoms"][ctl.e]), ("stopped", 6, "unknown"), write)
            self.assertEqual([c["value"] for c in res["facts"].of_form("through")], ["4"])
            digests[write] = s["digest"]
            H.replay(KIND, inst, log.events)                                       # the full log replays
        self.assertEqual(digests[True], digests[False])                            # the same run, as recorded
        self.assertEqual((ctl.saw, ctl.later), (("5", 5), ("5", 5)))               # its own copies did change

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
                out = TK.TSPKind.run(self, instance, test, target, facts, meter)
                if test == "TREE0":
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
        self.assertTrue(Keeps.notes and all(ev["edited"] == "later" for ev in Keeps.notes))
        self.assertEqual(s["readings"], {"excluded": 0, "witnessed": 0, "unknown": 6})
        self.assertTrue(all(c["value"] == "4" for c in res["facts"].of_form("through")))
        self.assertEqual([canonical_json(h["evidence"]) for h in res["history"]],
                         [canonical_json(e["evidence"]) for e in logged])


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
