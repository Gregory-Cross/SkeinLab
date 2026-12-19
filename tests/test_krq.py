"""Tests for card 0007 (KRQ): Lemma KR-Q's statement and gate, the controls, the frozen prediction and the one look of
run_all.a6_orbit_rank_test, at config small (t = 14). The orbit certificate's own tests are in test_krylov_orbit.py. No
test here or there runs the proposer or the checker at t = 20: before the look, that would spend it."""
import contextlib
import io
import os
import shutil
import tempfile
import time
import unittest
from unittest import mock

import run_all
from skeinlab import krylov_orbit as KQ
from skeinlab import krylov_orbit_check as KQC
from skeinlab import stagekit
from skeinlab.claims import Store, load
from skeinlab.holdout import HoldoutError, read_log
from skeinlab.status import StatusReader
from skeinlab.util import code_version, file_sha256, module_closure
from tests import gate_stand_in


def run_stage_tests(d, gate, out=None):
    """A4, the A6-R4 test and the orbit test on a fresh store in d at config small, with the gate stand-in giving
    `gate`: (the records, the context)."""
    store = Store(os.path.join(d, "claims.jsonl"), fresh=True)
    ctx = run_all.Ctx("small", d, store, os.path.join(d, "holdout_log.jsonl"), code_version(run_all.ROOT), "test",
                      time.perf_counter_ns())
    with contextlib.redirect_stdout(out or io.StringIO()), gate_stand_in.reviewed(gate):
        run_all.run_a4("small", ctx.add, ctx.evidence, ctx.failures, d, ctx.t_start)
        run_all.a6_matchings_rank_test(ctx)
        run_all.a6_orbit_rank_test(ctx)
    return load(os.path.join(d, "claims.jsonl")), ctx


class Binding(unittest.TestCase):
    def test_the_checker_imports_no_proposer(self):
        self.assertEqual(module_closure(run_all.ROOT, ["skeinlab/krylov_orbit_check.py"]),
                         ["skeinlab/__init__.py", "skeinlab/krylov_orbit_check.py"])

    def test_the_source_digest_reaches_both_constructions(self):
        _, parts = stagekit.source_digest([KQC.check_krylov_orbit])
        names = " ".join(str(p) for p in parts)
        for f in ("path_rows", "contraction_rows", "_path_extend", "_contraction_future", "_effective_matchings"):
            self.assertIn(f, names)

    def test_the_frozen_prediction_is_the_theorems(self):
        """The committed file, the theorem's sum and the look's t agree, so a full run cannot stop on a mismatch."""
        self.assertEqual(run_all.frozen_prediction(), (20, run_all.cln_rank(20)[0]))
        self.assertEqual(run_all.KRQ_T["full"], 20)

    def test_no_known_value_is_called_a_prediction(self):
        self.assertNotIn(run_all.KRQ_T["full"], run_all.KRQ_KNOWN_T["full"])
        self.assertEqual(run_all.KRQ_KNOWN_T["full"], (14, 16, 18))


