"""Tests for card S1-R7 (Codex Q's scoped recheck of S1-R6, 2026-12-16-CODEX-Q-SKEINLAB-S1-R6-RECHECK). As in S1-R6,
every refusal has a permanent negative test beside a passing control, so that each is seen to fire for its own reason.
The threat model is unchanged: accidental drift, not a hostile author.

Words, in mathematical terms: a *junction* is a folder entry that stands for another folder (a Windows reparse
point); a *measured pair* is two runs of the same extension, one before and one after its data file changes.

- Finding 1 (a class-body read escaped the dispatcher's walker): Q's three measured pairs end to end (ClassBodyRuns),
  each in a scratch repository whose A6c stage runs only the perfect-codes lemma, with pc_states cut short above k = 4
  when the extension says so: the alias of util.peek_exists called directly (refused both ways), the same alias read in
  a class body before the class binds that name (refused both ways: before card S1-R7 both runs published yes), and the
  class body with the tracked util.exists (the control: the data file is an input, the key changes, the rerun reads
  re-review and the live reading of the earlier tree reads it unknown). Statically (ClassBodyScope), each form in which a
  class body evaluates such a read, and a generic parameter list or `type` statement, is refused beside a control; a
  name a function binds stays local to it (with tests/test_s1r6.py DispatcherAliases'
  test_a_local_name_that_spells_an_import_is_the_local).
- Finding 2 (an outward junction left history writable): through the command (OutwardJunction), with the tree's claims/
  folder a junction to an outside folder D, a report to D/B1.jsonl or to a new file in D is refused before anything is
  read, the tree stays byte-equal and reads as stored afterwards, and an ordinary external report is written; the same
  for a junction in the repository (handoffs/). In process (ReportCoverage): each reason, a loop of junctions, an
  existing entry beside the tree that leads elsewhere, and the walk's bound reached.
"""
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
from tests.test_s1r6 import COPIED_DIRS, COPIED_FILES, cli, put_bytes, read, sha_of, tree_bytes

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TIMEOUT = 900
PID = "A6:lemma:factorisation:perfect-codes"


def junction(target, link):
    """Make link a junction to target; False where junctions cannot be made (not Windows)."""
    try:
        import _winapi
        _winapi.CreateJunction(target, link)
        return True
    except (ImportError, AttributeError, OSError):
        return False


def clean_env():
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("PYTHON")}
    env["PYTHONHASHSEED"] = "0"
    return env


# the extension, appended to the scratch copy's skeinlab/states.py: configure(True) cuts pc_states short above k = 4
EXTENSION = '''

SHORT = [False]


def configure(short):
    """Test only (card S1-R7, after Codex Q's S1-R6 probes): whether pc_states stops above k = 4."""
    SHORT[0] = bool(short)
'''
CUT = "def pc_states(k):\n"
# the stage code inserted at the start of run_all.a6_lemma, read with the alias `enabled`
CALLS = {"plain": "ST.configure(enabled(os.path.join(ROOT, 'choice')))\n",
         "class": "class Options:\n        enabled = enabled(os.path.join(ROOT, 'choice'))\n"
                  "    ST.configure(Options.enabled)\n"}
# one run of the scratch repository with A6c alone, running only the perfect-codes lemma (the real dispatcher, record,
# gate, final check and publication); prints the exit code and, if published, the proof claim and the answer
RUN = """
import contextlib, io, json, sys
import run_all as r
from skeinlab import states as ST
from skeinlab.claims import load
r.STAGES = ("A6c",)
r.stage_a6c = lambda ctx: r.a6_lemma(ctx, "A6c", "perfect-codes")
out = sys.argv[1]
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    rc = r.main(["--config", "small", "--out", out])
res = {"rc": rc, "log": buf.getvalue()[-1500:]}
if rc == 0:
    rec = load(out + "/claims.jsonl")[0]
    res.update(gives=rec["gives"], bound=rec["evidence"]["bound"], answer=len(ST.pc_states(5)))
print(json.dumps(res))
"""
CHECK = """
import contextlib, io, json, sys
import run_all as r
r.STAGES = ("A6c",)
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    rc = r.main(["--check", "--out", sys.argv[1]])
print(json.dumps({"rc": rc, "log": buf.getvalue()[-1500:]}))
"""
SOURCES = """
import json
import run_all as r
print(json.dumps([r.A6_REVIEWED_SOURCES["perfect-codes"], r.definition_sources("perfect-codes")[0]]))
"""


