"""The record core's acceptance checks that need no run set (card 0003 of Claude SkeinB2; the unified-core SPEC,
section 11): 6 (keys), 7 (cache keys; the part about check 3's mutants is in the card's checks), 8 (golden bytes,
the logs in tests/data), 9 (the labels of section 7), 11 (shape for growth), 12 (conditions: the rows of
its three tables) and 13 (inconsistent readings). Each refusal is shown next to a control that is admitted.

The table kind (SPEC 4.4, tests/ctl_support.py) has atoms a and b. D: solutions {b} with v = 0 and {a} with v = 1.
Q: one solution, no atom, v = 1. Z: no solution. Test TRUE admits exactly the true statements; CERT is TRUE with one
certificate key m, which it does not read. G: TSP with n = 4, c01 = c12 = c23 = c03 = 1, c02 = c13 = 5 (tours 4, 12,
12). U: TSP with n = 4, all costs 1 (tours 4, 4, 4). a+ is the context with a in, a- with a out, root ([], [])."""
import json
import os
import unittest

from tests import ctl_support as S

core = S.core
K = S.module("tsp_check")
D, Q, Z = S.D, S.Q, S.Z
G_C = [[0, 1, 5, 1], [1, 0, 1, 5], [5, 1, 0, 1], [1, 5, 1, 0]]
U_C = [[0 if i == j else 1 for j in range(4)] for i in range(4)]
G, U = K.value_of(4, G_C), K.value_of(4, U_C)
BIG = core.Meter({"check": 10 ** 9})
CHAIN_A = {"cover": "CHAIN", "cp": {"lits": [["in", "a"]]}}


def label(got):
    return got.reason if core.refused(got) else got


def tsp_store(*values):
    store = core.Store([K.KIND, S.TABLE_KIND])
    return store, [store.register(K.NAME, v) for v in values]


def tst(scope, ins=(), outs=(), pred=None, op=">=", N=0):
    return S.stmt(scope, ins, outs, pred, op, N, kind=K.NAME)


class Admits(unittest.TestCase):
    def admit(self, store, rec, meter=BIG):
        got = store.admit(rec, meter)
        self.assertFalse(core.refused(got), label(got))
        return got

    def refuse(self, store, rec, want, meter=BIG):
        got = store.admit(rec, meter)
        self.assertTrue(core.refused(got), "admitted, expected " + want)
        self.assertEqual(got.reason, want)
        return got


# ---------------------------------------------------------------------------------------------------------
# Check 6: keys

class Keys(Admits):
    """A certificate, a parameter object and a context with an integer key are refused with W.key, at depth 1 and at
    depth 3 (depth 1: a key of the object itself; depth 3: a key of an object two levels inside it); a boolean and a
    float with W.value. Controls: the same with string keys, an integer, a rational written "1/2"."""

    def setUp(self):
        self.store, (self.d,) = S.table_store(D)
        self.base = self.admit(self.store, S.record(S.stmt(self.d, op=">=", N=1)))

    def cert(self, m):
        return S.record(S.stmt(self.d, op=">=", N=1), rule="test:CERT", cert={"m": m})

    def test_certificate(self):
        self.refuse(self.store, S.record(S.stmt(self.d, op=">=", N=1), rule="test:CERT", cert={2: 0}), "W.key")
        self.refuse(self.store, self.cert({"x": {2: 0}}), "W.key")
        self.admit(self.store, self.cert({"x": {"2": 0}}))
        self.refuse(self.store, self.cert(True), "W.value")
        self.refuse(self.store, self.cert(json.loads("0.5")), "W.value")        # a float without a float literal
        self.admit(self.store, self.cert(1))
        self.admit(self.store, self.cert("1/2"))

    def test_parameters(self):
        st = S.stmt(self.d, op=">=", N=1)
        self.refuse(self.store, S.record(st, rule="WEAKEN", inputs=[self.base], params={2: 0}), "W.key")
        self.refuse(self.store, S.record(st, rule="WEAKEN", inputs=[self.base], params={"x": {"y": {2: 0}}}), "W.key")
        self.refuse(self.store, S.record(st, rule="WEAKEN", inputs=[self.base], params={"x": {"y": {"2": 0}}}),
                    "A.keys")                                   # string keys: walked, then refused as a wrong key
        self.admit(self.store, S.record(st, rule="WEAKEN", inputs=[self.base]))

    def test_context(self):
        st = S.stmt(self.d, op=">=", N=1)
        st["ctx"] = {"in": [], "out": [], 2: 0}
        self.refuse(self.store, S.record(st), "W.key")
        st["ctx"] = {"in": [{"x": {2: 0}}], "out": []}
        self.refuse(self.store, S.record(st), "W.key")
        st["ctx"] = {"in": [{"x": {"2": 0}}], "out": []}
        self.refuse(self.store, S.record(st), "K.ctx")          # string keys: walked, then refused by the kind
        st["ctx"] = {"in": [True], "out": []}
        self.refuse(self.store, S.record(st), "W.value")


