"""Tests for card A6-R4: the rank over Q of the matchings connectivity matrix H_t by a Krylov certificate
(skeinlab.krylov proposes, skeinlab.krylov_check checks, Lemma KR in handoffs/A6-R4-LEMMAS.md makes a passing check
a rank), the prediction from Curticapean, Lindzey and Nederlof's Theorem 4.4, and the claims of the held-out test.
The lemma is gated as card S1-R4 gates every proof (tests/gate_stand_in.py stands in for reviews/gate.json)."""
import contextlib
import io
import os
import shutil
import tempfile
import time
import unittest

import run_all
from skeinlab import krylov as K
from skeinlab import krylov_check as C
from skeinlab import stagekit
from skeinlab import tsp as TSP
from skeinlab.claims import Store, load
from skeinlab.holdout import read_log
from skeinlab.status import StatusReader
from skeinlab.util import code_version, file_sha256, module_closure
from tests import gate_stand_in


def refused(f):
    try:
        f()
    except C.KrylovRefused as exc:
        return str(exc)
    return None


class Route(unittest.TestCase):
    def test_full_rank_through_t10(self):
        # A4 certified full rank over Q at t = 4, 6, 8, 10; the route must agree (and at t = 2, H_2 = [1])
        for t in (2, 4, 6, 8, 10):
            p = K.propose(t)
            r = C.check_krylov_rank(t, p["matchings"], p["starts"], p["adj"], p["q"])
            n = C.odd_double_factorial(t)
            self.assertEqual((r["N"], r["rank"], r["kernel_dimension"]), (n, n, 0), t)

    def test_matchings_and_rows_are_A4s(self):
        for t in (2, 4, 6, 8):
            ms = K.matchings(t)
            pairs = [tuple(sorted((a, p[a]) for a in range(t) if a < p[a])) for p in ms]
            self.assertEqual(pairs, TSP.perfect_matchings(t), t)
            starts, adj = K.adjacency(t, ms)
            _, H = TSP.matrix(t)
            dense = [[0] * len(ms) for _ in ms]
            for i in range(len(ms)):
                for j in adj[starts[i]:starts[i + 1]]:
                    dense[i][j] = 1
            self.assertEqual(dense, H, t)

    def test_mutations_are_refused(self):
        t = 8
        p = K.propose(t)
        ms, st, adj, q = p["matchings"], p["starts"], p["adj"], p["q"]
        non = next(j for j in range(len(ms)) if not C.one_cycle(ms[1], ms[j]))
        a1 = adj[:]
        a1[st[1]] = non
        self.assertTrue(refused(lambda: C.check_krylov_rank(t, ms, st, a1, q)).startswith("C2"))
        a2 = adj[:]
        a2[st[1] + 1] = a2[st[1]]
        self.assertTrue(refused(lambda: C.check_krylov_rank(t, ms, st, a2, q)).startswith("C1"))
        q2 = list(q)
        q2[-1] += 1
        # card A6-R4 (the mutation control): the exact refusal, since a later guard also starts with "K"
        self.assertTrue(refused(lambda: C.check_krylov_rank(t, ms, st, adj, q2)).startswith("K: H q(H) e_0 is nonzero"))
        self.assertTrue(refused(lambda: C.check_krylov_rank(t, ms, st, adj, [0] + list(q))).startswith("K: q must be"))
        self.assertTrue(refused(lambda: C.check_krylov_rank(t, ms[:-1], st[:-1], adj, q)).startswith("M"))
        swapped = [ms[1]] + ms[1:]
        self.assertTrue(refused(lambda: C.check_krylov_rank(t, swapped, st, adj, q)).startswith("M"))
        self.assertIsNone(refused(lambda: C.check_krylov_rank(t, ms, st, adj, q)))

    def test_the_other_refusals(self):
        """Each remaining refusal of the checker, beside the passing control: t not even and at least 2; rows that do
        not cover the adjacency; C3, a partner count D that is not ms[0]'s true count (reached by a patched
        partner_count with every row cut to that many partners, which C1 and C2 then accept); an empty q. Not
        reachable without patching the arithmetic, so not tested: N u[0] not divisible by q(0), and a kernel dimension
        outside 0..N (both follow from K by Lemma KR; they are guards)."""
        t = 6
        p = K.propose(t)
        ms, st, adj, q = p["matchings"], p["starts"], p["adj"], p["q"]
        for bad_t in (5, 0):
            self.assertTrue(refused(lambda: C.check_krylov_rank(bad_t, ms, st, adj, q)).startswith("t must be even"))
        s2 = list(st)
        s2[-1] += 1
        self.assertTrue(refused(lambda: C.check_krylov_rank(t, ms, s2, adj, q)).startswith("C1: the rows do not cover"))
        self.assertTrue(refused(lambda: C.check_krylov_rank(t, ms, st, adj, [])).startswith("K: q must be"))
        real = C.partner_count
        cut = real(t) - 1
        s3, a3 = [0], []
        for i in range(len(ms)):
            a3.extend(list(adj[st[i]:st[i + 1]])[:cut])
            s3.append(len(a3))
        C.partner_count = lambda n: cut
        try:
            self.assertTrue(refused(lambda: C.check_krylov_rank(t, ms, s3, a3, [1])).startswith("C3"))
        finally:
            C.partner_count = real
        self.assertIsNone(refused(lambda: C.check_krylov_rank(t, ms, st, adj, q)))

    def test_arguments_of_other_sorts_are_refused(self):
        """Card S1-R3's rule at the checker: a value whose sort could supply methods of its own is refused (S)."""
        t = 6
        p = K.propose(t)
        ms, st, adj, q = p["matchings"], p["starts"], p["adj"], p["q"]

        class Rows(list):
            pass

        class Int(int):
            pass

        for args in ((t, ms, st, Rows(adj), q), (t, ms, st, adj, [Int(x) for x in q]), (Int(t), ms, st, adj, q),
                     (t, ms, list(st)[:-1] + [Int(st[-1])], adj, q), (t, tuple(ms), st, adj, q),
                     (t, ms, st, adj, tuple(q))):
            self.assertTrue(refused(lambda: C.check_krylov_rank(*args)).startswith("S"))
        self.assertIsNone(refused(lambda: C.check_krylov_rank(t, [list(m) for m in ms], list(st), list(adj), q)))

    def test_the_checker_imports_no_proposer(self):
        self.assertEqual(module_closure(run_all.ROOT, ["skeinlab/krylov_check.py"]),
                         ["skeinlab/__init__.py", "skeinlab/krylov_check.py"])

    def test_the_prediction(self):
        # Thrall: the doubled shapes of all partitions of n have dimensions summing to (2n - 1)!!
        for n in range(1, 8):
            self.assertEqual(sum(run_all.hook_dimension(tuple(2 * x for x in lam)) for lam in run_all.partitions(n)),
                             C.odd_double_factorial(2 * n), n)
        for t in (2, 4, 6, 8, 10):
            self.assertEqual(run_all.cln_rank(t), (C.odd_double_factorial(t), []), t)
        self.assertEqual(run_all.cln_rank(12), (9933, [[[2, 2, 2], 462]]))
        self.assertEqual(run_all.hook_dimension((4, 4, 4)), 462)


