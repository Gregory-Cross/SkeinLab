"""Tests for card S1-R5 (Codex Q's review of S1-R4, 2026-12-16-CODEX-Q-SKEINLAB-S1-R4-REVIEW, with Claude A's decisions
on it). The threat model is unchanged: accidental drift, not a hostile author.

- Finding 1 (a revocation during the run published as yes) and what a yes certifies: Q's save points, a revocation
  at the report's entry (Q's late case), just before the final check and just after it. The first two are refused and
  publish nothing; the third is published, since a stored claim is history as of the run that wrote it, and the live
  reading (run_all.live_stale, python run_all.py --check, status.StatusReader(records, stale)) reads it unknown. The
  control, nothing revoked, reads yes both ways.
- Finding 2 (a partial input map permits reuse): Q's missing manifest member, reviews/gate.json dropped from the A6c
  entry, is refused by the entry's inputs digest, and with the digest recomputed by the proof's own read record
  (positive evidence); the intact tree passes the same checks.
- Finding 3 (data observed outside the stage log): a read at the dispatcher's import and one in main before the first
  stage are inputs of every Track A stage; in the dispatcher's stage code, Path.read_bytes, os.path.exists, a helper
  reaching a housekeeping function and an import inside a function are refused, beside util.read_bytes and
  util.exists accepted; a file opened other than through util while a stage runs is refused at run time (audit hook),
  in the dispatcher and in a stage's own interpreter, beside a tracked read accepted and recorded.
- Finding 4 (interpreter settings escape the key): the hash seed and the optimisation level are in every code version;
  the shipped definitions give the same output under seeds 1 and 2 and under -O, beside a control whose output does
  depend on the seed (so the comparison is not vacuous); run_all.py relaunches itself pinned.
- Finding 5 (damaged evidence ends the dispatcher): a damaged or unreadable gate file gives a bounded diagnostic and
  unknown, never an exception.
"""
import ast
import contextlib
import copy
import hashlib
import io
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest

import run_all
from skeinlab import stagekit, util
from skeinlab.dispatchwalk import dispatcher_refusal
from skeinlab.status import StatusReader
from skeinlab.util import canonical_json, loads_strict, module_closure
from tests import gate_stand_in
from tests.test_s1r4 import Copy, write          # Copy has no tests of its own

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
README, PLAN, LICENSE = (os.path.join(ROOT, n) for n in ("README.md", "PLAN.md", "LICENSE"))
TIMEOUT = 300


def quiet(argv):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = run_all.main(argv)
    return code, buf.getvalue()