# ---------------------------------------------------------------------------------------------------------
# Check 7: cache keys

class CacheKeys(Admits):
    def test_keys_are_canonical_text_not_addresses(self):
        # a function whose only argument is the instance; two instances with different costs, created and dropped in
        # turn, 50 at a time, so that object addresses repeat (a freed dict's memory is handed to the next dict).
        # Bound: 20 rounds; the test fails if no address was used by both instances, since it would then show nothing
        cache, first, second = core.Cache(), set(), set()

        def cost_sum(v):
            return cache.call("cost-sum", [v], lambda m: sum(sum(r) for r in v["c"]), None)
        for _ in range(20):
            vals = [K.value_of(4, [r[:] for r in G_C]) for _ in range(50)]
            first.update(id(v) for v in vals)
            self.assertEqual({cost_sum(v) for v in vals}, {28})
            del vals
            vals = [K.value_of(4, [r[:] for r in U_C]) for _ in range(50)]
            second.update(id(v) for v in vals)
            self.assertEqual({cost_sum(v) for v in vals}, {12})
            del vals
            if first & second:
                break
        self.assertTrue(first & second, "no address was used by both instances: the test shows nothing")
        self.assertEqual(len(cache), 2)
    def test_an_entry_for_1_is_not_used_for_true(self):
        cache = core.Cache()
        self.assertEqual(cache.call("f", [1], lambda m: "one", None), "one")
        with self.assertRaises(core.Refusal) as e:              # True is no value (W.value): never a key
            cache.call("f", [True], lambda m: "true", None)
        self.assertEqual(e.exception.label, "W.value")
        store, (d,) = S.table_store(D, cache=core.Cache())
        self.admit(store, S.record(S.stmt(d, op=">=", N=1), rule="test:CERT", cert={"m": 1}))
        self.refuse(store, S.record(S.stmt(d, op=">=", N=1), rule="test:CERT", cert={"m": True}), "W.value")

    def test_a_budget_stop_leaves_no_entry(self):
        store, (g,) = tsp_store(G)
        cache = core.Cache()
        store._cache = cache
        rec = S.record(tst(g, [K.edge_name(0, 1)], [], {"hi": 4}, ">=", 1), rule="test:TOUR",
                       cert={"tour": [0, 1, 2, 3]})
        with self.assertRaises(core.BudgetHit):
            store.admit(rec, core.Meter({"check": 3}))           # TOUR charges n = 4
        self.assertEqual((len(cache), len(store)), (0, 0))
        m = core.Meter({"check": 10})
        self.admit(store, rec, m)
        self.assertEqual((len(cache), m.spent), (1, {"check": 4}))

    def test_a_hit_charges_as_the_computation(self):
        store, (g,) = tsp_store(G)
        store._cache = core.Cache()
        rec = S.record(tst(g, [K.edge_name(0, 1)], [], {"hi": 4}, ">=", 1), rule="test:TOUR",
                       cert={"tour": [0, 1, 2, 3]})
        m1, m2 = core.Meter({"check": 10}), core.Meter({"check": 10})
        self.admit(store, rec, m1)
        other = core.Store([K.KIND], cache=store._cache)        # same cache, a new store: the check hits
        other.register(K.NAME, G)
        self.admit(other, rec, m2)
        self.assertEqual(m1.spent, m2.spent)
        s3 = core.Store([K.KIND], cache=store._cache)
        s3.register(K.NAME, G)
        with self.assertRaises(core.BudgetHit):
            s3.admit(rec, core.Meter({"check": 3}))             # a hit is charged too, and stops at the cap
        self.assertEqual(len(s3), 0)

    def test_a_hit_for_one_certificate_is_not_used_for_another(self):
        # the certificate is part of the key (SPEC 9.4; SkeinRev, card 0043): with one cache, a tour that does not
        # prove the statement is refused after a tour that does
        store, (g,) = tsp_store(G)
        store._cache = core.Cache()
        st = tst(g, [K.edge_name(0, 1)], [], {"hi": 4}, ">=", 1)
        self.admit(store, S.record(st, rule="test:TOUR", cert={"tour": [0, 1, 2, 3]}))
        self.refuse(store, S.record(st, rule="test:TOUR", cert={"tour": [0, 2, 1, 3]}), "test:TOUR.ctx")

    def test_a_changed_result_does_not_change_the_stored_one(self):
        cache = core.Cache()
        got = cache.call("f", [0], lambda m: ["ok", 1, None], None)
        got[1] = 99
        got.append("x")
        self.assertEqual(cache.call("f", [0], lambda m: ["recomputed"], None), ["ok", 1, None])


# ---------------------------------------------------------------------------------------------------------
# Check 8: golden bytes. The three golden logs of SPEC 8.3, copied byte for byte into tests/data (their SHA-256 are
# bound in the card's input bindings and in the patch's FILES.json)

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
GOLDEN = [os.path.join(DATA, n) for n in ("ucore_golden.jsonl", "ucore_golden_n11.jsonl", "ucore_golden_chain.jsonl")]