class LemmaFixture(unittest.TestCase):
    """The scratch repository and runs for Q's measured pairs (no tests of its own; card S1-R8 reuses it with forms of
    its own in CALLS; card S1-R11 adds TOPS, top-level lines inserted after the alias's import; card S1-R12 adds
    INSERTS, (anchor, lines) pairs, each inserted just before its anchor)."""
    CALLS = CALLS
    TOPS = {}
    INSERTS = {}

    def fixture(self, member, form):
        d = tempfile.mkdtemp(prefix="skeinlab-s1r7-")
        self.addCleanup(shutil.rmtree, d, True)
        for sub in COPIED_DIRS:
            shutil.copytree(os.path.join(ROOT, sub), os.path.join(d, sub), ignore=shutil.ignore_patterns("__pycache__"))
        for name in COPIED_FILES:
            shutil.copyfile(os.path.join(ROOT, name), os.path.join(d, name))
        os.makedirs(os.path.join(d, "reviews"))
        states = os.path.join(d, "skeinlab", "states.py")
        text = read(states).decode("utf-8")
        self.assertEqual(text.count(CUT), 1)
        put_bytes(states, (text.replace(CUT, CUT + "    if k > 4 and SHORT[0]:\n        return []\n")
                           + EXTENSION).encode("utf-8"))
        run = os.path.join(d, "run_all.py")
        text = read(run).decode("utf-8")
        top, where = "import copy  #", "def a6_lemma(ctx, tag, name):\n"
        self.assertEqual((text.count(top), text.count(where)), (1, 1))
        text = text.replace(top, "from skeinlab.util import " + member + " as enabled\n" + self.TOPS.get(form, "")
                            + top, 1)
        text = text.replace(where, where + "    " + self.CALLS[form], 1)
        for anchor, lines in self.INSERTS.get(form, ()):
            self.assertEqual(text.count(anchor), 1)
            text = text.replace(anchor, lines + anchor, 1)
        put_bytes(run, text.encode("utf-8"))
        old, new = self.child(d, SOURCES)       # the review of the changed definitions, simulated once (as Q did)
        text = read(run).decode("utf-8")
        self.assertEqual(text.count('"' + old + '"'), 1)
        put_bytes(run, text.replace('"' + old + '"', '"' + new + '"').encode("utf-8"))
        return d

    def child(self, d, code, *args):
        p = subprocess.run([sys.executable, "-B", "-c", code] + list(args), cwd=d, capture_output=True,
                           timeout=TIMEOUT, env=clean_env())
        out = p.stdout.decode("utf-8", "replace")
        self.assertEqual(p.returncode, 0, out + p.stderr.decode("utf-8", "replace"))
        return json.loads(out.splitlines()[-1])

    def trial(self, d, label):
        return self.child(d, RUN, os.path.join(d, "out-" + label))

    def approve(self, d, bound):
        values = {k: bound[k] for k in (stagekit.CODE_KEY, stagekit.INPUTS_KEY)}
        raw = ("TEST ONLY\n" + stagekit.gate_line(PID, values) + "\n").encode("utf-8")
        put_bytes(os.path.join(d, "reviews", "fixture.md"), raw)
        gate = {"reviews": {"reviews/fixture.md": sha_of(os.path.join(d, "reviews", "fixture.md"))},
                "proofs": {PID: dict(values, review="reviews/fixture.md")}}
        put_bytes(os.path.join(d, *stagekit.GATE_FILE.split("/")), canonical_json(gate).encode("utf-8"))

    def refused_both_ways(self, form, reason):
        d = self.fixture("peek_exists", form)
        for label in ("absent", "present"):
            if label == "present":
                put_bytes(os.path.join(d, "choice"), b"1")
            got = self.trial(d, label)
            self.assertEqual(got["rc"], 2, got["log"])
            self.assertIn("a stage's code cannot be bound", got["log"])
            self.assertIn(reason, got["log"])
            self.assertFalse(os.path.exists(os.path.join(d, "out-" + label)), label)

    def tracked_pair(self, form):
        """The control of a pair: with util.exists the data file is an input, so the key changes, the rerun reads
        re-review and the live reading of the earlier tree reads its yes unknown."""
        d = self.fixture("exists", form)
        first = self.trial(d, "first")
        self.assertEqual((first["rc"], first["gives"]), (0, "unknown"), first["log"])
        self.approve(d, first["bound"])
        left = self.trial(d, "left")
        self.assertEqual((left["rc"], left["gives"], left["answer"]), (0, "yes", 1358), left["log"])
        self.assertEqual(self.child(d, CHECK, os.path.join(d, "out-left"))["rc"], 0)
        put_bytes(os.path.join(d, "choice"), b"1")
        right = self.trial(d, "right")
        self.assertEqual((right["rc"], right["gives"], right["answer"]), (0, "unknown", 0), right["log"])
        self.assertNotEqual(left["bound"][stagekit.INPUTS_KEY], right["bound"][stagekit.INPUTS_KEY])
        later = self.child(d, CHECK, os.path.join(d, "out-left"))     # the earlier tree, read live after the change
        self.assertEqual(later["rc"], 1, later["log"])