class Claims(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dir = tempfile.mkdtemp(prefix="skeinlab-krq-")
        cls.recs, cls.ctx = run_stage_tests(cls.dir, {})           # no gate entry

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.dir, ignore_errors=True)

    def scratch(self):
        d = tempfile.mkdtemp(prefix="skeinlab-krq-more-")
        self.addCleanup(shutil.rmtree, d, True)
        return d

    @staticmethod
    def pick(recs, kind):
        return [r for r in recs if r["statement"]["formal"].get("type") == kind]

    def orbit_pair(self, recs):
        rs = [r for r in self.pick(recs, "a6-matchings-rank-prediction") if r["statement"]["formal"]["t"] == 14]
        return [r for r in rs if r["kind"] == "conjecture"], [r for r in rs if r["kind"] == "computed"]

    def test_frozen_before_one_look(self):
        self.assertFalse(self.ctx.failures)
        conj, comp = self.orbit_pair(self.recs)
        self.assertEqual((len(conj), len(comp)), (1, 1))
        self.assertEqual(conj[0]["statement_id"], comp[0]["statement_id"])
        self.assertEqual(conj[0]["statement"]["formal"]["rank"], 114114)
        looks = [e for e in read_log(self.ctx.log_path) if e["event"] == "look"]
        mine = [e for e in looks if e["queries"] == [conj[0]["id"]]]
        self.assertEqual((len(looks), len(mine)), (2, 1))           # A6-R4's look, and this one
        self.assertEqual(mine[0]["split"], comp[0]["evidence"]["split"])
        self.assertLess(self.recs.index(conj[0]), self.recs.index(comp[0]))
        e = comp[0]["evidence"]
        self.assertEqual((comp[0]["gives"], e["rank"], e["kernel_dimension"], e["types"], e["route"]),
                         ("yes", 114114, 21021, 15, "orbit quotient"))

    def test_a_second_look_is_refused(self):
        """A new store with a log that already holds this split's look (and no other): the test is refused."""
        split = self.orbit_pair(self.recs)[1][0]["evidence"]["split"]
        d = self.scratch()
        with open(self.ctx.log_path, encoding="utf-8") as fh:
            kept = [line for line in fh if split in line]
        self.assertEqual(len(kept), 2)                              # created, look
        with open(os.path.join(d, "holdout_log.jsonl"), "w", encoding="utf-8", newline="\n") as fh:
            fh.writelines(kept)
        with self.assertRaisesRegex(HoldoutError, split + " was already looked at"):
            run_stage_tests(d, {})

    def test_controls(self):
        ctl = {r["statement"]["formal"]["t"]: r for r in self.pick(self.recs, "a6-krylov-orbit-control")}
        a4 = {r["statement"]["formal"]["t"] for r in self.pick(self.recs, "matrix-rank")}
        self.assertEqual(set(ctl), a4 | {8, 10, 12})
        for t, r in ctl.items():
            self.assertEqual((r["gives"], r["evidence"]["rank"]), ("yes", run_all.cln_rank(t)[0]), t)
            known = t in run_all.KRQ_KNOWN_T["small"]
            self.assertEqual(r["rests_on"], [] if known else [r["evidence"]["expected_claim"]])
            self.assertEqual("known value" in r["statement"]["formal"]["against"], known)

    def test_the_lemma_is_gated_and_assumes_lemma_kr(self):
        """Without a gate entry the lemma is a conjecture and the tested prediction reads unknown. With a stand-in
        review of Lemma KR-Q alone, both still read unknown, since Lemma KR is an assumption. With both, they read yes."""
        kr, = self.pick(self.recs, "a6-krylov-rank-lemma")
        lem, = self.pick(self.recs, "a6-krylov-orbit-lemma")
        comp = self.orbit_pair(self.recs)[1][0]
        self.assertEqual((lem["kind"], lem["gives"], lem["assumptions"]),
                         ("conjecture", "unknown", [kr["statement_id"]]))
        self.assertIn("awaits its independent review", lem["evidence"]["stop"])
        self.assertEqual(comp["assumptions"], [lem["statement_id"]])
        self.assertEqual(sorted(lem["evidence"]["bound"]),
                         sorted([stagekit.CODE_KEY, stagekit.INPUTS_KEY, run_all.KRQ_LEMMA_FILE]))
        self.assertEqual(lem["evidence"]["reads"]["inputs"][run_all.KRQ_LEMMA_FILE],
                         file_sha256(os.path.join(run_all.ROOT, *run_all.KRQ_LEMMA_FILE.split("/"))))
        ids = {"A6:" + run_all.KRQ_SCOPE: lem["evidence"]["bound"], "A6:" + run_all.A6R4_SCOPE: kr["evidence"]["bound"]}
        sid, csid = lem["statement_id"], comp["statement_id"]
        for wanted, reading in ((["A6:" + run_all.KRQ_SCOPE], "unknown"), (sorted(ids), "yes")):
            recs, _ = run_stage_tests(self.scratch(), gate_stand_in.harvest([(i, ids[i]) for i in wanted]))
            self.assertEqual([r["kind"] for r in recs if r["statement_id"] == sid], ["proof"])
            reader = StatusReader(recs)
            self.assertEqual((reader.read_statement(sid).value, reader.read_statement(csid).value), (reading, reading))

    def test_the_other_lemmas_inputs_do_not_move(self):
        """The orbit test runs last, so Lemma KR's inputs hold neither file of card 0007 (its gate entry stays valid)."""
        kr, = self.pick(self.recs, "a6-krylov-rank-lemma")
        self.assertFalse({run_all.KRQ_LEMMA_FILE, run_all.KRQ_PREDICTION_FILE} & set(kr["evidence"]["reads"]["inputs"]))

    def test_a_refused_certificate_reads_unknown_never_no(self):
        real = KQ.propose_krylov_orbit

        def bad(t):
            a, counts, q = real(t)
            return (a, counts, (q[0], q[1] + 1) + q[2:]) if t == 14 else (a, counts, q)

        with mock.patch.object(KQ, "propose_krylov_orbit", bad):
            recs, ctx = run_stage_tests(self.scratch(), {})
        comp = self.orbit_pair(recs)[1][0]
        self.assertEqual(comp["gives"], "unknown")
        self.assertIn("K: nonzero quotient Krylov residual", comp["evidence"]["stop"])
        self.assertEqual(len(ctx.failures), 1)

    def test_a_rank_other_than_the_prediction_reads_no(self):
        """The comparison the look exists for: with a wrong prediction at t = 14 alone, the certified rank gives no."""
        real = run_all.cln_rank
        with mock.patch.object(run_all, "cln_rank", lambda t: (114113, []) if t == 14 else real(t)):
            recs, ctx = run_stage_tests(self.scratch(), {})
        comp = self.orbit_pair(recs)[1][0]
        self.assertEqual((comp["statement"]["formal"]["rank"], comp["evidence"]["rank"], comp["gives"]),
                         (114113, 114114, "no"))
        self.assertFalse(ctx.failures)

    def test_a_frozen_file_that_differs_stops_a_full_run_before_the_look(self):
        """The guard alone: at config full with a wrong frozen rank, the test stops before it freezes or looks. The
        controls are cut to the stored t, and the proposer is replaced, so nothing runs at t = 20."""
        d, recs, calls = self.scratch(), self.recs, []

        class Ctx:
            config, out, log_path = "full", d, os.path.join(d, "log.jsonl")
            failures = []

            class store:
                records, ids = [r for r in recs if r["statement"]["formal"]["type"] == "a6-krylov-rank-lemma"], set()

        with mock.patch.object(run_all, "krylov_orbit_lemma", lambda ctx, add, sid: ctx.store.records[0]["id"]), \
                mock.patch.object(run_all, "tagged", lambda add, tag: None), \
                mock.patch.object(Ctx, "add", None, create=True), \
                mock.patch.object(run_all, "KRQ_KNOWN_T", {"full": ()}), \
                mock.patch.object(KQ, "propose_krylov_orbit", lambda t: calls.append(t)), \
                mock.patch.object(run_all, "frozen_prediction", lambda: (20, 1)):
            with self.assertRaises(run_all.StageRefused):
                run_all.a6_orbit_rank_test(Ctx)
        self.assertEqual(calls, [])
        self.assertFalse(os.path.exists(Ctx.log_path))


if __name__ == "__main__":
    unittest.main()
