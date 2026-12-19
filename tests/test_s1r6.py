"""Tests for card S1-R6 (Codex Q's scoped recheck of S1-R5, 2026-12-16-CODEX-Q-SKEINLAB-S1-R5-RECHECK, and Claude A's
request that every new refusal have a permanent negative test beside a passing control, so that each is seen to fire
for its own reason). The threat model is unchanged: accidental drift, not a hostile author.

- Finding 1 (the live reading checked only the stages the manifest listed): Q's table through the unmodified command
  on a scratch copy of the repository: approved, revoked, the last stage (B1) dropped from the manifest, a manifest
  {}, a truncated manifest, and the manifest restored. Dropping the last stage, and dropping a stage in the middle, are
  separate tests; a line after the last recorded segment of a store file or of the look log, and a store file no stage
  claims, are refused, beside the intact tree read as stored. The last check before a publish reads the tree the same
  way (run_all.final_check).
- Finding 2 (two A6 extensions kept yes after an answer changed): Q's alias, `from os.path import exists as has_file`,
  and the other ways one name can denote another (a module name, an alias of an import, a private name, a re-export,
  getattr, a global statement, a rebinding), each refused in the dispatcher's stage code beside a control that passes;
  in a package module, a refused, private or gate reader's name read through an alias or a module name (card S1-R7:
  the global, nonlocal and class-scope refusals are the dispatcher's alone; the package's walker refuses at the
  import); and Q's review_data, a data file read under reviews/, which is now bound by the proof's key beside the gate
  reader's own reads, which are not.
- Finding 3 (unreadable evidence escaped as a traceback): each damaged input through the outer command (the manifest
  truncated, a review file or the gate file replaced by a folder, the B1 worker module renamed, a proof's input
  replaced by a folder) gives exit 2 for an unreadable tree and an explained unknown (exit 1) for a stored yes whose
  evidence cannot be had, and never a traceback.
- Finding 4 (a live report overwrote history): a destination inside the published tree, beside it, inside the
  repository, through a junction, or a second hard link to a file in the tree is refused before anything is written,
  beside an external report written with the tree unchanged.
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

import run_all
from skeinlab import stagekit
from skeinlab.dispatchwalk import dispatcher_refusal
from skeinlab.util import canonical_json
from tests.test_s1r4 import Copy, as_reviewed, write          # Copy has no tests of its own

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TIMEOUT = 900
COPIED_DIRS = ("skeinlab", "handoffs")
COPIED_FILES = ("run_all.py", "PLAN.md", "README.md")
REVIEW = "reviews/fixture.md"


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


def read(path):
    with open(path, "rb") as fh:
        return fh.read()


def put_bytes(path, data):
    with open(path, "wb") as fh:
        fh.write(data)


def pinned_versions():
    """Card A6-R4-R1: {stage: code version} as a run computes it, from an interpreter started in the repository with
    every PYTHON variable dropped, the hash seed 0 and stagekit.PINNED_FLAGS, as the launcher pins it (Track A's
    code version names the interpreter it runs in, and this test process's hash seed is not pinned)."""
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("PYTHON")}
    env["PYTHONHASHSEED"] = "0"
    code = "import json, run_all; print(json.dumps({n: run_all.stage_version(n) for n in run_all.STAGES}))"
    p = subprocess.run([sys.executable] + stagekit.PINNED_FLAGS + ["-c", code], cwd=ROOT, capture_output=True,
                       timeout=TIMEOUT, env=env)
    assert p.returncode == 0, p.stderr.decode("utf-8", "replace")
    return json.loads(p.stdout.decode("utf-8"))


def cli(root, *args):
    """The unmodified command in the scratch repository root: {rc, proofs, yes, stale, out, err} (proof lines counted
    as Q's live.py counts them). Every PYTHON variable is dropped and the hash seed set to 2: the launcher pins it."""
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("PYTHON")}
    env["PYTHONHASHSEED"] = "2"
    p = subprocess.run([sys.executable, "-B", "run_all.py"] + list(args), cwd=root, capture_output=True,
                       timeout=TIMEOUT, env=env)
    out, err = p.stdout.decode("utf-8", "replace"), p.stderr.decode("utf-8", "replace")
    rows = [x for x in out.splitlines() if x.startswith("proof ")]
    return {"rc": p.returncode, "proofs": len(rows), "yes": sum("stored yes" in x for x in rows),
            "stale": sum("now unknown" in x for x in rows), "out": out, "err": err}