class ClassBodyRuns(LemmaFixture):
    """Finding 1, Q's three measured pairs (probes.py plain_peek, class_peek, class_tracked) as permanent tests."""

    def test_plain_peek_the_alias_called_directly_is_refused_both_ways(self):
        self.refused_both_ways("plain", "which denotes skeinlab.util.peek_exists")

    def test_class_peek_the_alias_read_in_a_class_body_is_refused_both_ways(self):
        self.refused_both_ways("class", "read in the body of class Options, which binds enabled too")

    def test_class_tracked_the_control_binds_the_data_file(self):
        self.tracked_pair("class")


class ClassBodyScope(unittest.TestCase):
    """Finding 1 statically: run_all.py with a top-level line added before `import copy` and lines added at the start of
    a6_lemma, against dispatchwalk.dispatcher_refusal. Each case: the refused form with its reason, and a control."""

    @classmethod
    def setUpClass(cls):
        with open(run_all.__file__, encoding="utf-8") as fh:
            cls.source = fh.read()

    TOP, WHERE = "import copy  #", "def a6_lemma(ctx, tag, name):\n"
    P = "os.path.join(ROOT, 'choice')"
    PEEK, TRACKED = "from skeinlab.util import peek_exists as enabled", "from skeinlab.util import exists as enabled"
    CLASS = "read in the body of class Options, which binds enabled too"
    CASES = [   # (name, top line, stage lines, reason, control top line, control stage lines)
        ("class body (Q's class_peek and class_tracked)", PEEK,
         "class Options:\n        enabled = enabled(" + P + ")", CLASS, TRACKED, None),
        ("direct call (Q's plain_peek)", PEEK, "enabled(" + P + ")", "which denotes skeinlab.util.peek_exists",
         TRACKED, None),
        ("first iterable of a comprehension in a class body", PEEK,
         "class Options:\n        enabled = [x for x in (enabled(" + P + "),)]", CLASS, TRACKED, None),
        ("a method's default, evaluated in the class body", PEEK,
         "class Options:\n        def f(self, a=enabled(" + P + ")):\n            return a\n        enabled = 1",
         CLASS, TRACKED, None),
        ("a method's annotation", PEEK,
         "class Options:\n        def f(self, a: enabled(" + P + ")):\n            return a\n        enabled = 1",
         CLASS, TRACKED, None),
        ("a class in a function that binds the name too (the class reads the module's, not the function's)", PEEK,
         "enabled = 1\n    class Options:\n        enabled = enabled(" + P + ")", CLASS, TRACKED, None),
        ("a generic parameter list", "", "def inner[T](x: T) -> T:\n        return x", "PEP 695", "",
         "def inner(x):\n        return x"),
        ("a type statement", "type Alias = int", "", "PEP 695", "Alias = int", ""),
    ]

    def refusal(self, top, lines):
        self.assertEqual(self.source.count(self.TOP), 1)
        self.assertEqual(self.source.count(self.WHERE), 1)
        text = self.source
        if top:
            text = text.replace(self.TOP, top + "\n" + self.TOP, 1)
        if lines:
            text = text.replace(self.WHERE, self.WHERE + "    " + lines + "\n", 1)
        return dispatcher_refusal(text, run_all.HOUSEKEEPING, ROOT)

    def test_the_shipped_dispatcher_passes(self):
        self.assertIsNone(run_all.DISPATCHER_CODE_REFUSAL)
        self.assertIsNone(self.refusal("", ""))

    def test_each_refusal_fires_for_its_own_reason_beside_a_control(self):
        for name, top, lines, reason, ctop, clines in self.CASES:
            got = self.refusal(top, lines)
            self.assertIsNotNone(got, name)
            self.assertIn(reason, got, name)
            self.assertIsNone(self.refusal(ctop, lines if clines is None else clines), name + " (control)")

    def test_a_name_a_function_binds_stays_local_also_in_a_class_inside_it(self):
        """A class body that does not bind the name reads the function's local (Python's cell), not the import."""
        self.assertIsNone(self.refusal(self.PEEK, "enabled = 1\n    class Options:\n        x = enabled"))
        self.assertIn(self.CLASS, self.refusal(self.PEEK, "enabled = 1\n    class Options:\n        enabled = enabled"))