class GoldenBytes(unittest.TestCase):
    def test_every_golden_line_is_admitted_with_its_bytes(self):
        for path in GOLDEN:
            with open(path, "rb") as f:
                lines = f.read().decode("ascii")[:-1].split("\n")
            res = core.replay(lines, [K.KIND])
            self.assertTrue(res["ok"], (path, res["line"], res["label"]))
            recs = [x for x in lines if not x.startswith('{"instance":')]
            self.assertEqual([res["store"].text(i) for i in res["store"].ids()], recs)


# ---------------------------------------------------------------------------------------------------------
# Check 9: the rows of section 7 that [T] can express

class SectionSeven(Admits):
    def test_c2_integer_values_at_registration(self):
        store = core.Store([K.KIND])
        half = [[0, "1/2", 1, "3/2"], ["1/2", 0, 1, 1], [1, 1, 0, 1], ["3/2", 1, 1, 0]]
        self.assertEqual(label(store.register(K.NAME, K.value_of(4, half))), "K0")
        whole = [[0, 1, 1, 2], [1, 0, 1, 1], [1, 1, 0, 1], [2, 1, 1, 0]]          # control: integers there
        self.assertTrue(label(store.register(K.NAME, K.value_of(4, whole))).startswith("tsp:"))
        floats = json.loads("[[0, 0.5, 1, 1.5], [0.5, 0, 1, 1], [1, 1, 0, 1], [1.5, 1, 1, 0]]")
        self.assertEqual(label(store.register(K.NAME, K.value_of(4, floats))), "W.value")

    def test_c3_malformed_input_is_refused(self):
        store, (g,) = tsp_store(G)
        root = tst(g, (), (), {}, "<=", 0)
        self.refuse(store, S.record(root, rule="SUM", params={"cover": "CHAIN", "cp": {"lits": [["in", "0-0"]]}}),
                    "K.ctx")
        # controls: a known atom with no inputs is refused for the inputs; with the children's records it is admitted
        self.refuse(store, S.record(root, rule="SUM", params={"cover": "CHAIN", "cp": {"lits": [["in", "0-1"]]}}),
                    "R.inputs")
        out = self.admit(store, S.record(tst(g, (), ["0-1"], {"hi": 3}, "<=", 0), rule="test:RESTRICTED"))
        inn = self.admit(store, S.record(tst(g, ["0-1"], (), {"hi": 3}, "<=", 0), rule="test:ENUM"))
        self.admit(store, S.record(tst(g, (), (), {"hi": 3}, "<=", 0), rule="SUM", inputs=[out, inn],
                                   params={"cover": "CHAIN", "cp": {"lits": [["in", "0-1"]]}}))

    def test_c4_the_store_keeps_texts(self):
        store, (q,) = S.table_store(Q)
        rec = S.record(S.stmt(q, op=">=", N=1))
        first = self.admit(store, rec)
        rec["stmt"]["N"] = 5                                    # the object passed in
        back = store.statement(first)
        back["N"] = 5                                           # one read back
        self.assertEqual(store.statement(first)["N"], 1)
        self.refuse(store, S.record(S.stmt(q, op=">=", N=5), rule="WEAKEN", inputs=[first]), "WEAKEN.interval")
        self.admit(store, S.record(S.stmt(q, op=">=", N=1), rule="WEAKEN", inputs=[first]))     # control

    def test_c5a_the_opt_clause_is_kept(self):
        store, (d,) = S.table_store(D)
        c = self.admit(store, S.record(S.stmt(d, (), (), {"hi": 1, "opt": 0}, "<=", 1)))
        b = self.admit(store, S.record(S.stmt(d, (), (), {"hi": 0}, ">=", 1)))
        self.refuse(store, S.record(S.stmt(d, (), (), {"opt": 1}, "<=", 1), rule="OPTSUB", inputs=[c, b]),
                    "OPTSUB.interval")
        self.admit(store, S.record(S.stmt(d, (), (), {"opt": 0}, "<=", 1), rule="OPTSUB", inputs=[c, b]))

    def test_c5b_the_guard_on_d(self):
        store, (d,) = S.table_store(D)
        c = self.admit(store, S.record(S.stmt(d, ["a"], (), {"hi": 1}, ">=", 1)))
        self.refuse(store, S.record(S.stmt(d, (), (), {"hi": 0, "opt": -1}, "<=", 0)), "S.optneg")
        # control at admission: d = 0 is well formed, so the refusal comes from the test (that b is false)
        self.refuse(store, S.record(S.stmt(d, (), (), {"hi": 0, "opt": 0}, "<=", 0)), "test:TRUE.interval")
        # the rule alone, with S.optneg off: OPTSUB.dneg
        sigma = S.stmt(d, ["a"], (), {"opt": 0}, ">=", 1)
        b = S.stmt(d, (), (), {"hi": 0, "opt": -1}, "<=", 0)
        atoms = frozenset(["a", "b"])
        with self.assertRaises(core.Refusal) as e:
            core.rule_optsub(sigma, {}, [store.statement(c), b], atoms)
        self.assertEqual(e.exception.label, "OPTSUB.dneg")
        # control for the rule alone: d = 0 with hi = -1 (a true b), conclusion opt = 1: admitted
        b0 = self.admit(store, S.record(S.stmt(d, (), (), {"hi": -1, "opt": 0}, "<=", 0)))
        self.admit(store, S.record(S.stmt(d, ["a"], (), {"opt": 1}, ">=", 1), rule="OPTSUB", inputs=[c, b0]))

    def test_c7_string_keys_only(self):
        store, (d,) = S.table_store(D)
        st = S.stmt(d, op=">=", N=1)
        for bad in ({2: 0, 10: 0}, {-1: 0, -2: 0}):
            self.refuse(store, S.record(st, cert=bad), "W.key")                    # the certificate itself
            self.refuse(store, S.record(st, rule="test:CERT", cert={"m": bad}), "W.key")
        self.admit(store, S.record(st, rule="test:CERT", cert={"m": {"2": 0, "10": 0}}))