class LiveCLI(unittest.TestCase):
    """Findings 1, 3 and 4 through the command, on a scratch copy of the repository (the code, PLAN.md, README.md and
    handoffs/) with a real reviews/gate.json approving the nine B1 proofs at the keys a first small run bound, as Q's
    live.py does; then a second small run, whose B1 proofs read yes as stored."""

    @classmethod
    def setUpClass(cls):
        cls.dir = tempfile.mkdtemp(prefix="skeinlab-s1r6-")
        cls.root = os.path.join(cls.dir, "repo")
        os.makedirs(cls.root)
        for sub in COPIED_DIRS:
            shutil.copytree(os.path.join(ROOT, sub), os.path.join(cls.root, sub),
                            ignore=shutil.ignore_patterns("__pycache__"))
        for name in COPIED_FILES:
            shutil.copyfile(os.path.join(ROOT, name), os.path.join(cls.root, name))
        # card A6-R4: and reviews/ as the repository has it (the real gate, once one exists), so that the first run's
        # inputs are the repository's own files, as test_the_last_check_reads_the_tree_whole reads them in this process
        if os.path.isdir(os.path.join(ROOT, "reviews")):
            shutil.copytree(os.path.join(ROOT, "reviews"), os.path.join(cls.root, "reviews"))
        cls.ext = os.path.join(cls.dir, "external")             # outside the repository copy
        os.makedirs(cls.ext)
        cls.out = os.path.join(cls.root, "small")
        first = cli(cls.root, "--config", "small", "--out", cls.out)
        assert first["rc"] == 0, first["out"][-2000:] + first["err"][-2000:]
        cls.unreviewed = os.path.join(cls.dir, "unreviewed")    # the first run's tree, nothing of the fixture approved
        shutil.copytree(cls.out, cls.unreviewed)
        cls.keys = {}
        for line in read(os.path.join(cls.out, "claims", "B1.jsonl")).splitlines():
            rec = json.loads(line)
            if rec["kind"] == "proof":
                ev = rec["evidence"]
                cls.keys[ev["proof_id"]] = {k: ev["bound"][k] for k in (stagekit.CODE_KEY, stagekit.INPUTS_KEY)}
                cls.b1_inputs = sorted(ev["reads"]["inputs"])
        assert len(cls.keys) == 9, cls.keys
        os.makedirs(os.path.join(cls.root, "reviews"), exist_ok=True)
        cls.approve()
        second = cli(cls.root, "--config", "small", "--out", cls.out)
        assert second["rc"] == 0, second["out"][-2000:] + second["err"][-2000:]
        cls.manifest = read(os.path.join(cls.out, run_all.MANIFEST))

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.dir, True)

    @classmethod
    def approve(cls):
        lines = ["TEST ONLY"] + [stagekit.gate_line(pid, v) for pid, v in sorted(cls.keys.items())]
        raw = ("\n".join(lines) + "\n").encode("utf-8")
        put_bytes(os.path.join(cls.root, *REVIEW.split("/")), raw)
        gate = {"reviews": {REVIEW: hashlib.sha256(raw).hexdigest()},
                "proofs": {p: dict(v, review=REVIEW) for p, v in cls.keys.items()}}
        put_bytes(os.path.join(cls.root, *stagekit.GATE_FILE.split("/")), canonical_json(gate).encode("utf-8"))

    def revoke(self):
        put_bytes(os.path.join(self.root, *stagekit.GATE_FILE.split("/")), b'{"reviews":{},"proofs":{}}')

    def setUp(self):
        self.approve()
        put_bytes(os.path.join(self.out, run_all.MANIFEST), self.manifest)

    def live(self, report=None):
        args = ["--out", self.out, "--check"] + (["--report", report] if report else [])
        got = cli(self.root, *args)
        self.assertNotIn("Traceback", got["out"] + got["err"])
        return got

    def manifest_without(self, name):
        man = json.loads(self.manifest)
        man["stages"] = [s for s in man["stages"] if s["name"] != name]
        put_bytes(os.path.join(self.out, run_all.MANIFEST), canonical_json(man).encode("utf-8") + b"\n")

    def test_q_table(self):
        reports = {n: os.path.join(self.ext, n + ".md") for n in ("approved", "revoked", "lost_B1", "empty", "cut",
                                                                  "restored")}
        a = self.live(reports["approved"])
        self.assertEqual((a["rc"], a["proofs"], a["yes"], a["stale"]), (0, 13, 9, 0), a["out"])
        self.revoke()
        b = self.live(reports["revoked"])
        self.assertEqual((b["rc"], b["proofs"], b["stale"]), (1, 13, 9), b["out"])
        self.assertNotEqual(sha_of(reports["approved"]), sha_of(reports["revoked"]))
        self.manifest_without("B1")                     # the last stage: Q's lost_B1
        c = self.live(reports["lost_B1"])
        self.assertEqual((c["rc"], c["proofs"]), (2, 0), c["out"])
        self.assertIn("the tree is incomplete", c["out"])
        put_bytes(os.path.join(self.out, run_all.MANIFEST), b"{}")
        d = self.live(reports["empty"])
        self.assertEqual((d["rc"], d["proofs"]), (2, 0), d["out"])
        self.assertIn("not an object with a configuration and a list of stages", d["out"])
        put_bytes(os.path.join(self.out, run_all.MANIFEST), b"{")
        e = self.live(reports["cut"])
        self.assertEqual((e["rc"], e["proofs"]), (2, 0), e["out"])
        self.assertIn("cannot be read", e["out"])
        for n in ("lost_B1", "empty", "cut"):
            self.assertFalse(os.path.exists(reports[n]), n)          # refused before any report
        put_bytes(os.path.join(self.out, run_all.MANIFEST), self.manifest)
        f = self.live(reports["restored"])
        self.assertEqual((f["rc"], f["proofs"], f["stale"]), (1, 13, 9), f["out"])
        self.assertEqual(sha_of(reports["restored"]), sha_of(reports["revoked"]))

    def test_removing_a_member_is_refused_like_removing_the_last(self):
        self.manifest_without("A3")
        got = self.live()
        self.assertEqual((got["rc"], got["proofs"]), (2, 0), got["out"])
        self.assertIn("the tree is incomplete", got["out"])
        put_bytes(os.path.join(self.out, run_all.MANIFEST), self.manifest)
        self.assertEqual(self.live()["rc"], 0)                      # the control: the intact tree

    def test_lines_and_files_no_stage_accounts_for_are_refused(self):
        for rel in ("claims/B1.jsonl", "claims.jsonl", "holdout_log.jsonl"):
            path = os.path.join(self.out, *rel.split("/"))
            had = read(path) if os.path.exists(path) else None
            put_bytes(path, (had or b"") + b'{"unclaimed":1}\n')
            try:
                got = self.live()
                self.assertEqual((got["rc"], got["proofs"]), (2, 0), rel + ": " + got["out"])
                self.assertIn("after the last segment", got["out"], rel)
            finally:
                if had is None:
                    os.remove(path)
                else:
                    put_bytes(path, had)
        stray = os.path.join(self.out, "claims", "B9.jsonl")
        put_bytes(stray, b"")
        try:
            got = self.live()
            self.assertEqual(got["rc"], 2, got["out"])
            self.assertIn("which no stage of the manifest claims", got["out"])
        finally:
            os.remove(stray)
        got = self.live()                                           # the control: the intact tree reads as stored
        self.assertEqual((got["rc"], got["yes"], got["stale"]), (0, 9, 0), got["out"])

    def test_damaged_inputs_give_controlled_exits(self):
        review = os.path.join(self.root, *REVIEW.split("/"))
        gate = os.path.join(self.root, *stagekit.GATE_FILE.split("/"))
        os.remove(review)
        os.mkdir(review)                                            # Q's review_directory
        try:
            got = self.live()
            self.assertEqual((got["rc"], got["stale"]), (1, 9), got["out"])
            self.assertIn(REVIEW + " cannot be read now", got["out"])
        finally:
            os.rmdir(review)
            self.approve()
        saved = read(gate)
        os.remove(gate)
        os.mkdir(gate)                                              # the gate file as a folder
        try:
            got = self.live()
            self.assertEqual((got["rc"], got["stale"]), (1, 9), got["out"])
            self.assertIn(stagekit.GATE_FILE + " cannot be read now", got["out"])
        finally:
            os.rmdir(gate)
            put_bytes(gate, saved)
        worker = os.path.join(self.root, "skeinlab", "stage_b1.py")
        os.rename(worker, worker + ".saved")                        # Q's renamed_worker
        try:
            got = self.live()
            self.assertEqual((got["rc"], got["stale"]), (1, 9), got["out"])
            self.assertIn("its stage's code version cannot be computed now", got["out"])
        finally:
            os.rename(worker + ".saved", worker)
        rel = [r for r in self.b1_inputs if not r.startswith("reviews/")][0]
        path = os.path.join(self.root, *rel.split("/"))
        saved = read(path)
        os.remove(path)
        os.mkdir(path)                                              # an input of a B1 proof as a folder
        try:
            got = self.live()
            self.assertEqual(got["rc"], 1, got["out"])
            self.assertIn(rel + " cannot be read now", got["out"])
        finally:
            os.rmdir(path)
            put_bytes(path, saved)
        got = self.live()                                           # the control
        self.assertEqual((got["rc"], got["yes"], got["stale"]), (0, 9, 0), got["out"])

    def test_report_destinations(self):
        history = os.path.join(self.out, "REPORT.md")
        before = tree_bytes(self.out)
        got = self.live(os.path.join("small", "REPORT.md"))           # Q's alias_report, relative to the root
        self.assertEqual(got["rc"], 2, got["out"])
        self.assertIn("lies inside the published tree", got["out"])
        self.assertEqual(got["proofs"], 0)                          # refused before anything was read
        linked = os.path.join(self.ext, "linked.md")
        os.link(history, linked)                                    # a second name for the historical report
        try:
            got = self.live(linked)
            self.assertEqual(got["rc"], 2, got["out"])
            self.assertIn("more than one hard link", got["out"])
        finally:
            os.remove(linked)
        try:
            import _winapi
            junction = os.path.join(self.ext, "junction")
            _winapi.CreateJunction(self.out, junction)
        except (ImportError, AttributeError, OSError):
            junction = None
        if junction:
            try:
                got = self.live(os.path.join(junction, "REPORT.md"))
                self.assertEqual(got["rc"], 2, got["out"])
                self.assertIn("lies inside the published tree", got["out"])
            finally:
                os.rmdir(junction)
        self.assertEqual(tree_bytes(self.out), before)              # history untouched by every refusal
        report = os.path.join(self.ext, "live.md")
        got = self.live(report)                                     # the control: an external report
        self.assertEqual(got["rc"], 0, got["out"])
        self.assertTrue(os.path.isfile(report))
        self.assertEqual(tree_bytes(self.out), before)

    def test_the_last_check_reads_the_tree_whole(self):
        """run_all.final_check, in this process on a copy of the first run's tree (its inputs are the repository's
        own files, unchanged): the intact tree passes; a line after the last segment, and the last stage dropped, are
        refused. Card A6-R4-R1: with the code versions a pinned run computes (pinned_versions), since the first run's
        proofs that read yes (B1's, and A6's once REVIEW-A6-R2 is in the real gate) are checked against them."""
        work = os.path.join(self.dir, "final")
        shutil.rmtree(work, True)
        shutil.copytree(self.unreviewed, work)
        versions = pinned_versions()
        real = run_all.stage_version
        run_all.stage_version = lambda name: versions[name]
        try:
            run_all.final_check(work)                               # the control
            path = os.path.join(work, "claims", "B1.jsonl")
            intact = read(path)
            put_bytes(path, intact + b'{"unclaimed":1}\n')
            with self.assertRaises(run_all.StageRefused) as cm:
                run_all.final_check(work)
            self.assertIn("after the last segment", str(cm.exception))
            put_bytes(path, intact)
            mpath = os.path.join(work, run_all.MANIFEST)
            man = json.loads(read(mpath))
            man["stages"].pop()
            put_bytes(mpath, canonical_json(man).encode("utf-8") + b"\n")
            with self.assertRaises(run_all.StageRefused) as cm:
                run_all.final_check(work)
            self.assertIn("the tree is incomplete", str(cm.exception))
        finally:
            run_all.stage_version = real