class OutwardJunction(unittest.TestCase):
    """Finding 2 through the command, on a scratch copy of the repository with one small run (Q's junction_control to
    junction_after in live.jsonl)."""

    @classmethod
    def setUpClass(cls):
        cls.dir = tempfile.mkdtemp(prefix="skeinlab-s1r7-")
        cls.root = os.path.join(cls.dir, "repo")
        os.makedirs(cls.root)
        for sub in COPIED_DIRS:
            shutil.copytree(os.path.join(ROOT, sub), os.path.join(cls.root, sub),
                            ignore=shutil.ignore_patterns("__pycache__"))
        for name in COPIED_FILES:
            shutil.copyfile(os.path.join(ROOT, name), os.path.join(cls.root, name))
        cls.outside = os.path.join(cls.dir, "outside")              # outside the repository and the tree
        os.makedirs(cls.outside)
        cls.out = os.path.join(cls.root, "small")
        got = cli(cls.root, "--config", "small", "--out", cls.out)
        assert got["rc"] == 0, got["out"][-2000:] + got["err"][-2000:]

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.dir, True)

    def live(self, report=None):
        got = cli(self.root, *(["--out", self.out, "--check"] + (["--report", report] if report else [])))
        self.assertNotIn("Traceback", got["out"] + got["err"])
        return got

    def redirect(self, folder, name):
        """Move folder to outside/name and leave a junction to it in its place; undone at cleanup."""
        moved = os.path.join(self.outside, name)
        os.rename(folder, moved)
        if not junction(moved, folder):
            os.rename(moved, folder)
            self.skipTest("junctions cannot be made here")

        def undo():
            os.rmdir(folder)                        # removes the junction only
            os.rename(moved, folder)
        self.addCleanup(undo)
        return moved

    def test_a_report_into_the_trees_redirected_claims_is_refused(self):
        d = self.redirect(os.path.join(self.out, "claims"), "claims")
        before, tree_before = tree_bytes(d), tree_bytes(self.out)
        for dest, label in ((os.path.join(d, "B1.jsonl"), "B1's own file (Q's junction_overwrite)"),
                            (os.path.join(d, "new.md"), "a new file in the redirected folder")):
            got = self.live(dest)
            self.assertEqual((got["rc"], got["proofs"]), (2, 0), label + ": " + got["out"])
            self.assertIn("where the link or junction", got["out"], label)
            self.assertIn("in the published tree", got["out"], label)
        self.assertFalse(os.path.exists(os.path.join(d, "new.md")))
        self.assertEqual((tree_bytes(d), tree_bytes(self.out)), (before, tree_before))      # history unchanged
        got = self.live()                                           # and it reads as stored afterwards
        self.assertEqual((got["rc"], got["proofs"], got["stale"]), (0, 13, 0), got["out"])
        report = os.path.join(self.dir, "live-claims.md")
        got = self.live(report)                                     # the control: an ordinary external report
        self.assertEqual(got["rc"], 0, got["out"])
        self.assertTrue(os.path.isfile(report))
        self.assertEqual(tree_bytes(d), before)

    def test_a_report_into_the_repositorys_redirected_evidence_is_refused(self):
        h = self.redirect(os.path.join(self.root, "handoffs"), "handoffs")
        before = tree_bytes(h)
        got = self.live(os.path.join(h, "A6.md"))
        self.assertEqual((got["rc"], got["proofs"]), (2, 0), got["out"])
        self.assertIn("where the link or junction", got["out"])
        self.assertIn("in the repository", got["out"])
        self.assertEqual(tree_bytes(h), before)
        self.assertEqual(self.live()["rc"], 0)
        report = os.path.join(self.dir, "live-handoffs.md")
        got = self.live(report)                                     # the control
        self.assertEqual(got["rc"], 0, got["out"])
        self.assertTrue(os.path.isfile(report))


