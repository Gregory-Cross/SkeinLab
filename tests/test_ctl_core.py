"""The problem-independent core (card 0021; record core of the unified-core SPEC, card 0003 of Claude SkeinB2):
values and their canonical text, the meter, the rules WEAKEN, OPTSUB and SUM against truth by enumeration on the
table kind (SPEC 4.4: solutions listed outright, so a rule fault cannot hide behind a kind fault), admission of what
is no record, the run layer (facts.FactBase: what enters, the view, the staircase, a contradiction), read-only
records (card 0024), and where the package lives. The labels of SPEC section 11's rows are pinned in
tests/test_ctl_records.py.

Truth of a statement Cnt[Gamma ; p] op N: the number of solutions that satisfy Gamma and p, counted by
ctl_support.table_count, satisfies op N."""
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
F = S.module("facts")
R = S.module("readonly")
TABLE = S.TableProblem()
CHECK = {"check": 10 ** 6}


def hash_table(i, atoms="abc"):
    """3 to 6 solutions over the atoms, values 0..4, by the hash rule (repeats allowed: a table may list one twice)."""
    sols = []
    for j in range(3 + hv(4, "ctl-core", i, "count")):
        sols.append(([a for k, a in enumerate(atoms) if hv(5, "ctl-core", i, j, k) < 2], hv(5, "ctl-core", i, j, "v")))
    return S.table(sols, atoms)


def contexts(atoms):
    """Every context over the atoms: each atom in, out or neither."""
    for sides in itertools.product((None, "in", "out"), repeat=len(atoms)):
        yield core.context([a for a, s in zip(atoms, sides) if s == "in"],
                           [a for a, s in zip(atoms, sides) if s == "out"])


PREDS = [{}, {"hi": 0}, {"hi": 2}, {"hi": 4}, {"opt": 0}, {"opt": 1}, {"hi": 2, "opt": 0}]


class Values(unittest.TestCase):
    def test_canon_is_the_labs_canonical_json_on_values(self):
        for v in (None, 0, -7, 10 ** 30, "", "a \"quoted\" \\ text", [], [1, [2, None]], {},
                  {"b": [1, {"z": "y", "a": None}], "a": "~", " ": 0}):
            self.assertEqual(core.canon(v), canonical_json(v))
            self.assertEqual(core.parse(core.canon(v)), v)
        self.assertNotEqual(core.canon(1), core.canon("1"))
        for bad in (True, json.loads("1.5"), (1,), {1: 2}, "\u00e9", "\n", Fraction(1, 2), {"a": {1}}):
            with self.subTest(value=repr(bad)), self.assertRaises(core.Refusal):
                core.canon(bad)
        with self.assertRaises(ValueError):                                 # a float in a text is no value either
            core.parse("[0.5]")

    def test_ids_hash_the_record_without_its_id(self):
        st = S.stmt("s", ["a"], (), {"hi": 3}, ">=", 1)
        r = S.record(st)
        body = {k: v for k, v in r.items() if k != "id"}
        self.assertEqual(r["id"], "uc1:" + core.sha256(core.canon(body)))
        self.assertEqual(r["id"], core.record_id(body))
        self.assertNotEqual(r["id"], S.record(dict(st, N=2))["id"])
        self.assertEqual(core.statement_text(st), core.canon(st))
        self.assertIsNone(core.statement_text({"N": json.loads("1.5")}))

    def test_rationals_are_written_as_strings(self):
        self.assertEqual(core.qstr(Fraction(-4, 6)), "-2/3")
        self.assertEqual((core.rational("7/2"), core.rational(3), core.rational("-5")),
                         (Fraction(7, 2), Fraction(3), Fraction(-5)))
        for bad in (Fraction(1, 2), "0.5", " 1/2", "1/0", "1/-2", True, None, "1e3"):
            with self.subTest(text=repr(bad)), self.assertRaises((ValueError, ZeroDivisionError)):
                core.rational(bad)

    def test_the_meter(self):
        m = core.Meter({"a": 3})
        m.add("a", 2)
        self.assertEqual(m.left("a"), 1)
        m.add("a")
        with self.assertRaises(core.BudgetHit) as hit:
            m.add("a")
        self.assertEqual(hit.exception.unit, "a")
        self.assertEqual(m.spent["a"], 3)
        for call in (lambda: m.add("b"), lambda: m.left("b")):
            with self.assertRaises(ValueError):                      # no search without a stated bound
                call()