class DispatcherAliases(unittest.TestCase):
    """Finding 2, Q's alias and its relatives, statically: run_all.py with a top-level line added before `import copy`
    and a line added at the start of a6_lemma, against dispatchwalk.dispatcher_refusal. Each case is a pair: the
    refused form, with the reason it must give, and a control that passes."""

    @classmethod
    def setUpClass(cls):
        with open(run_all.__file__, encoding="utf-8") as fh:
            cls.source = fh.read()

    TOP, WHERE = "import copy  #", "def a6_lemma(ctx, tag, name):\n"
    P = "os.path.join(ROOT, 'choice')"
    CASES = [   # (name, (top line, stage line, reason), (top line, stage line) of the control)
        ("Q's alias", ("from os.path import exists as has_file", "has_file(" + P + ")",
                       "imports from os.path, which is neither a module of the package nor in"),
         ("", "exists(" + P + ")")),
        ("alias of a refused name", ("from skeinlab.util import peek_exists as has_file", "has_file(" + P + ")",
                                     "which denotes skeinlab.util.peek_exists"),
         ("from skeinlab.util import exists as has_file", "has_file(" + P + ")")),
        ("module name", ("from skeinlab import util as U", "U.peek_exists(" + P + ")",
                         "reads the attribute peek_exists"),
         ("from skeinlab import util as U", "U.file_sha256(" + P + ")")),    # (.exists is refused on any object)
        ("private name imported", ("from skeinlab.util import _raw_bytes as raw", "raw(" + P + ")",
                                   "a name private to it"),
         ("from skeinlab.util import read_bytes as raw", "raw(" + P + ")")),
        ("private name through a module", ("from skeinlab import util as U", "U._record(" + P + ", 'x')",
                                           "keeps private"),
         ("from skeinlab import util as U", "U.file_sha256(" + P + ")")),
        ("re-export", ("from skeinlab.stagekit import exists as has_file", "has_file(" + P + ")",
                       "binds it only by an import"),
         ("from skeinlab.stagekit import gate_line as has_file", "has_file('T:p', {})")),
        ("getattr", ("", "getattr(ST, 'pc_states')(2)", "uses the name getattr"), ("", "ST.pc_states(2)")),
        ("global", ("", "global exists", "a global or nonlocal statement"), ("", "exists = 1")),
        ("rebinding", ("read_bytes = exists", "", "the imported name read_bytes is bound again"),
         ("read_alias = 1", "")),
        ("gate reader", ("from skeinlab.stagekit import gate_entry as entry", "entry('T:p')",
                         "which denotes skeinlab.stagekit.gate_entry"),
         ("from skeinlab.stagekit import gate_line as entry", "entry('T:p', {})")),
        ("dotted standard module", ("import os.path", "", "only the standard modules"), ("import os", "")),
        ("standard module alias", ("import os as o", "", "only the standard modules"), ("", "os.path.join(ROOT)")),
    ]

    def refusal(self, top, line):
        self.assertEqual(self.source.count(self.TOP), 1)
        self.assertEqual(self.source.count(self.WHERE), 1)
        text = self.source
        if top:
            text = text.replace(self.TOP, top + "\n" + self.TOP, 1)
        if line:
            text = text.replace(self.WHERE, self.WHERE + "    " + line + "\n", 1)
        return dispatcher_refusal(text, run_all.HOUSEKEEPING, ROOT)

    def test_the_shipped_dispatcher_passes(self):
        self.assertIsNone(run_all.DISPATCHER_CODE_REFUSAL)
        self.assertIsNone(self.refusal("", ""))

    def test_each_refusal_fires_for_its_own_reason_beside_a_control(self):
        for name, (top, line, reason), (ctop, cline) in self.CASES:
            got = self.refusal(top, line)
            self.assertIsNotNone(got, name)
            self.assertIn(reason, got, name)
            self.assertIsNone(self.refusal(ctop, cline), name + " (control)")

    def test_a_local_name_that_spells_an_import_is_the_local(self):
        """stirling2's local S is not the module S; a local that shadows an alias is not the alias's origin."""
        self.assertIsNone(self.refusal("from skeinlab.util import peek_exists as pe",
                                       "pe = 1; return [pe for pe in (1, 2)]"))
        self.assertIn("which denotes", self.refusal("from skeinlab.util import peek_exists as pe", "return pe"))