# ---------------------------------------------------------------------------------------------------------
# Check 11: shape for growth

class ShapeForGrowth(Admits):
    def test_an_unknown_atom_in_a_context_is_refused(self):
        # K3 (SPEC 4.1, 4.2): close refuses anything that is not two lists of known atom names; an unknown atom is
        # never read as "no solution"
        store, (d,) = S.table_store(D)
        self.refuse(store, S.record(S.stmt(d, ["z"], (), {}, "<=", 0)), "K.ctx")
        self.refuse(store, S.record(S.stmt(d, (), ["z"], {}, ">=", 2)), "K.ctx")
        self.admit(store, S.record(S.stmt(d, ["a"], (), {}, "<=", 1)))

    def test_lin_eq_and_lo_are_refused_with_a_label(self):
        store, (d,) = S.table_store(D)
        st = S.stmt(d, op=">=", N=1)
        lin = dict(st, lin=[[1, "m"]])
        self.refuse(store, S.record(lin), "S.fields")
        self.refuse(store, S.record(dict(st, op="==")), "S.op")
        self.refuse(store, S.record(dict(st, pred={"lo": 0})), "S.pred")
        self.refuse(store, S.record(dict(st, pred={"lo": 0, "hi": 1})), "S.pred")
        self.admit(store, S.record(st))
        self.admit(store, S.record(dict(st, pred={"hi": 1})))


# ---------------------------------------------------------------------------------------------------------
# Check 12: conditions