def sha_of(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def tree_bytes(d):
    out = {}
    for base, _, files in os.walk(d):
        for f in files:
            p = os.path.join(base, f)
            out[os.path.relpath(p, d)] = sha_of(p)
    return out


def store(out):
    """(manifest, [(stage name, claim record)]) of the tree out."""
    with open(os.path.join(out, run_all.MANIFEST), encoding="utf-8") as fh:
        man = loads_strict(fh.read())
    claims = {}
    for rel in run_all.store_order():
        p = os.path.join(out, *rel.split("/"))
        if os.path.exists(p):
            with open(p, "rb") as fh:
                claims[rel] = fh.read().splitlines(keepends=True)
    return man, run_all.stage_records(man["stages"], claims)


def write_manifest(out, man):
    write(os.path.join(out, run_all.MANIFEST), canonical_json(man) + "\n")


@contextlib.contextmanager
def patched(**names):
    """run_all's names replaced within the block (the stage runners, publish, final_check and so on are looked up by
    name when called)."""
    saved = {n: getattr(run_all, n) for n in names}
    for n, v in names.items():
        setattr(run_all, n, v)
    try:
        yield
    finally:
        for n, v in saved.items():
            setattr(run_all, n, v)


@contextlib.contextmanager
def startup_reads():
    """Q's startup fixture, tracked: a read made while the dispatcher was imported (README.md, put in
    run_all.DISPATCHER_READS as that import would) and one made by main before the first stage (PLAN.md, inside
    take_lock). Every run of the end-to-end class runs within this block, so the gate values harvested from the first
    run cover both."""
    take, early = run_all.take_lock, run_all.DISPATCHER_READS

    def take_and_read(out, run_id):
        held = take(out, run_id)
        util.read_bytes(PLAN)
        return held

    with patched(take_lock=take_and_read, DISPATCHER_READS=list(early) + [(os.path.abspath(README), sha_of(README))]):
        yield


def a6c_proofs(pairs):
    return [rec for name, rec in pairs if name == "A6c" and rec.get("kind") == "proof"]


class SavePoints(unittest.TestCase):
    """Findings 1, 2 and 3 end to end, on the small configuration: one full run, then reruns from A6c with A6c's
    proofs reviewed at the values the first run bound (tests/gate_stand_in.py), revoked at one save point each."""

    @classmethod
    def setUpClass(cls):
        cls.dir = tempfile.mkdtemp(prefix="skeinlab-s1r5-")
        cls.first = os.path.join(cls.dir, "first")
        with startup_reads():
            cls.code_first, cls.text_first = quiet(["--config", "small", "--out", cls.first])
        cls.man_first, pairs = store(cls.first)
        cls.gate = gate_stand_in.harvest((r["evidence"]["proof_id"], r["evidence"]["bound"]) for r in a6c_proofs(pairs))
        real_stage, real_publish, real_final, real_report = (run_all.stage_a6c, run_all.publish, run_all.final_check,
                                                             run_all.build_report)

        def rerun(name, values, **names):
            out = os.path.join(cls.dir, name)
            shutil.copytree(cls.first, out)
            before = tree_bytes(out)
            with startup_reads(), gate_stand_in.reviewed(values), patched(**names):
                code, text = quiet(["--config", "small", "--out", out, "--stage", "A6c"])
            return out, before, code, text

        # just after the final check: published (history); the control reading is taken before the revocation
        cls.late_values, cls.late_seen = copy.deepcopy(cls.gate), {}

        def tracked_stage(ctx):
            real_stage(ctx)
            util.read_bytes(LICENSE)                # a tracked read inside the stage: an input, accepted

        def publish_after_revoking(work, out, run_id):
            cls.late_seen["control"] = run_all.live_stale(store(work)[1])
            cls.late_values.clear()                 # the revocation, after the final check, before the rename
            return real_publish(work, out, run_id)

        cls.late, _, cls.code_late, cls.text_late = rerun("late", cls.late_values, stage_a6c=tracked_stage,
                                                          publish=publish_after_revoking)
        # just before the final check, and at the report's entry (Q's late case): refused, nothing published
        before_values = copy.deepcopy(cls.gate)

        def final_after_revoking(work):
            before_values.clear()
            return real_final(work)

        cls.before = rerun("before", before_values, final_check=final_after_revoking)
        entry_values = copy.deepcopy(cls.gate)

        def report_after_revoking(*args, **kw):
            entry_values.clear()
            return real_report(*args, **kw)

        cls.entry = rerun("entry", entry_values, build_report=report_after_revoking)

        # a file opened other than through util while the stage runs: refused at run time
        def opening_stage(ctx):
            real_stage(ctx)
            pathlib.Path(LICENSE).read_bytes()

        cls.opened = rerun("opened", {}, stage_a6c=opening_stage)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.dir, True)

    def test_the_first_run_and_its_gate(self):
        self.assertEqual(self.code_first, 0, self.text_first[-2000:])
        self.assertEqual(sorted(self.gate), ["A6:lemma:factorisation:perfect-codes",
                                             "A6:proof:realisability:perfect-codes:every-k"])

    def test_startup_reads_are_inputs_of_every_track_a_stage(self):
        """Finding 3, Q's startup fixture: a read at the dispatcher's import, and one in main before the first stage,
        are inputs of every Track A stage and of the key of every proof written after them; B1's own interpreter never
        ran the dispatcher, so they are not its inputs."""
        marks = {"README.md": sha_of(README), "PLAN.md": sha_of(PLAN)}
        for s in self.man_first["stages"]:
            got = {rel: s["inputs"].get(rel) for rel in marks}
            self.assertEqual(got, {rel: None for rel in marks} if s["name"] in run_all.WORKERS else marks, s["name"])
        for rec in a6c_proofs(store(self.first)[1]):
            self.assertLessEqual(set(marks.items()), set(rec["evidence"]["reads"]["inputs"].items()))

    def test_the_startup_window_spans_the_dispatchers_import(self):
        """DISPATCHER_READS is taken over every statement of run_all.py's top level after util is imported (before the
        package's modules) and before the command-line entry."""
        with open(run_all.__file__, encoding="utf-8") as fh:
            body = ast.parse(fh.read()).body
        names = [(i, t.id) for i, st in enumerate(body) if isinstance(st, ast.Assign) for t in st.targets
                 if isinstance(t, ast.Name)]
        begin = [i for i, n in names if n == "_DISPATCHER_BEGIN"][0]
        reads = [i for i, n in names if n == "DISPATCHER_READS"][0]
        first_package = min(i for i, st in enumerate(body) if isinstance(st, (ast.Import, ast.ImportFrom))
                            and (getattr(st, "module", None) or "").startswith("skeinlab")
                            and not any(a.name in ("opens_mark", "read_mark") for a in st.names))
        self.assertLess(begin, first_package)
        self.assertEqual([type(st).__name__ for st in body[reads + 1:]], ["Assign", "Assign", "If"])

    def test_a_tracked_read_in_the_stage_is_an_input(self):
        self.assertEqual(self.code_late, 0, self.text_late[-2000:])
        entry = [s for s in store(self.late)[0]["stages"] if s["name"] == "A6c"][0]
        self.assertEqual(entry["inputs"].get("LICENSE"), sha_of(LICENSE))

    def test_an_open_other_than_through_util_is_refused(self):
        out, before, code, text = self.opened
        self.assertEqual(code, 2, text[-2000:])
        self.assertIn("stage A6c opened " + os.path.normcase(LICENSE) + " other than through util", text)
        self.assertEqual(tree_bytes(out), before)

    def test_a_revocation_at_the_reports_entry_is_not_published(self):
        """Q's late case (exit 0 and yes under S1-R4)."""
        out, before, code, text = self.entry
        self.assertEqual(code, 2, text[-2000:])
        self.assertIn("would not read yes now (" + stagekit.GATE_FILE + " no longer holds the entry", text)
        self.assertIn(out + " is unchanged", text)
        self.assertEqual(tree_bytes(out), before)

    def test_a_revocation_just_before_the_final_check_is_not_published(self):
        out, before, code, text = self.before
        self.assertEqual(code, 2, text[-2000:])
        self.assertIn("would not read yes now (" + stagekit.GATE_FILE + " no longer holds the entry", text)
        self.assertEqual(tree_bytes(out), before)

    def test_a_revocation_just_after_the_final_check_is_history_read_live(self):
        """Published, as of the run that wrote it; the live reading sees the revocation. The control (the same tree,
        nothing revoked) reads yes both ways."""
        self.assertEqual(self.code_late, 0, self.text_late[-2000:])
        self.assertEqual(self.late_seen["control"], {})
        man, pairs = store(self.late)
        records = [rec for _, rec in pairs]
        proofs = a6c_proofs(pairs)
        self.assertEqual(len(proofs), 2)
        stored, tree = StatusReader(records), tree_bytes(self.late)
        for rec in proofs:
            self.assertEqual(rec["gives"], "yes")
            self.assertEqual(stored.read_claim(rec["id"]).value, "yes")
        with gate_stand_in.reviewed(copy.deepcopy(self.gate)):              # the control
            self.assertEqual(run_all.live_stale(pairs), {})
            self.assertEqual(quiet(["--check", "--out", self.late])[0], 0)
        with gate_stand_in.reviewed({}):                                     # revoked
            stale = run_all.live_stale(pairs)
            self.assertEqual(sorted(stale), sorted(rec["id"] for rec in proofs))
            for why in stale.values():
                self.assertIn(stagekit.GATE_FILE + " no longer holds the entry the run read", why)
            live = StatusReader(records, stale)
            for rec in proofs:
                self.assertEqual(live.read_claim(rec["id"]).value, "unknown")
            report = os.path.join(self.dir, "live-report.md")
            code, text = quiet(["--check", "--out", self.late, "--report", report])
            self.assertEqual(code, 1, text)
            self.assertIn("proof A6:lemma:factorisation:perfect-codes (stage A6c): stored yes; now unknown (live: ", text)
            with open(report, encoding="utf-8") as fh:
                self.assertIn("Live reading (card S1-R5)", fh.read())
        self.assertEqual(tree_bytes(self.late), tree)                       # --check wrote nothing in the tree

    def test_a_missing_manifest_member_is_refused(self):
        """Finding 2, Q's post case: reviews/gate.json dropped from the A6c entry's inputs."""
        d = os.path.join(self.dir, "member")
        shutil.copytree(self.late, d)
        upto = run_all.STAGES.index("B1")
        versions = {n: run_all.stage_version(n) for n in run_all.STAGES}

        def checks():
            kept_claims, _, kept = run_all.check_reuse(d, "small", upto)
            run_all.check_versions(kept, versions, run_all.proof_stages(kept, kept_claims))
            run_all.check_kept_proofs(kept, kept_claims)

        man = store(d)[0]
        entry = [s for s in man["stages"] if s["name"] == "A6c"][0]
        self.assertIn(stagekit.GATE_FILE, entry["inputs"])
        with gate_stand_in.reviewed({}):
            checks()                                                 # the control: the intact tree passes
            del entry["inputs"][stagekit.GATE_FILE]
            write_manifest(d, man)                                   # the digest kept: refused by it
            with self.assertRaises(run_all.StageRefused) as cm:
                checks()
            self.assertIn("A6c: its recorded inputs do not match their recorded SHA-256", str(cm.exception))
            code, text = quiet(["--config", "small", "--out", d, "--stage", "B1"])
            self.assertEqual(code, 2, text)
            entry["inputs_sha256"] = util.sha256_of_obj(entry["inputs"])
            write_manifest(d, man)                                   # the digest recomputed: refused by the record
            with self.assertRaises(run_all.StageRefused) as cm:
                checks()
            self.assertIn("its recorded inputs do not hold " + stagekit.GATE_FILE + " as its proof", str(cm.exception))
            code, text = quiet(["--config", "small", "--out", d, "--stage", "B1"])
            self.assertEqual(code, 2, text)
            self.assertIn("do not hold " + stagekit.GATE_FILE, text)

    def test_a_proof_record_needs_positive_evidence(self):
        """Finding 2: each part of the read record is required; the record as written passes."""
        rec = a6c_proofs(store(self.late)[1])[0]
        self.assertIsNone(stagekit.proof_record_refusal(rec))
        g = stagekit.GATE_FILE
        cases = {
            "holds no read record": lambda ev: ev.pop("reads"),
            "does not show " + g + " observed": lambda ev: ev["reads"]["gate"].pop(g),
            "lacks the review file": lambda ev: ev.update(gate_review={}),
            "lacks the review file its": lambda ev: ev["gate_review"].update(
                {gate_stand_in.STAND_IN_FILE: "0" * 64}),
            "lacks a proof file": lambda ev: ev.update(proof_files=[]),
            "holds one other than the one bound": lambda ev: ev["bound"].update({ev["proof_files"][0]: "0" * 64}),
            "not the set of inputs it was gated on": lambda ev: ev["reads"]["inputs"].update({"extra.txt": "0" * 64}),
            # card S1-R6: reads are told apart by who made them; the gate reader reads only under reviews/
            "holds a gate read outside": lambda ev: ev["reads"]["gate"].update({"extra.txt": "0" * 64}),
        }
        for want, change in cases.items():
            bad = copy.deepcopy(rec)
            change(bad["evidence"])
            self.assertIn(want, str(stagekit.proof_record_refusal(bad)), want)

    def test_a_dispatcher_whose_code_fails_its_check_is_refused(self):
        with patched(DISPATCHER_CODE_REFUSAL="run_all.py line 1: a test refusal"):
            code, text = quiet(["--config", "small", "--out", os.path.join(self.dir, "refused"), "--stage", "A6c"])
        self.assertEqual(code, 2)
        self.assertIn("a stage's code cannot be bound: run_all.py line 1: a test refusal", text)