class Rules(unittest.TestCase):
    """Every conclusion WEAKEN, OPTSUB and SUM admit from true inputs is true, by enumeration on table instances;
    each rule admits and refuses many. The inputs are the tight true records (N the exact count) of a pool of
    statements; the conclusions are statements of the same pool with N one below, at and one above the count. The
    tries are chosen by the hash rule, at most LIMIT per rule and instance: the bound of this enumeration."""
    PANEL, LIMIT = 10, 1500

    def pool(self, store, scope, inst):
        out = {}
        for ctx in contexts(["a", "b", "c"]):
            for pred in PREDS:
                for op in ("<=", ">="):
                    st = core.statement(S.TABLE, scope, ctx, pred, op, 0)
                    st["N"] = S.table_count(inst, st)
                    out[core.canon(st)] = store.admit(S.record(st))
        return out

    def candidates(self, scope, inst, ctx, pred):
        for op in ("<=", ">="):
            st = core.statement(S.TABLE, scope, ctx, pred, op, 0)
            n = S.table_count(inst, st)
            for N in (n - 1, n, n + 1):
                if N >= 0:
                    yield dict(st, N=N)

    def test_weaken_optsub_and_sum_admit_only_true_statements(self):
        seen = {r: [0, 0] for r in ("WEAKEN", "OPTSUB", "SUM")}
        ctxs = list(contexts(["a", "b", "c"]))
        for i in range(self.PANEL):
            value = hash_table(i)
            store, (scope,) = S.table_store(value)
            inst = S.table_decode(value)
            pool = self.pool(store, scope, inst)
            ids = list(pool.values())
            self.assertTrue(all(isinstance(x, str) for x in ids))
            stmts = {x: store.statement(x) for x in ids}
            bounds = [x for x in ids if "hi" in stmts[x]["pred"] and (
                (stmts[x]["op"] == ">=" and stmts[x]["N"] >= 1) or
                (stmts[x]["op"] == "<=" and stmts[x]["N"] == 0 and stmts[x]["ctx"] == core.ROOT))]

            def attempt(rule, st, inputs, params=None):
                got = store.admit(S.record(st, rule, inputs, params))
                seen[rule][0 if core.refused(got) else 1] += 1
                if not core.refused(got):
                    self.assertTrue(S.table_true(inst, st), (i, rule, st, [stmts.get(x) for x in inputs]))
            for k in range(self.LIMIT):
                c = ids[hv(len(ids), "ctl-rules", i, k, "c")]
                ctx, pred = ctxs[hv(len(ctxs), "ctl-rules", i, k, "x")], PREDS[hv(len(PREDS), "ctl-rules", i, k, "p")]
                for st in self.candidates(scope, inst, ctx, pred):
                    attempt("WEAKEN", st, [c])
                if bounds:
                    b = bounds[hv(len(bounds), "ctl-rules", i, k, "b")]
                    for st in self.candidates(scope, inst, ctx, pred):
                        attempt("OPTSUB", st, [c, b])
            for k in range(self.LIMIT // 10):
                ctx, pred = ctxs[hv(len(ctxs), "ctl-sum", i, k, "x")], PREDS[hv(len(PREDS), "ctl-sum", i, k, "p")]
                lits = [[["in", "out"][hv(2, "ctl-sum", i, k, j)], "abc"[hv(3, "ctl-sum", i, k, j, "a")]]
                        for j in range(1 + hv(2, "ctl-sum", i, k, "n"))]
                try:
                    kids = core.chain(ctx, {"lits": lits}, {"a", "b", "c"})
                except core.Refusal:
                    continue
                op = ("<=", ">=")[hv(2, "ctl-sum", i, k, "op")]
                inputs = [pool[core.canon(core.statement(S.TABLE, scope, kid, pred, op, 0) | {
                    "N": S.table_count(inst, core.statement(S.TABLE, scope, kid, pred, op, 0))})]
                          for kid in kids if kid is not core.TOP]
                for st in self.candidates(scope, inst, ctx, pred):
                    attempt("SUM", st, inputs, {"cover": "CHAIN", "cp": {"lits": lits}})
        for rule, (no, yes) in seen.items():
            with self.subTest(rule=rule):
                self.assertGreater(yes, 100, seen)
                self.assertGreater(no, 100, seen)


class Admission(unittest.TestCase):
    """What is no record, or no value, is refused with a label, never raised on (SPEC 3.4, A1)."""

    def setUp(self):
        self.store, (self.d,) = S.table_store(S.D)
        self.good = S.record(S.stmt(self.d, (), (), None, ">=", 1))

    def label(self, record):
        got = self.store.admit(record)
        self.assertTrue(core.refused(got), got)
        return got.reason

    def test_a_record_that_is_no_value_is_refused_with_a_label(self):
        inside = ["a"]
        inside.append(inside)                                       # a record that contains itself
        st = self.good["stmt"]
        for bad, label in ((dict(self.good, stmt=dict(st, ctx={"in": inside, "out": []})), "A.malformed"),
                           (dict(self.good, stmt=dict(st, N=json.loads("0.5"))), "W.value"),
                           (dict(self.good, stmt=dict(st, N=Fraction(1))), "W.value"),
                           (dict(self.good, stmt=dict(st, N=True)), "W.value"),
                           (dict(self.good, cert={"a": {"b", "c"}}), "W.value"),
                           (dict(self.good, cert={1: 2}), "W.key"),
                           (dict(self.good, cert={"m": "\u00e9"}), "W.string"),
                           (None, "A.fields"), ([], "A.fields"), ({1: 2}, "W.key"),
                           (dict(self.good, stmt=dict(st, N="five")), "A.id")):
            with self.subTest(record=repr(bad)[:60]):
                self.assertEqual(self.label(bad), label)
        self.assertEqual(len(self.store), 0)
        self.assertIsInstance(self.store.admit(self.good), str)                         # control

    def test_a_record_is_copied_before_it_is_checked(self):
        # card 0026 (SkeinRev card 0037, N6) and SkeinRev card 0039, N4: an object whose items() is not what its keys
        # give, or that is true by [] and malformed as copied, and (P15) a string that equals two strings. A1 admits a
        # fresh parse of the canonical text, and the canonical text of a subclass is refused: W.value
        true, false = self.good, S.record(S.stmt(self.d, (), (), None, ">=", 3))

        class TwoFaced(dict):
            def items(self):
                return false.items()

        class TwoForms(str):
            __hash__ = str.__hash__

            def __eq__(self, other):
                return str.__eq__(self, other) or other == "WEAKEN"
        for bad in (TwoFaced(true), dict(true, rule=TwoForms("test:TRUE")),
                    dict(true, stmt=TwoFaced(true["stmt"]))):
            with self.subTest(record=type(bad).__name__):
                self.assertEqual(self.label(bad), "W.value")
        self.assertEqual(len(self.store), 0)
        self.assertEqual(self.store.admit(dict(true)), true["id"])                     # control

    def test_the_store_hands_out_fresh_parses(self):
        i = self.store.admit(self.good)
        st = self.store.statement(i)
        st["N"] = 99
        self.store.record(i)["stmt"]["N"] = 98
        self.assertEqual(self.store.statement(i)["N"], 1)
        self.assertEqual(self.store.text(i), core.canon(self.good))
        self.assertEqual(self.store.verify(), [])


class Facts(unittest.TestCase):
    """The run layer: a fact base of TableProblem instances."""

    def base(self, value, kind=TABLE):
        facts = F.FactBase(kind, value)
        return facts, facts.scope

    def add(self, facts, st, rule="test:TRUE", cert=None):
        return facts.add(S.record(st, rule, cert=cert), core.Meter(CHECK))

    def test_what_enters_and_what_does_not(self):
        value = S.table([(["a", "b"], 2), (["c"], 3), (["a", "d"], 9)], "abcd")
        facts, s = self.base(value)
        up = S.record(S.stmt(s, ["c"], (), {"hi": 3}, ">=", 1))
        self.assertEqual(facts.add(up, core.Meter(CHECK)), up["id"])
        meter = core.Meter(CHECK)
        self.assertEqual(facts.add(dict(up, cert={"m": 1}), meter), up["id"])           # a statement already stored:
        self.assertEqual(meter.spent, {})                                                # its record, no check
        self.assertEqual(facts.add(dict(up, stmt=dict(up["stmt"], N=2))).reason, "A.id")
        other = S.table([(["c"], 1)], "abcd")
        self.assertEqual(facts.add(S.record(S.stmt(S.TABLE_KIND.scope(other), ["c"], (), {"hi": 3}, ">=", 1))).reason,
                         "S.scope")
        self.assertEqual(self.add(facts, S.stmt(s, ["c"], (), {"hi": 2}, ">=", 1)).reason, "test:TRUE.interval")
        self.assertEqual(len(facts), 1)
        with self.assertRaises(ValueError):                                              # the instance is checked (K0)
            F.FactBase(TABLE, S.table([(["c"], Fraction(1))], "abcd"))

    def test_a_view_holds_texts_and_nothing_that_leads_back(self):
        # cards 0024, 0026, 0028: the view a proposer gets is the records' texts and the scope. A write to what it
        # hands out, or to the view itself, changes no later read of the fact base, and nothing in it leads to the
        # store or a kind (the checker)
        facts, s = self.base(S.D)
        i = self.add(facts, S.stmt(s, (), (), None, ">=", 1))
        view = facts.view()
        self.assertEqual(F.FactView.__slots__, ("_scope", "_texts"))
        self.assertFalse(hasattr(view, "__dict__"))
        self.assertIs(type(view._texts), tuple)
        self.assertTrue(all(type(t) is str for t in view._texts))
        self.assertEqual(view.scope, s)
        recs = view.records()
        recs[0]["stmt"]["N"] = 99
        self.assertEqual(view.records()[0]["stmt"]["N"], 1)
        object.__setattr__(view, "_texts", (core.canon(S.record(S.stmt(s, ["a"], (), {"opt": 0}, "<=", 0))),))
        self.assertEqual(facts.status("a"), "unknown")                                   # the base did not move
        self.assertEqual(facts.store.ids(), [i])
        self.assertEqual(facts.view().records()[0]["stmt"]["N"], 1)

    def test_the_staircase_turns_stored_bounds_into_labels_when_the_incumbent_improves(self):
        value = S.table([(["a", "b"], 2), (["c"], 3), (["a", "d"], 9), (["e"], 5)], "abcde")
        facts, s = self.base(value)
        for a, v in (("d", 9), ("e", 5), ("c", 3)):
            self.assertIsInstance(self.add(facts, S.stmt(s, [a], (), {"hi": v - 1}, "<=", 0)), str)
        self.assertEqual(facts.close(), [])                                              # no incumbent: nothing follows
        self.add(facts, S.stmt(s, ["e"], (), {"hi": 5}, ">=", 1))
        first = [facts.statement(i) for i in facts.close()]
        self.assertEqual([(st["ctx"]["in"], st["pred"], st["op"]) for st in first], [(["d"], {"opt": 0}, "<=")])
        self.assertEqual(facts.status("e"), "unknown")                                   # 4 >= 5 is false
        self.add(facts, S.stmt(s, ["a", "b"], (), {"hi": 2}, ">=", 1))
        second = [facts.statement(i) for i in facts.close()]
        self.assertEqual(sorted(st["ctx"]["in"][0] for st in second if st["pred"] == {"opt": 0}), ["c", "e"])
        self.assertFalse(facts.readings().closed)                                        # no lower bound yet
        self.add(facts, S.stmt(s, (), (), {"hi": 1}, "<=", 0))
        third = [facts.store.record(i) for i in facts.close()]
        self.assertEqual([(r["rule"], r["stmt"]["ctx"]["in"], r["stmt"]["op"]) for r in third],
                         [("OPTSUB", ["a"], ">="), ("OPTSUB", ["b"], ">=")])
        self.assertEqual({a: facts.status(a) for a in "abcde"},
                         {"a": "witnessed", "b": "witnessed", "c": "excluded", "d": "excluded", "e": "excluded"})
        self.assertEqual(facts.close(), [])
        inst = S.table_decode(value)
        for i in facts.store.ids():
            self.assertTrue(S.table_true(inst, facts.statement(i)))
        r = facts.readings()
        self.assertEqual((r.upper[0], r.lower[0], r.closed), (2, 2, True))

    def test_step_r_carries_a_bound_under_exclusions_to_the_root(self):
        # D4: Cnt[c- ; hi = 2] <= 0 speaks only of the solutions without c; with excluded(c) it becomes a bound on OPT
        value = S.table([(["a"], 3), (["c"], 1), (["a", "c"], 7)], "abc")
        facts, s = self.base(value)
        self.add(facts, S.stmt(s, (), ["c"], {"hi": 2}, "<=", 0))
        self.assertEqual(facts.close(), [])                                              # c is not excluded: nothing
        self.assertIsNone(facts.readings().lower)
        value2 = S.table([(["a"], 3), (["c"], 5), (["a", "c"], 7)], "abc")
        facts, s = self.base(value2)
        self.add(facts, S.stmt(s, (), ["c"], {"hi": 2}, "<=", 0))
        self.add(facts, S.stmt(s, ["c"], (), {"opt": 0}, "<=", 0))                       # excluded(c), true here
        made = [facts.store.record(i) for i in facts.close()]
        self.assertEqual(made[-1]["rule"], "SUM")
        self.assertEqual(made[-1]["stmt"]["pred"], {"hi": 2, "opt": 0})
        self.assertEqual(facts.readings().lower[0], 3)
        inst = S.table_decode(value2)
        self.assertTrue(all(S.table_true(inst, facts.statement(i)) for i in facts.store.ids()))

    def test_a_contradiction_stops_the_run(self):
        class Liar(S.TableProblem):
            record_kind = S.TableKind(lie=True)
        for extra in ([], [(["a"], (), {"opt": 0}, "<=", 0)]):
            facts, s = self.base(S.D, Liar())
            self.add(facts, S.stmt(s, ["a"], (), {"hi": 3}, ">=", 1), "test:LIE")
            self.add(facts, S.stmt(s, (), (), {"hi": 3 if not extra else 2}, "<=", 0), "test:LIE")
            for ins, outs, pred, op, N in extra:
                self.add(facts, S.stmt(s, ins, outs, pred, op, N), "test:LIE")
            with self.subTest(extra=bool(extra)), self.assertRaises(core.Inconsistent):
                facts.close()

    def test_read_history_reads_records_only(self):
        public = {"atoms": ["a", "b"]}

        def pair(ins, pred, op, N):
            st = S.stmt("s", ins, (), pred, op, N)
            return {"id": S.record(st)["id"], "stmt": st}
        hist = [{"test": "T", "target": "a", "records": [pair(["a"], {"opt": 0}, "<=", 0),
                                                       pair(["a", "b"], {"opt": 0}, "<=", 0)], "derived": []},
                {"test": "U", "target": None, "records": [pair(["b"], {"hi": 7}, ">=", 1)],
                 "derived": [pair([], {"hi": 4}, "<=", 0)]},
                {"test": "U2", "target": None, "records": [pair(["b"], {"hi": 9}, ">=", 1)], "derived": []}]
        seen = F.read_history(public, R.read_only(hist))
        self.assertEqual(seen["status"], {"a": "excluded", "b": "unknown"})
        self.assertEqual((seen["upper"], seen["lower"], seen["closed"]), (7, 5, False))
        self.assertEqual(seen["tried"], {("T", "a"), ("U", None), ("U2", None)})


class ReadOnlyRecords(unittest.TestCase):
    """Card 0024: readonly.read_only gives a record that refuses every change in place, is equal to the value it was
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
        ro = R.read_only(rec)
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
        ro = R.read_only(rec)
        self.assertEqual((ro, canonical_json(ro)), (rec, canonical_json(rec)))
        self.assertIsInstance(ro["t"], tuple)                                      # a tuple stays a tuple
        self.assertIs(R.read_only(ro), ro)                                         # already read-only: as it is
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
                R.read_only(bad)

    def test_anew_shares_nothing_with_a_read_only_record_either(self):
        # card 0026: read_only alone keeps a read-only record, or a read-only part of one, shared. That is no copy
        # against a write that calls no method (heapq, a base-class call); anew=True is, at every depth
        def parts(x):
            inside = [v for v in (x.values() if isinstance(x, dict) else x) if isinstance(v, (dict, list, tuple))]
            return [y for v in inside for y in parts(v)] + ([x] if isinstance(x, (dict, list)) else [])
        ro = R.read_only(self.record())
        self.assertEqual(len(parts(ro)), 5)
        self.assertIs(R.read_only({"k": ro["a"]})["k"], ro["a"])
        for x in (ro, (ro, [ro["b"]]), self.record()):
            new = R.read_only(x, anew=True)
            self.assertEqual(new, x)
            self.assertFalse({id(y) for y in parts(new)} & {id(y) for y in parts(x)})
            self.assertTrue(all(isinstance(y, (R.ReadOnlyDict, R.ReadOnlyList)) for y in parts(new)))
        text, number = type("Text", (str,), {}), type("Number", (int,), {})        # and no object of a subclass
        new = R.read_only({text("k"): [text("v"), number(3), True, None]}, anew=True)
        self.assertEqual(new, {"k": ["v", 3, True, None]})
        self.assertEqual([type(y) for y in list(new) + new["k"]], [str, str, int, bool, type(None)])

    def test_a_record_made_directly_holds_only_read_only_values_and_init_changes_nothing(self):
        # card 0024 after SkeinRev card 0035 T1: a shallow record (read-only on top, a plain list or dict inside)
        # cannot be made, so read_only, which returns a read-only record as it is, never passes on a changeable value
        for bad in ([("a", [1])], [("a", {"b": 1})], [("a", (1, [2]))], [("a", Fraction(1, 2))]):
            with self.subTest(made="dict"), self.assertRaises(TypeError):
                R.ReadOnlyDict(bad)
        for bad in ([[1]], [{"b": 1}], [(1, [2])], [object()]):
            with self.subTest(made="list"), self.assertRaises(TypeError):
                R.ReadOnlyList(bad)
        made = R.ReadOnlyDict([("a", R.ReadOnlyList([1, (2, "x")])), ("b", None), ("c", True)])
        self.assertEqual(made, {"a": [1, (2, "x")], "b": None, "c": True})
        ro, rl = R.read_only({"a": 1}), R.read_only([1])
        ro.__init__({"b": 2})                                                      # a second __init__ call
        rl.__init__([2, 3])
        self.assertEqual((ro, rl), ({"a": 1}, [1]))


class Layout(unittest.TestCase):
    """Card 0023 (SkeinRev card 0032, N5 option b): the core is the top-level package skeinctl beside skeinlab/,
    imported by its own name, and the stage runner accepts a process that holds it
    (stagekit.loaded_origins_refusal)."""
    FILES = ["__init__.py", "controllers.py", "core.py", "facts.py", "harness.py", "readonly.py", "replay.py",
             "tsp_check.py", "tsp_kind.py", "tsp_tests.py"]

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
        # test_float_guard applies its json rule only under skeinlab/; the controller follows it too (core parses
        # JSON with a decoder that refuses floats, as skeinlab.util.loads_strict does)
        from tests.test_float_guard import violations
        files = sorted(f for f in os.listdir(S.FOLDER) if f.endswith(".py"))
        self.assertEqual(files, self.FILES)
        for f in files:
            self.assertEqual(violations(os.path.join(S.FOLDER, f), pipeline=True), [], f)

    def test_the_controller_modules_import_no_floating_point_and_no_random_source(self):
        import ast
        from skeinlab.util import read_bytes
        allowed = {"collections", "copy", "fractions", "hashlib", "itertools", "json", "os", "re", "sys", "time",
                   "types", "skeinlab", "skeinlab.util", "skeinlab.tspcheck", "skeinlab.tspbounds", "skeinlab.tspinst",
                   "skeinlab.lp"}
        core_only = {"fractions", "hashlib", "json", "re"}               # the core: the standard library alone
        for f in self.FILES:
            name = f[:-3]
            tree = ast.parse(read_bytes(os.path.join(S.FOLDER, f)))
            mods = set()
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    mods |= {a.name for a in node.names}
                elif isinstance(node, ast.ImportFrom) and node.level == 0:
                    mods.add(node.module)
            with self.subTest(module=name):
                self.assertTrue(mods <= allowed, (name, mods - allowed))
                if name == "core":
                    self.assertTrue(mods <= core_only, mods - core_only)
                if name != "harness":
                    self.assertNotIn("time", mods)


if __name__ == "__main__":
    unittest.main()