class PackageAliases(Copy):
    """Finding 2 in the package's own walker (util.module_closure): a refused name, a private name or a gate reader's
    function, reached through an alias or a module name, is refused beside the allowed function in the same form."""
    CASES = [   # (refused module text, the reason, control text)
        ("from .util import peek_exists as pe\n\n\ndef root(p):\n    return pe(p)\n", "the refused name peek_exists",
         "from .util import exists as pe\n\n\ndef root(p):\n    return pe(p)\n"),
        ("from . import util as u\n\n\ndef root(p):\n    return u.peek_exists(p)\n", "the refused name peek_exists",
         "from . import util as u\n\n\ndef root(p):\n    return u.exists(p)\n"),
        ("from .util import _raw_bytes as rb\n\n\ndef root(p):\n    return rb(p)\n", "a name private to it",
         "from .util import read_bytes as rb\n\n\ndef root(p):\n    return rb(p)\n"),
        ("from . import util as u\n\n\ndef root(p):\n    return u._raw_bytes(p)\n", "a name private to it",
         "from . import util as u\n\n\ndef root(p):\n    return u.read_bytes(p)\n"),
        ("from .util import gate_read_bytes as g\n\n\ndef root(p):\n    return g(p)\n",
         "the refused name gate_read_bytes",
         "from .util import read_bytes as g\n\n\ndef root(p):\n    return g(p)\n"),
        ("from .stagekit import gate_index as g\n\n\ndef root():\n    return g()\n", "the refused name gate_index",
         "from .stagekit import gate_line as g\n\n\ndef root():\n    return g('T:p', {})\n"),
    ]

    def closure(self, text):
        """(the copy's util, a call walking skeinlab/sample.py holding text): the copy's refusal is its own class."""
        self.put("skeinlab/sample.py", text)
        u, = self.fresh("util")
        return u, lambda: u.module_closure(self.dir, ["skeinlab/sample.py"])

    def test_each_refusal_fires_for_its_own_reason_beside_a_control(self):
        for text, reason, control in self.CASES:
            u, walk = self.closure(text)
            with self.assertRaises(u.DynamicImportRefused) as cm:
                walk()
            self.assertIn(reason, str(cm.exception), text)
            u, walk = self.closure(control)
            self.assertIn("skeinlab/sample.py", walk(), control)