class ReportCoverage(unittest.TestCase):
    """Finding 2 in this process: run_all.report_refusal and protected_roots, beside external destinations allowed."""

    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="skeinlab-s1r7-")
        self.addCleanup(shutil.rmtree, self.dir, True)
        self.out = os.path.join(self.dir, "results")
        os.makedirs(os.path.join(self.dir, "D"))
        put_bytes(os.path.join(self.dir, "D", "B1.jsonl"), b"history\n")
        os.makedirs(self.out)
        if not junction(os.path.join(self.dir, "D"), os.path.join(self.out, "claims")):
            self.skipTest("junctions cannot be made here")
        self.addCleanup(os.rmdir, os.path.join(self.out, "claims"))
        self.other = os.path.join(self.dir, "other")
        os.makedirs(self.other)

    def refused(self, dest, reason):
        got = run_all.report_refusal(dest, self.out)
        self.assertIsNotNone(got, dest)
        self.assertIn(reason, got, dest)

    def allowed(self, dest):
        self.assertIsNone(run_all.report_refusal(dest, self.out), dest)

    def test_where_a_junction_in_the_tree_leads_is_protected(self):
        self.refused(os.path.join(self.dir, "D", "B1.jsonl"), "where the link or junction")
        self.refused(os.path.join(self.dir, "D", "new.md"), "where the link or junction")
        self.refused(os.path.join(self.dir, "D"), "where the link or junction")
        self.allowed(os.path.join(self.other, "live.md"))
        roots, unknown, _ = run_all.protected_roots(self.out)
        self.assertIsNone(unknown)
        self.assertIn(os.path.normcase(os.path.realpath(os.path.join(self.dir, "D"))), [r for r, _ in roots])

    def test_a_loop_of_junctions_ends(self):
        loop = os.path.join(self.dir, "D", "back")
        self.assertTrue(junction(self.out, loop))                   # D/back leads to the tree, which leads to D
        self.addCleanup(os.rmdir, loop)
        self.allowed(os.path.join(self.other, "live.md"))
        self.refused(os.path.join(loop, "REPORT.md"), "lies inside the published tree")

    def test_an_entry_beside_the_tree_that_leads_elsewhere(self):
        os.makedirs(os.path.join(self.dir, "E"))
        beside = self.out + ".previous"
        self.assertTrue(junction(os.path.join(self.dir, "E"), beside))
        self.addCleanup(os.rmdir, beside)
        self.refused(os.path.join(self.dir, "E", "x.md"), "beside the published tree")
        self.allowed(os.path.join(self.other, "live.md"))

    def test_the_walk_is_bounded(self):
        saved = run_all.REPORT_WALK_BOUND
        run_all.REPORT_WALK_BOUND = 1
        try:
            self.refused(os.path.join(self.other, "live.md"), "cannot be shown to lie outside the evidence")
            roots, unknown, _ = run_all.protected_roots(self.out)
            self.assertIsNone(roots)
            self.assertIn("reached its bound of 1 entries", unknown)   # card S1-R8: on reaching it
        finally:
            run_all.REPORT_WALK_BOUND = saved
        self.allowed(os.path.join(self.other, "live.md"))           # the control: with the shipped bound


if __name__ == "__main__":
    unittest.main()