class Claims(unittest.TestCase):
    """A4 at config small, then the A6-R4 test alone on a fresh store (t = 8 at config small)."""

    @classmethod
    def setUpClass(cls):
        cls.dir = tempfile.mkdtemp(prefix="skeinlab-a6r4-")
        cls.log = os.path.join(cls.dir, "holdout_log.jsonl")
        store = Store(os.path.join(cls.dir, "claims.jsonl"), fresh=True)
        cls.ctx = run_all.Ctx("small", cls.dir, store, cls.log, code_version(run_all.ROOT), "test",
                              time.perf_counter_ns())
        with contextlib.redirect_stdout(io.StringIO()), gate_stand_in.reviewed({}):     # no gate entry
            run_all.run_a4("small", cls.ctx.add, cls.ctx.evidence, cls.ctx.failures, cls.dir, cls.ctx.t_start)
            run_all.a6_matchings_rank_test(cls.ctx)
        cls.recs = load(os.path.join(cls.dir, "claims.jsonl"))

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.dir, ignore_errors=True)

    def of(self, kind):
        return [r for r in self.recs if r["statement"]["formal"].get("type") == kind]

    def test_frozen_before_one_look(self):
        conj = [r for r in self.of("a6-matchings-rank-prediction") if r["kind"] == "conjecture"]
        comp = [r for r in self.of("a6-matchings-rank-prediction") if r["kind"] == "computed"]
        self.assertEqual((len(conj), len(comp)), (1, 1))
        self.assertEqual(conj[0]["statement_id"], comp[0]["statement_id"])
        self.assertEqual(conj[0]["statement"]["formal"]["rank"], 105)
        looks = [e for e in read_log(self.log) if e["event"] == "look"]
        self.assertEqual(len(looks), 1)
        self.assertEqual(looks[0]["queries"], [conj[0]["id"]])
        self.assertEqual(looks[0]["split"], comp[0]["evidence"]["split"])
        self.assertLess(self.recs.index(conj[0]), self.recs.index(comp[0]))
        self.assertEqual((comp[0]["gives"], comp[0]["evidence"]["rank"]), ("yes", 105))
        self.assertFalse(self.ctx.failures)

    def test_controls_match_A4(self):
        ctl = self.of("a6-krylov-control")
        self.assertEqual(sorted(r["statement"]["formal"]["t"] for r in ctl), list(run_all.A4_T["small"]))
        self.assertTrue(all(r["gives"] == "yes" for r in ctl))
        # card A6-R4: the A4 claim a control rests on is named in its evidence, not in its statement
        self.assertTrue(all(r["evidence"]["expected_claim"] in r["rests_on"] for r in ctl))
        self.assertFalse(any("expected_claim" in r["statement"]["formal"] for r in ctl))

    def test_the_lemma_is_gated(self):
        """Card S1-R4's gate: the lemma binds only the stage's code version and inputs (the lemma file among them);
        without a gate entry it is a conjecture, and it and the prediction read unknown, asking for a review; with a
        stand-in review of exactly those values it is a proof, and both read yes."""
        lemma = self.of("a6-krylov-rank-lemma")
        self.assertEqual(len(lemma), 1)
        lem = lemma[0]
        comp = [r for r in self.of("a6-matchings-rank-prediction") if r["kind"] == "computed"][0]
        self.assertEqual(comp["assumptions"], [lem["statement_id"]])
        self.assertEqual(lem["kind"], "conjecture")
        # rebased on S1-R13: the lemma file is the proof file, bound beside the gate's two values
        self.assertEqual(sorted(lem["evidence"]["bound"]),
                         sorted([stagekit.CODE_KEY, stagekit.INPUTS_KEY, run_all.A6R4_LEMMA_FILE]))
        self.assertEqual(lem["evidence"]["proof_files"], [run_all.A6R4_LEMMA_FILE])
        self.assertEqual(sorted(lem["evidence"]["hints"]), ["probe:krylov-rank-checker", "source:krylov-rank-checker"])
        self.assertIn("awaits its independent review", lem["evidence"]["stop"])
        reader = StatusReader(self.recs)
        self.assertEqual(reader.read_statement(lem["statement_id"]).value, "unknown")
        self.assertEqual(reader.read_statement(comp["statement_id"]).value, "unknown")
        gate = gate_stand_in.harvest([("A6:" + run_all.A6R4_SCOPE, lem["evidence"]["bound"])])
        recs, _ = self.run_test(gate)
        reader = StatusReader(recs)
        sids = {r["statement"]["formal"]["type"]: r["statement_id"] for r in recs
                if r["statement"]["formal"].get("type", "").startswith(("a6-krylov-rank", "a6-matchings"))}
        self.assertEqual(sids["a6-krylov-rank-lemma"], lem["statement_id"])       # the same statement, now a proof
        self.assertEqual([r["kind"] for r in recs if r["statement_id"] == lem["statement_id"]], ["proof"])
        self.assertEqual(reader.read_statement(sids["a6-krylov-rank-lemma"]).value, "yes")
        self.assertEqual(reader.read_statement(sids["a6-matchings-rank-prediction"]).value, "yes")

    def test_the_lemma_file_is_an_input(self):
        """The lemma file is among the inputs the lemma is gated on, so a review that read other inputs (here, a gate
        entry with the right code version and other inputs) does not count."""
        recs, ctx = self.run_test({})
        inputs = stagekit.inputs_map(ctx.out, stagekit.stage_reads(ctx))
        path = os.path.join(run_all.ROOT, *run_all.A6R4_LEMMA_FILE.split("/"))
        self.assertEqual(inputs[run_all.A6R4_LEMMA_FILE], file_sha256(path))
        lem = [r for r in recs if r["statement"]["formal"].get("type") == "a6-krylov-rank-lemma"][0]
        other = {stagekit.CODE_KEY: lem["evidence"]["bound"][stagekit.CODE_KEY], stagekit.INPUTS_KEY: "c" * 64}
        recs2, _ = self.run_test({"A6:" + run_all.A6R4_SCOPE: other})
        lem2 = [r for r in recs2 if r["statement"]["formal"].get("type") == "a6-krylov-rank-lemma"][0]
        self.assertEqual(lem2["gives"], "unknown")
        self.assertTrue(lem2["evidence"]["stop"].startswith("re-review: the stage's inputs differ"))

    def run_test(self, gate):
        """A4 and the A6-R4 test on a fresh store, with the gate stand-in giving `gate`: (the records, the context)."""
        d = tempfile.mkdtemp(prefix="skeinlab-a6r4-rev-")
        self.addCleanup(shutil.rmtree, d, True)
        store = Store(os.path.join(d, "claims.jsonl"), fresh=True)
        ctx = run_all.Ctx("small", d, store, os.path.join(d, "log.jsonl"), code_version(run_all.ROOT), "test",
                          time.perf_counter_ns())
        with contextlib.redirect_stdout(io.StringIO()), gate_stand_in.reviewed(gate):
            run_all.run_a4("small", ctx.add, ctx.evidence, ctx.failures, d, ctx.t_start)
            run_all.a6_matchings_rank_test(ctx)
        return load(os.path.join(d, "claims.jsonl")), ctx


if __name__ == "__main__":
    unittest.main()