class DispatcherCode(unittest.TestCase):
    """Finding 3, Q's direct and exists fixtures, statically: run_all.py's stage code, with one line added at the start
    of stage_a6c, against dispatchwalk.dispatcher_refusal; the shipped file passes."""

    @classmethod
    def setUpClass(cls):
        with open(run_all.__file__, encoding="utf-8") as fh:
            cls.source = fh.read()

    def check(self, line, where="def stage_a6c(ctx):\n"):
        self.assertIn(where, self.source)
        text = self.source.replace(where, where + "    " + line + "\n", 1)
        return dispatcher_refusal(text, run_all.HOUSEKEEPING, run_all.ROOT)

    def test_the_shipped_dispatcher_passes(self):
        self.assertIsNone(run_all.DISPATCHER_CODE_REFUSAL)
        self.assertIsNone(dispatcher_refusal(self.source, run_all.HOUSEKEEPING, run_all.ROOT))

    def test_untracked_reads_are_refused_beside_tracked_ones(self):
        pairs = [   # (untracked, tracked control)
            ("Path(ROOT).joinpath('choice').read_bytes()", "read_bytes(os.path.join(ROOT, 'choice'))"),
            ("os.path.exists(os.path.join(ROOT, 'choice'))", "exists(os.path.join(ROOT, 'choice'))"),
            ("open(os.path.join(ROOT, 'choice')).read()", "read_bytes(os.path.join(ROOT, 'choice'))"),
            ("input_unchanged(os.path.join(ROOT, 'choice'), 'absent')", "exists(os.path.join(ROOT, 'choice'))"),
            ("peek_exists(os.path.join(ROOT, 'choice'))", "exists(os.path.join(ROOT, 'choice'))"),
            ("getattr(os, 'listdir')(ROOT)", "ST.pc_states(2)"),
            ("os.environ.get('CHOICE')", "os.path.join(ROOT, 'choice')"),
            ("import pathlib", "ST.pc_states(2)"),
        ]
        for untracked, tracked in pairs:
            self.assertIsNotNone(self.check(untracked), untracked)
            self.assertIsNone(self.check(tracked), tracked)

    def test_a_helper_reaching_a_raw_check_is_refused(self):
        """Q: a call through a helper escaped S1-R4's top-level check. Naming a housekeeping function anywhere in stage
        code is refused, so a helper cannot reach one."""
        helper = "def choice_helper():\n    return input_unchanged(os.path.join(ROOT, 'choice'), 'absent')\n\n\n"
        text = self.source.replace("def stage_a6c(ctx):\n", helper + "def stage_a6c(ctx):\n    choice_helper()\n", 1)
        self.assertIn("names the housekeeping function input_unchanged",
                      dispatcher_refusal(text, run_all.HOUSEKEEPING, run_all.ROOT))

    def test_every_housekeeping_function_exists(self):
        self.assertIn("are not top-level functions", dispatcher_refusal(self.source, run_all.HOUSEKEEPING +
                                                                        ("no_such_function",), run_all.ROOT))