class RuleRows(Admits):
    """The rows of check 12's first table. Inputs are admitted by TRUE; SUM uses CHAIN with the literal ["in", "a"]."""

    def setUp(self):
        self.store, (self.d, self.q, self.z) = S.table_store(D, Q, Z)

    def inp(self, scope, ins=(), outs=(), pred=None, op=">=", N=0):
        return self.admit(self.store, S.record(S.stmt(scope, ins, outs, pred, op, N)))

    def row(self, want, sigma, rule, inputs, params=None, control=None):
        self.refuse(self.store, S.record(sigma, rule=rule, inputs=inputs, params=params), want)
        if control is not None:
            self.admit(self.store, S.record(control[0], rule=rule, inputs=control[1], params=params))

    def test_r_scope(self):
        x = self.inp(self.d, op=">=", N=1)
        self.row("R.scope", S.stmt(self.z, op=">=", N=1), "WEAKEN", [x],
                 control=(S.stmt(self.d, op=">=", N=1), [x]))
        c = self.inp(self.d, ["a"], (), {"hi": 1}, ">=", 1)
        b = self.inp(self.q, (), (), {"hi": 0}, "<=", 0)
        b_d = self.inp(self.d, (), (), {"hi": -1}, "<=", 0)
        self.row("R.scope", S.stmt(self.d, ["a"], (), {"opt": 0}, ">=", 1), "OPTSUB", [c, b],
                 control=(S.stmt(self.d, ["a"], (), {"opt": 1}, ">=", 1), [c, b_d]))

    def test_r_scope_on_every_input(self):
        # the scope test on every input of OPTSUB and SUM, not only on OPTSUB's b (SkeinRev, card 0043): each row is
        # false on D, and a core that skips the test on that input admits it
        q_c = self.inp(self.q, (), ["a", "b"], {"hi": 1}, ">=", 1)                 # true on Q
        b_d = self.inp(self.d, (), (), {"hi": -1}, "<=", 0)                        # OPT >= 0 on D
        sigma = S.stmt(self.d, (), ["a", "b"], {"opt": 1}, ">=", 1)
        self.assertFalse(S.table_true(S.table_decode(D), sigma))
        c = self.inp(self.d, ["a"], (), {"hi": 1}, ">=", 1)
        self.row("R.scope", sigma, "OPTSUB", [q_c, b_d],
                 control=(S.stmt(self.d, ["a"], (), {"opt": 1}, ">=", 1), [c, b_d]))
        am = self.inp(self.z, (), ["a"], {}, "<=", 0)                              # Z has no solution
        ap = self.inp(self.z, ["a"], (), {}, "<=", 0)
        sigma = S.stmt(self.d, (), (), {}, "<=", 0)
        self.assertFalse(S.table_true(S.table_decode(D), sigma))
        self.row("R.scope", sigma, "SUM", [am, ap], CHAIN_A, control=(S.stmt(self.z, (), (), {}, "<=", 0), [am, ap]))

    def test_optsub_hi(self):
        c = self.inp(self.q, (), (), {"hi": 0}, "<=", 0)
        b = self.inp(self.q, (), (), {"opt": 0}, ">=", 1)
        self.row("OPTSUB.hi", S.stmt(self.q, (), (), {"opt": 0}, "<=", 0), "OPTSUB", [c, b])

    def test_optsub_side(self):
        c = self.inp(self.d, ["a"], (), {"hi": 1}, ">=", 1)
        b = self.inp(self.d, (), (), {"hi": 0}, "<=", 1)
        self.row("OPTSUB.side", S.stmt(self.d, ["a"], (), {"opt": 0}, ">=", 1), "OPTSUB", [c, b])
        c2 = self.inp(self.d, (), (), {"hi": -1}, "<=", 0)
        b2 = self.inp(self.d, (), (), {"hi": -1}, ">=", 0)
        b2_ok = self.inp(self.d, (), (), {"hi": -1}, "<=", 0)
        self.row("OPTSUB.side", S.stmt(self.d, (), (), {"opt": 0}, "<=", 0), "OPTSUB", [c2, b2])
        # control: b with upper 0 (the same record as c2 here): the conclusion is then not proved, for the interval
        self.refuse(self.store, S.record(S.stmt(self.d, (), (), {"opt": 0}, "<=", 0), rule="OPTSUB",
                                         inputs=[c2, b2_ok]), "OPTSUB.interval")

    def test_optsub_root(self):
        c = self.inp(self.d, ["a"], (), {"hi": 1}, ">=", 1)
        b = self.inp(self.d, ["a"], (), {"hi": 0}, "<=", 0)
        self.row("OPTSUB.root", S.stmt(self.d, ["a"], (), {"opt": 0}, ">=", 1), "OPTSUB", [c, b])

    def test_optsub_interval(self):
        c = self.inp(self.d, ["a"], (), {"hi": 1}, ">=", 1)
        b = self.inp(self.d, (), (), {"hi": -1}, "<=", 0)
        self.row("OPTSUB.interval", S.stmt(self.d, ["a"], (), {"opt": 0}, ">=", 1), "OPTSUB", [c, b],
                 control=(S.stmt(self.d, ["a"], (), {"opt": 1}, ">=", 1), [c, b]))
        # h + 1: from OPT >= 0, {hi = 1} tightens to opt = 1 and not opt = 0; with h + 2 the row would pass

    def test_optsub_four_tests(self):
        # the removal test's "four tests of OPTSUB (op, context, predicate, N)": each row is false and is refused for
        # the interval; without the test it would be admitted. b: Cnt[root ; hi = 0] >= 1 gives OPT <= 0, and
        # Cnt[root ; hi = -1] <= 0 gives OPT >= 0
        up = self.inp(self.d, (), (), {"hi": 0}, ">=", 1)
        down = self.inp(self.d, (), (), {"hi": -1}, "<=", 0)
        c_op = self.inp(self.d, ["a"], (), {"hi": 1}, ">=", 0)                   # op: a lower bound gives no upper
        self.row("OPTSUB.interval", S.stmt(self.d, ["a"], (), {"hi": 1}, "<=", 0), "OPTSUB", [c_op, up],
                 control=(S.stmt(self.d, ["a"], (), {"hi": 1}, ">=", 0), [c_op, up]))
        c_ctx = self.inp(self.d, ["a"], (), {"hi": 0}, "<=", 0)                  # context: a+ is not the root
        self.row("OPTSUB.interval", S.stmt(self.d, (), (), {"hi": 0}, "<=", 0), "OPTSUB", [c_ctx, up],
                 control=(S.stmt(self.d, ["a"], (), {"hi": 0}, "<=", 0), [c_ctx, up]))
        c_pred = self.inp(self.d, (), (), {"hi": -1}, "<=", 0)                   # predicate: hi = -1 is not hi = 0
        self.row("OPTSUB.interval", S.stmt(self.d, (), (), {"hi": 0}, "<=", 0), "OPTSUB", [c_pred, up],
                 control=(S.stmt(self.d, (), (), {"hi": -2}, "<=", 0), [c_pred, up]))
        c_n = self.inp(self.d, ["a"], (), {"hi": 1}, ">=", 1)                    # N: 1 solution, not 2
        self.row("OPTSUB.interval", S.stmt(self.d, ["a"], (), {"opt": 1}, ">=", 2), "OPTSUB", [c_n, down],
                 control=(S.stmt(self.d, ["a"], (), {"opt": 1}, ">=", 1), [c_n, down]))

    def test_sum_child_pred_interval(self):
        ab = self.inp(self.d, ["a", "b"], (), {}, "<=", 0)
        self.row("SUM.child", S.stmt(self.d, (), (), {}, "<=", 0), "SUM", [ab, ab], CHAIN_A)
        am = self.inp(self.d, (), ["a"], {"hi": -1}, "<=", 0)
        ap = self.inp(self.d, ["a"], (), {"hi": -1}, "<=", 0)
        self.row("SUM.pred", S.stmt(self.d, (), (), {}, "<=", 0), "SUM", [am, ap], CHAIN_A,
                 control=(S.stmt(self.d, (), (), {"hi": -1}, "<=", 0), [am, ap]))
        am0 = self.inp(self.d, (), ["a"], {}, ">=", 0)
        ap0 = self.inp(self.d, ["a"], (), {}, ">=", 0)
        self.row("SUM.interval", S.stmt(self.d, (), (), {}, "<=", 0), "SUM", [am0, ap0], CHAIN_A,
                 control=(S.stmt(self.d, (), (), {}, ">=", 0), [am0, ap0]))
        am1 = self.inp(self.d, (), ["a"], {}, "<=", 1)
        ap1 = self.inp(self.d, ["a"], (), {}, "<=", 1)
        self.row("SUM.interval", S.stmt(self.d, (), (), {}, "<=", 1), "SUM", [am1, ap1], CHAIN_A,
                 control=(S.stmt(self.d, (), (), {}, "<=", 2), [am1, ap1]))
        self.row("R.inputs", S.stmt(self.d, (), (), {}, "<=", 0), "SUM", [], CHAIN_A,
                 control=(S.stmt(self.d, (), (), {}, "<=", 2), [am1, ap1]))

    def test_weaken_interval(self):
        ab = self.inp(self.d, ["a", "b"], (), {}, "<=", 0)
        self.row("WEAKEN.interval", S.stmt(self.d, (), (), {}, "<=", 0), "WEAKEN", [ab],
                 control=(S.stmt(self.d, ["a", "b"], (), {"hi": 0}, "<=", 0), [ab]))             # context
        lo = self.inp(self.d, (), (), {"hi": -1}, "<=", 0)
        self.row("WEAKEN.interval", S.stmt(self.d, (), (), {}, "<=", 0), "WEAKEN", [lo],
                 control=(S.stmt(self.d, (), (), {"hi": -2}, "<=", 0), [lo]))                     # predicate
        one = self.inp(self.d, op=">=", N=1)
        self.row("WEAKEN.interval", S.stmt(self.d, op=">=", N=3), "WEAKEN", [one],
                 control=(S.stmt(self.d, op=">=", N=0), [one]))                                  # N
        zero = self.inp(self.d, op=">=", N=0)
        self.row("WEAKEN.interval", S.stmt(self.d, op="<=", N=0), "WEAKEN", [zero])               # op

    def test_well_formedness_and_keys(self):
        st = S.stmt(self.d, ["a"], (), {}, "<=", 1)
        st["ctx"] = {"in": ["a", "a"], "out": []}               # true, but a second text for one context
        self.refuse(self.store, S.record(st), "S.ctx")
        self.admit(self.store, S.record(S.stmt(self.d, ["a"], (), {}, "<=", 1)))
        zero = self.inp(self.d, op=">=", N=0)
        self.row("S.Nneg", S.stmt(self.d, op=">=", N=-1), "WEAKEN", [zero])
        one = self.inp(self.d, op=">=", N=1)
        self.refuse(self.store, S.record(S.stmt(self.d, op=">=", N=1), rule="WEAKEN", inputs=[one],
                                         params={"note": 1}), "A.keys")
        self.refuse(self.store, S.record(S.stmt(self.d, op=">=", N=1), rule="NONE", inputs=[one]), "A.rule")
        self.admit(self.store, S.record(S.stmt(self.d, op=">=", N=1), rule="WEAKEN", inputs=[one]))
        self.row("K.cp", S.stmt(self.d, (), (), {}, "<=", 0), "SUM", [],
                 {"cover": "CHAIN", "cp": {"lits": [["up", "a"]]}})

    def test_input_count_and_cover_labels(self):
        # labels no other row reaches (SkeinRev, card 0043): WEAKEN takes exactly one input, CHAIN at least one
        # literal, and the only cover is CHAIN
        one = self.inp(self.d, op=">=", N=1)
        self.row("R.inputs", S.stmt(self.d, op=">=", N=1), "WEAKEN", [one, one],
                 control=(S.stmt(self.d, op=">=", N=1), [one]))
        self.row("K.cp", S.stmt(self.d, op=">=", N=1), "SUM", [one], {"cover": "CHAIN", "cp": {"lits": []}})
        self.row("K.cp", S.stmt(self.d, op=">=", N=1), "SUM", [], {"cover": "LIST", "cp": {"lits": [["in", "a"]]}})