class GateOrigin(Copy):
    """Finding 2, Q's review_data: reads are told apart by who made them. A data file read under reviews/ is bound by
    the proof's key, so a change to it reads re-review; the gate reader's own reads (reviews/gate.json and the review
    it names) are recorded apart and do not enter the key."""

    def key(self, choice=None, gate=None):
        if choice is not None:
            self.put("reviews/choice", choice)
        if gate is not None:
            self.put(stagekit.GATE_FILE, gate)
        self.put("proof.md", "the proof\n")
        k, u = self.fresh("stagekit", "util")
        ctx = k.Ctx("small", os.path.join(self.dir, "out"), None, None, "a" * 64, "test", 0)
        if choice is not None:
            u.read_bytes(os.path.join(self.dir, "reviews", "choice"))     # stage code reads data under reviews/
        bound = k.gate_bound(ctx, {"proof.md": k.file_sha256(os.path.join(self.dir, "proof.md"))})
        return k, u, ctx, bound

    def evidence(self, k, ctx, bound):
        return k.proof_evidence(ctx, "m", "r", bound, {"proof.md": bound["proof.md"]}, {"R": "a" * 64}, {}, "T:p",
                                files=["proof.md"])

    def test_a_data_read_under_reviews_is_bound(self):
        k1, u1, c1, b1 = self.key(choice="0")
        k2, u2, c2, b2 = self.key(choice="1")
        self.assertNotEqual(b1[k1.INPUTS_KEY], b2[k2.INPUTS_KEY])
        as_reviewed(k2, u2, b1)                                     # the review read the first edition
        ev, same = self.evidence(k2, c2, b2)
        self.assertFalse(same)
        self.assertTrue(ev["stop"].startswith("re-review: the stage's inputs differ"), ev["stop"])
        self.assertIn("reviews/choice", ev["reads"]["inputs"])
        self.assertNotIn("reviews/choice", ev["reads"]["gate"])
        as_reviewed(k1, u1, b1)                                     # the control: the edition the review read
        self.assertTrue(self.evidence(k1, c1, b1)[1])

    def test_the_gate_readers_reads_are_recorded_apart_and_not_bound(self):
        k1, u1, c1, b1 = self.key()                                 # no gate file
        other = {"reviews": {}, "proofs": {}}
        k2, u2, c2, b2 = self.key(gate=canonical_json(other) + "\n")   # a gate file, read by the gate reader
        self.assertEqual(b1[k1.INPUTS_KEY], b2[k2.INPUTS_KEY])
        self.assertNotIn(k2.GATE_FILE, k2.inputs_map(c2.out, k2.stage_reads(c2)))
        self.assertIn(k2.GATE_FILE, k2.inputs_map(c2.out, k2.stage_gate_reads(c2)))
        self.assertIn(k2.GATE_FILE, k2.inputs_map(c2.out, k2.all_stage_reads(c2)))

    def test_an_unreadable_review_reads_unknown_with_its_reason(self):
        k, u, ctx, bound = self.key()
        rel = "reviews/REVIEW-T.md"
        text = k.gate_line("T:p", bound) + "\n"
        self.put(rel, text)
        sha = hashlib.sha256(text.encode("utf-8")).hexdigest()
        self.put(k.GATE_FILE, canonical_json({"reviews": {rel: sha}, "proofs": {"T:p": {
            k.CODE_KEY: bound[k.CODE_KEY], k.INPUTS_KEY: bound[k.INPUTS_KEY], "review": rel}}}) + "\n")
        self.assertEqual(k.gate_entry("T:p")[2], None)              # the control: the review as a file
        path = os.path.join(self.dir, *rel.split("/"))
        os.remove(path)
        os.mkdir(path)
        values, review, problem = k.gate_entry("T:p")
        self.assertEqual((values, review), (None, {}))
        self.assertIn("which cannot be read", problem)