class AuditHook(unittest.TestCase):
    """Finding 3 at run time: the audit hook's log of repository files opened other than through util."""

    def test_an_open_is_logged_and_a_util_read_is_not(self):
        mark = util.opens_mark()
        util.read_bytes(LICENSE)
        self.assertEqual(util.opens_since(mark), [])
        pathlib.Path(LICENSE).read_bytes()
        self.assertEqual(util.opens_since(mark), [os.path.normcase(LICENSE)])

    def test_foreign_opens_leaves_out_the_output_kept_code_and_the_bytecode_prefix(self):
        out = tempfile.mkdtemp(prefix="skeinlab-s1r5-out-")
        self.addCleanup(shutil.rmtree, out, True)
        kept = os.path.normcase(os.path.abspath(run_all.__file__))
        inside = os.path.normcase(os.path.join(out, "x.json"))
        paths = [inside, kept, os.path.normcase(LICENSE), os.path.normcase(LICENSE)]
        if sys.pycache_prefix:
            paths.append(os.path.normcase(os.path.join(os.path.abspath(sys.pycache_prefix), "a.pyc")))
        self.assertEqual(stagekit.foreign_opens(out, paths), [os.path.normcase(LICENSE)])


TOY_STAGE = ("from .stagerun import run\n\nCOMMAND = \"@PRE@import skeinlab.stage_toy as w; w.main()\"\n\n\n"
             "def body(ctx):\n    pass\n\n\ndef main():\n    run(\"toy\", COMMAND, (\"skeinlab/stage_toy.py\",), body)\n")