class RecordRows(Admits):
    """The rows of check 12's second table: on D, around Cnt[root] >= 1."""

    def test_records(self):
        store, (d,) = S.table_store(D)
        st = S.stmt(d, op=">=", N=1)
        self.refuse(store, S.record(st, rule="test:CERT", cert={"m": "\u00e9"}), "W.string")
        self.admit(store, S.record(st, rule="test:CERT", cert={"m": "e"}))
        body = {"stmt": st, "rule": "test:TRUE", "params": {}, "inputs": [], "cert": {}, "note": "x"}
        body["id"] = core.record_id(body)
        self.refuse(store, body, "A.fields")
        self.refuse(store, S.record(st, rule="WEAKEN", inputs=["uc1:" + "0" * 64]), "A.input")
        self.refuse(store, S.record(S.stmt("table:" + "0" * 64, op=">=", N=1)), "S.scope")
        self.refuse(store, S.record(S.stmt(d, op=">=", N=1, kind="nokind")), "S.kind")
        good = self.admit(store, S.record(st))
        self.admit(store, S.record(st, rule="WEAKEN", inputs=[good]))

    def test_scope_kind_and_ascii_keys(self):
        # a statement of one kind on another kind's instance, and a key that is not printable ASCII inside a
        # certificate (SkeinRev, card 0043): rows no other test reaches
        store, (g,) = tsp_store(G)
        self.refuse(store, S.record(S.stmt(g, op=">=", N=1)), "S.scope")                   # a table statement on G
        self.admit(store, S.record(tst(g, (), (), {"hi": 4}, ">=", 1), rule="test:TOUR", cert={"tour": [0, 1, 2, 3]}))
        store, (d,) = S.table_store(D)
        st = S.stmt(d, op=">=", N=1)
        self.refuse(store, S.record(st, rule="test:CERT", cert={"m": {"\u00e9": 0}}), "W.string")
        self.admit(store, S.record(st, rule="test:CERT", cert={"m": {"e": 0}}))                # control

    def test_registration(self):
        store = core.Store([K.KIND])
        self.assertEqual(label(store.register(K.NAME, dict(G, extra=1))), "K0")
        bad = [row[:] for row in G_C]
        bad[0][0] = 1
        self.assertEqual(label(store.register(K.NAME, K.value_of(4, bad))), "K0")
        self.assertEqual(label(store.register(K.NAME, G)), K.scope(G))