class InputDiffers(unittest.TestCase):
    """Finding 3: a recorded input that cannot be read now is an explained difference, never an exception."""

    def test_unreadable_changed_and_unchanged(self):
        with tempfile.TemporaryDirectory(prefix="skeinlab-s1r6-") as d:
            path = os.path.join(d, "f.txt")
            put_bytes(path, b"one")
            mark = sha_of(path)
            self.assertIsNone(run_all.input_differs(path, mark))
            put_bytes(path, b"two")
            self.assertIn("has changed", run_all.input_differs(path, mark))
            os.remove(path)
            os.mkdir(path)
            self.assertIn("cannot be read now", run_all.input_differs(path, mark))


class ReportDestinations(unittest.TestCase):
    """Finding 4, in this process: run_all.report_refusal names why each destination is refused; an external
    destination, new or an existing regular file, is allowed."""

    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="skeinlab-s1r6-")
        self.addCleanup(shutil.rmtree, self.dir, True)
        self.out = os.path.join(self.dir, "results")
        os.makedirs(self.out)
        put_bytes(os.path.join(self.out, "REPORT.md"), b"history\n")
        self.other = os.path.join(self.dir, "other")
        os.makedirs(self.other)

    def refused(self, dest, reason):
        got = run_all.report_refusal(dest, self.out)
        self.assertIsNotNone(got, dest)
        self.assertIn(reason, got, dest)

    def test_each_refusal_beside_the_controls(self):
        self.refused(os.path.join(self.out, "REPORT.md"), "lies inside the published tree")
        self.refused(self.out, "lies inside the published tree")
        self.refused(self.out + ".lock", "lies beside the published tree")
        self.refused(os.path.join(self.out + ".staging-1", "REPORT.md"), "lies beside the published tree")
        self.refused(os.path.join(ROOT, "LIVE.md"), "lies inside the repository")
        linked = os.path.join(self.other, "linked.md")
        os.link(os.path.join(self.out, "REPORT.md"), linked)
        self.refused(linked, "more than one hard link")
        self.refused(self.other, "is not a regular file")
        try:
            import _winapi
            junction = os.path.join(self.dir, "junction")
            _winapi.CreateJunction(self.out, junction)
        except (ImportError, AttributeError, OSError):
            junction = None
        if junction:
            self.refused(os.path.join(junction, "REPORT.md"), "lies inside the published tree")
            os.rmdir(junction)
        self.assertIsNone(run_all.report_refusal(os.path.join(self.other, "live.md"), self.out))   # new
        put_bytes(os.path.join(self.other, "old.md"), b"an earlier live report\n")
        self.assertIsNone(run_all.report_refusal(os.path.join(self.other, "old.md"), self.out))    # existing


if __name__ == "__main__":
    unittest.main()