class StageInterpreterOpens(Copy):
    """Finding 3 in a stage's own interpreter: a file opened before the stage's body by code the module walker does not
    see (the command) is refused; the same file read through util is accepted and recorded."""

    def worker(self, pre):
        self.put("skeinlab/stage_toy.py", TOY_STAGE.replace("@PRE@", pre))
        self.put("choice.txt", "1\n")
        out = os.path.join(self.dir, "out")
        os.makedirs(out, exist_ok=True)
        result = os.path.join(out, "worker-toy.json")
        if os.path.exists(result):
            os.remove(result)
        req = {"stage": "toy", "config": "small", "out": out, "store": os.path.join(out, "claims", "toy.jsonl"),
               "prior": [], "fresh": True, "log": os.path.join(out, "holdout_log.jsonl"), "command": "test",
               "result": result}
        p = subprocess.run([sys.executable] + stagekit.WORKER_FLAGS +
                           ["-c", pre + "import skeinlab.stage_toy as w; w.main()", canonical_json(req)],
                           cwd=self.dir, capture_output=True, text=True, timeout=TIMEOUT, env=stagekit.pinned_env())
        res = None
        if os.path.exists(result):
            with open(result, encoding="utf-8") as fh:
                res = loads_strict(fh.read())
        return p.returncode, res, p.stdout + p.stderr

    def test_an_open_in_the_stage_interpreter_is_refused_beside_a_tracked_read(self):
        path = os.path.join(self.dir, "choice.txt").replace("\\", "/")
        code, res, text = self.worker("import skeinlab.util as u; u.read_bytes('" + path + "'); ")
        self.assertEqual(code, 0, text)
        self.assertEqual(res["inputs"].get("choice.txt"), sha_of(os.path.join(self.dir, "choice.txt")))
        code, res, text = self.worker("import skeinlab.util as u; open('" + path + "').read(); ")
        self.assertEqual((code, sorted(res)), (2, ["refused"]), text)
        self.assertIn("stage toy opened " + os.path.normcase(os.path.join(self.dir, "choice.txt")) +
                      " other than through util", res["refused"])