class TestRows(Admits):
    """The rows of check 12's third table: each statement is refused by the test, and the control is admitted."""

    def setUp(self):
        self.store, (self.g, self.u) = tsp_store(G, U)

    def pair(self, bad, good, want):
        self.refuse(self.store, bad, want)
        self.admit(self.store, good)

    def test_tour(self):
        g = self.g
        t = {"tour": [0, 2, 1, 3]}
        self.pair(S.record(tst(g, ["0-2"], (), {"hi": 12, "opt": 0}, ">=", 1), "test:TOUR", cert=t),
                  S.record(tst(g, ["0-2"], (), {"hi": 12}, ">=", 1), "test:TOUR", cert=t), "test:TOUR.pred")
        t = {"tour": [0, 1, 2, 3]}
        self.pair(S.record(tst(g, ["0-2"], (), {"hi": 4}, ">=", 1), "test:TOUR", cert=t),
                  S.record(tst(g, ["0-1"], (), {"hi": 4}, ">=", 1), "test:TOUR", cert=t), "test:TOUR.ctx")
        self.pair(S.record(tst(g, (), (), {"hi": 4}, ">=", 1), "test:TOUR", cert={"tour": [1, 2, 3, 0]}),
                  S.record(tst(g, (), (), {"hi": 4}, ">=", 1), "test:TOUR", cert=t), "test:TOUR.tour")

    def test_jv(self):
        self.assertEqual(K.jv_gain(G_C, 1, 3, 0), 8)
        self.pair(S.record(tst(self.g, ["1-3"], (), {"hi": 12}, "<=", 0), "test:JV", cert={"r": 0}),
                  S.record(tst(self.g, ["1-3"], (), {"opt": 0}, "<=", 0), "test:JV", cert={"r": 0}), "test:JV.pred")

    def test_restricted(self):
        self.pair(S.record(tst(self.g, (), ["0-1", "0-2", "0-3"], {"hi": 3}, "<=", 0), "test:RESTRICTED"),
                  S.record(tst(self.g, (), ["0-1"], {"hi": 3}, "<=", 0), "test:RESTRICTED"), "test:RESTRICTED.none")

    def test_subtour_cuts(self):
        half = ["1/2"] * 4
        ok = S.record(tst(self.u, (), (), {"hi": 3}, "<=", 0), "test:SUBTOUR",
                      cert={"pi": half, "cuts": [], "mu": [], "combs": []})
        for cut in ([], [0, 1, 2, 3]):
            bad = S.record(tst(self.u, (), (), {"hi": 5}, "<=", 0), "test:SUBTOUR",
                           cert={"pi": half, "cuts": [cut], "mu": ["1"], "combs": []})
            self.refuse(self.store, bad, "test:SUBTOUR.cut")
        self.admit(self.store, ok)