class DamagedGate(Copy):
    """Finding 5: a damaged or unreadable gate file gives a bounded diagnostic, every proof reads unknown, and a stored
    yes reads unknown live; nothing raises."""

    def setUp(self):
        super().setUp()
        self.put("proof.md", "the proof\n")

    def yes_record(self, k):
        """A proof that reads yes, reviewed on disk (a review file quoting its key, and the gate file)."""
        def bound_now():
            ctx = k.Ctx("small", os.path.join(self.dir, "out"), None, None, "a" * 64, "test", 0)
            return ctx, k.gate_bound(ctx, {"proof.md": k.file_sha256(os.path.join(self.dir, "proof.md"))})

        _, b = bound_now()
        rel = "reviews/REVIEW-T.md"
        self.put(rel, "- " + k.gate_line("T:p", b) + "\n")
        self.put(k.GATE_FILE, canonical_json({"reviews": {rel: sha_of(os.path.join(self.dir, *rel.split("/")))},
                                              "proofs": {"T:p": {k.CODE_KEY: b[k.CODE_KEY], k.INPUTS_KEY: b[k.INPUTS_KEY],
                                                                 "review": rel}}}) + "\n")
        ctx, b = bound_now()
        ev, same = k.proof_evidence(ctx, "m", "r", b, {"proof.md": b["proof.md"]}, {}, {}, "T:p", files=["proof.md"])
        self.assertTrue(same)
        return {"id": "c", "kind": "proof", "gives": "yes", "evidence": ev}, ctx

    def test_damaged_gate_files_read_unknown_with_a_bounded_diagnostic(self):
        k, = self.fresh("stagekit")
        rec, ctx = self.yes_record(k)
        self.assertIsNone(k.proof_staleness(rec, ctx.version, lambda rel, mark: None))       # the control
        sha = "a" * 64
        damaged = {
            "partial": b"{",
            "encoding": b"\xff\xfe{}",
            "list review": canonical_json({"reviews": {"reviews/R.md": sha}, "proofs": {
                "T:p": {k.CODE_KEY: sha, k.INPUTS_KEY: sha, "review": ["reviews/R.md"]}}}).encode(),
            "empty": b"{}",
            "outside reviews": canonical_json({"reviews": {"R.md": sha}, "proofs": {}}).encode(),
            "itself": canonical_json({"reviews": {k.GATE_FILE: sha}, "proofs": {}}).encode(),
            "float": b"{\"reviews\": {}, \"proofs\": {}, \"x\": 1.5}",
            "deep": b"[" * 200000,
            "long": b"{\"" + b"x" * 5000,
        }
        for name, data in damaged.items():
            with open(os.path.join(self.dir, *k.GATE_FILE.split("/")), "wb") as fh:
                fh.write(data)
            data_read, problem = k.gate_index()
            self.assertEqual(data_read, {"reviews": {}, "proofs": {}}, name)
            self.assertTrue(problem.startswith(k.GATE_FILE + " is damaged: "), (name, problem))
            self.assertLessEqual(len(problem), len(k.GATE_FILE + " is damaged: ") + k.DIAGNOSTIC_CHARS + 3, name)
            self.assertEqual(k.gate_entry("T:p"), (None, {}, problem), name)
            self.assertEqual(k.proof_staleness(rec, ctx.version, lambda rel, mark: None), problem, name)
            c = k.Ctx("small", os.path.join(self.dir, "out"), None, None, "a" * 64, "test", 0)
            b = k.gate_bound(c, {"proof.md": k.file_sha256(os.path.join(self.dir, "proof.md"))})
            ev, same = k.proof_evidence(c, "m", "r", b, {"proof.md": b["proof.md"]}, {}, {}, "T:p", files=["proof.md"])
            self.assertFalse(same, name)
            self.assertEqual(ev["stop"], "re-review: " + problem + " (card S1-R4)", name)

    def test_an_unreadable_gate_file_reads_unknown(self):
        k, = self.fresh("stagekit")
        rec, ctx = self.yes_record(k)
        gate = os.path.join(self.dir, *k.GATE_FILE.split("/"))
        os.remove(gate)
        os.makedirs(gate)                       # it exists, and opening it fails (an OSError)
        data, problem = k.gate_index()
        self.assertTrue(problem.startswith(k.GATE_FILE + " is damaged: "), problem)
        self.assertEqual(k.proof_staleness(rec, ctx.version, lambda rel, mark: None), problem)

    def test_gate_values_from_the_caller_are_refused(self):
        k, = self.fresh("stagekit")
        ctx = k.Ctx("small", os.path.join(self.dir, "out"), None, None, "a" * 64, "test", 0)
        b = k.gate_bound(ctx, {"proof.md": k.file_sha256(os.path.join(self.dir, "proof.md"))})
        with self.assertRaises(k.StageRefused) as cm:
            k.proof_evidence(ctx, "m", "r", b, b, {}, {}, "T:p", files=["proof.md"])
        self.assertIn("never from the caller", str(cm.exception))