# ---------------------------------------------------------------------------------------------------------
# The replay over the lines of a log (SPEC 9.2, 9.3): the in-process part; skeinctl/replay.py runs it in a fresh
# process, and check 4 of the card plants faults in real logs

class ReplayLines(Admits):
    def log(self):
        store, (g,) = tsp_store(G)
        t = self.admit(store, S.record(tst(g, ["0-1"], (), {"hi": 4}, ">=", 1), "test:TOUR",
                                       cert={"tour": [0, 1, 2, 3]}))
        r = self.admit(store, S.record(tst(g, (), (), {"hi": 3}, "<=", 0), "test:RESTRICTED"))
        x = self.admit(store, S.record(tst(g, ["1-3"], (), {"opt": 0}, "<=", 0), "test:JV", cert={"r": 0}))
        return [core.header_line({"note": "test"}), store.instance_line(g)] + [store.text(i) for i in (t, r, x)]

    def test_a_true_log_replays(self):
        res = core.replay(self.log(), [K.KIND])
        self.assertEqual((res["ok"], res["line"], len(res["store"])), (True, None, 3))

    def test_faults_fail_at_their_line_with_their_label(self):
        lines = self.log()
        r = core.parse(lines[3])
        r["stmt"]["N"] = 1                                      # an edited N, id kept
        bad = lines[:3] + [core.canon(r)] + lines[4:]
        self.assertEqual(core.replay(bad, [K.KIND])["label"], "A.id")
        spaced = lines[:4] + [lines[4].replace('{"cert":', '{"cert": ', 1)]
        res = core.replay(spaced, [K.KIND])
        self.assertEqual((res["line"], res["label"]), (5, "L.bytes"))
        self.assertEqual(core.replay(lines[:2] + [lines[0]] + lines[2:], [K.KIND])["label"], "A.fields")  # header
        self.assertEqual(core.replay(lines[:1] + lines[2:], [K.KIND])["label"], "S.scope")   # no instance line
        self.assertEqual(core.replay(lines[:2] + ['{"x":1.5}'], [K.KIND])["label"], "L.bytes")


# ---------------------------------------------------------------------------------------------------------
# Check 13: inconsistent readings raise

class Inconsistent(Admits):
    def test_excluded_and_witnessed(self):
        store, (d,) = S.table_store(D, lie=True)
        self.admit(store, S.record(S.stmt(d, ["a"], (), {"opt": 0}, "<=", 0)))          # true: excluded(a)
        store.readings(d)                                                                   # control
        self.admit(store, S.record(S.stmt(d, ["a"], (), {"opt": 0}, ">=", 1), rule="test:LIE"))
        with self.assertRaises(core.Inconsistent):
            store.readings(d)

    def test_lower_above_upper(self):
        store, (d,) = S.table_store(D, lie=True)
        self.admit(store, S.record(S.stmt(d, (), (), {"hi": 0}, ">=", 1)))              # true: upper 0
        self.assertEqual(store.readings(d).upper[0], 0)                                     # control
        self.admit(store, S.record(S.stmt(d, (), (), {"hi": 0}, "<=", 0), rule="test:LIE"))     # lower 1
        with self.assertRaises(core.Inconsistent):
            store.readings(d)


# ---------------------------------------------------------------------------------------------------------
# Readings come only from their exact forms (SPEC 9.5; SkeinRev, card 0043). Each record below is true on D, and the
# reading a looser form would take from it is false: b is in the optimal solution {b}, and OPT = 0

class ReadingForms(Admits):
    def test_only_opt_0_gives_excluded(self):
        store, (d,) = S.table_store(D)
        self.admit(store, S.record(S.stmt(d, ["b"], (), {"hi": -1, "opt": 0}, "<=", 0)))
        self.assertEqual(store.readings(d).status("b"), "unknown")
        self.admit(store, S.record(S.stmt(d, ["a"], (), {"opt": 0}, "<=", 0)))            # control: excluded(a)
        self.assertEqual(store.readings(d).status("a"), "excluded")

    def test_only_n_at_least_1_gives_upper(self):
        store, (d,) = S.table_store(D)
        self.admit(store, S.record(S.stmt(d, (), (), {"hi": -5}, ">=", 0)))
        self.assertIsNone(store.readings(d).upper)
        self.admit(store, S.record(S.stmt(d, (), (), {"hi": 0}, ">=", 1)))                # control: upper 0
        self.assertEqual(store.readings(d).upper[0], 0)


if __name__ == "__main__":
    unittest.main()