SEED_PROBE = r'''
import hashlib, json, sys
sys.path.insert(0, sys.argv[1])
from skeinlab import states as ST
from skeinlab.census import census_record, enumerate_census
from skeinlab.stagekit import named_version
shipped = []
for name in ("hamiltonian-cycles", "maximal-independent-sets", "perfect-codes"):
    states, w, _ = ST.target(name)
    for k in (1, 2, 3):
        s = states(k)
        shipped.append(repr(([ST.state_text(name, x) for x in s], w(k, s))))
shipped.append(census_record(2, 5, enumerate_census(2, 5))["sha256"])
control = list({"s" + str(i) for i in range(40)})
print(json.dumps({"version": named_version("d" * 64),
                  "shipped": hashlib.sha256(repr(shipped).encode()).hexdigest(),
                  "control": hashlib.sha256(repr(control).encode()).hexdigest()}))
'''


class Interpreter(unittest.TestCase):
    """Finding 4: the hash seed and the optimisation level, the key, and the launcher."""

    def probe(self, seed, flags=()):
        env = dict(stagekit.pinned_env(), PYTHONHASHSEED=seed)
        p = subprocess.run([sys.executable, "-B"] + list(flags) + ["-c", SEED_PROBE, ROOT], cwd=ROOT, env=env,
                           capture_output=True, text=True, timeout=TIMEOUT)
        self.assertEqual(p.returncode, 0, p.stderr)
        return loads_strict(p.stdout)

    def test_the_seed_and_optimisation_are_in_the_key_and_the_shipped_definitions_do_not_depend_on_them(self):
        """Claude A's ask: beside the comparison where the seed differs and the outputs match (the shipped definitions)
        is one where they differ (a set of strings listed in iteration order), so the comparison is not vacuous."""
        runs = {"0": self.probe("0"), "0 again": self.probe("0"), "1": self.probe("1"), "2": self.probe("2"),
                "0 -O": self.probe("0", ["-O"])}
        self.assertEqual(runs["0"], runs["0 again"])                                        # same settings, same key
        self.assertEqual(len({r["version"] for n, r in runs.items() if n != "0 again"}), 4)   # each setting its own
        self.assertEqual(len({r["shipped"] for r in runs.values()}), 1)                    # outputs match
        self.assertNotEqual(runs["1"]["control"], runs["2"]["control"])                    # the control differs

    def launch(self, flags, env):
        out = os.path.join(tempfile.mkdtemp(prefix="skeinlab-s1r5-"), "none")
        self.addCleanup(shutil.rmtree, os.path.dirname(out), True)
        p = subprocess.run([sys.executable, "-B"] + flags + [os.path.join(ROOT, "run_all.py"), "--check", "--out", out],
                           cwd=ROOT, env=env, capture_output=True, text=True, timeout=TIMEOUT)
        return p.returncode, p.stdout + p.stderr, out

    def test_the_launcher_runs_pinned(self):
        for flags, env in (([], stagekit.pinned_env()), ([], dict(stagekit.pinned_env(), PYTHONHASHSEED="7")),
                           (["-O"], dict(stagekit.pinned_env(), PYTHONHASHSEED="7", PYTHONVERBOSE=""))):
            code, text, out = self.launch(flags, env)
            self.assertEqual(code, 2, text)
            self.assertIn("live reading of " + out + " (hash seed 0, optimisation 0)", text)
            self.assertIn("REFUSED: no " + run_all.MANIFEST + " in " + out, text)
        code, text, _ = self.launch([], dict(stagekit.pinned_env(), PYTHONHASHSEED="7", SKEINLAB_PINNED_START="1"))
        self.assertEqual(code, 2, text)
        self.assertIn("though it was started pinned", text)

    def test_the_pinned_environment(self):
        env = stagekit.pinned_env()
        self.assertEqual(env["PYTHONHASHSEED"], stagekit.PINNED_SEED)
        self.assertEqual([k for k in env if k.upper().startswith("PYTHON")], ["PYTHONHASHSEED"])
        self.assertEqual(stagekit.pinned_interpreter()["hash_seed"], stagekit.PINNED_SEED)
        self.assertEqual(stagekit.pinned_interpreter()["utf8_mode"], stagekit.PINNED_UTF8)         # card D8-2


class ModuleWalker(unittest.TestCase):
    def test_every_package_module_passes_the_walker(self):
        mods = sorted(n for n in os.listdir(os.path.join(ROOT, "skeinlab")) if n.endswith(".py"))
        self.assertGreater(len(mods), 20)
        for m in mods:
            module_closure(ROOT, ["skeinlab/" + m])


if __name__ == "__main__":
    unittest.main()
