"""Tests for card S1: the claim store split across files (Track A's results/claims.jsonl, then
results/claims/<stage>.jsonl for each Track B stage, read in stage order as one store) and the per-stage code
version of a Track B stage (util.stage_code_version over the static import closure of its modules)."""
import contextlib
import io
import os
import shutil
import tempfile
import unittest

import run_all
from skeinlab.claims import ClaimError, Store, load, make_claim
from skeinlab.report import load_store
from skeinlab.stagekit import named_version
from skeinlab.util import (DynamicImportRefused, canonical_json, code_version, loads_strict, module_closure,
                           stage_code_version)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def ev():
    return {"code_version": "test", "command": "test", "inputs": {}, "outputs": {}, "checker": "none"}


def claim(n, rests_on=()):
    return make_claim({"type": "t", "n": n}, "statement " + str(n), "scope", "computed", ev(),
    gives="yes", rests_on=rests_on)


def quiet_main(argv):
    with contextlib.redirect_stdout(io.StringIO()):
        return run_all.main(argv)


def read_bytes(path):
    with open(path, "rb") as fh:
        return fh.read()


def write_tree(root, files):
    for rel, text in files.items():
        path = os.path.join(root, *rel.split("/"))
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)


class TempDir(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="skeinlab-s1-")

    def tearDown(self):
        shutil.rmtree(self.dir)


class StoreAcrossFiles(TempDir):
    def test_appends_go_to_the_stage_file_only(self):
        a, b = os.path.join(self.dir, "claims.jsonl"), os.path.join(self.dir, "claims", "B1.jsonl")
        s = Store(a, fresh=True)
        first = s.append(claim(1))
        before = read_bytes(a)
        t = Store(b, fresh=True, prior=[a])
        self.assertEqual(len(t.records), 1)
        t.append(claim(2, rests_on=[first]))        # rests on a claim in the earlier file
        self.assertEqual(read_bytes(a), before)
        self.assertEqual([r["statement"]["formal"]["n"] for r in load(b)], [2])
        self.assertEqual([r["statement"]["formal"]["n"] for r in load_store([a, b])], [1, 2])
        with self.assertRaises(ClaimError):
            t.append(claim(1))                      # already in the earlier file

    def test_a_duplicate_across_files_is_refused_on_load(self):
        a, b = os.path.join(self.dir, "a.jsonl"), os.path.join(self.dir, "b.jsonl")
        Store(a, fresh=True).append(claim(1))
        Store(b, fresh=True).append(claim(1))
        with self.assertRaises(ClaimError):
            Store(b, prior=[a])

    def test_a_missing_prior_file_is_empty(self):
        s = Store(os.path.join(self.dir, "b.jsonl"), fresh=True, prior=[os.path.join(self.dir, "none.jsonl")])
        self.assertEqual(s.records, [])


class ImportClosure(TempDir):
    BASE = {"skeinlab/__init__.py": '"""package"""\n',
            "skeinlab/a.py": "import os\n\n\ndef f():\n    from .b import g\n    return g()\n",
            "skeinlab/b.py": "from . import c\n\n\ndef g():\n    return c.h()\n",
            "skeinlab/c.py": "def h():\n    return 1\n",
            "skeinlab/d.py": "from skeinlab.a import f\n",
            "skeinlab/other.py": "def k():\n    return 2\n",
            "run_all.py": "print('dispatcher')\n"}

    def test_closure_follows_every_static_form(self):
        write_tree(self.dir, self.BASE)
        self.assertEqual(module_closure(self.dir, ["skeinlab/d.py"]),
                         ["skeinlab/__init__.py", "skeinlab/a.py", "skeinlab/b.py", "skeinlab/c.py", "skeinlab/d.py"])

    def test_version_moves_with_the_closure_only(self):
        write_tree(self.dir, self.BASE)
        v0 = stage_code_version(self.dir, ["skeinlab/a.py"])
        write_tree(self.dir, {"skeinlab/other.py": "def k():\n    return 3\n", "run_all.py": "print('edited')\n"})
        self.assertEqual(stage_code_version(self.dir, ["skeinlab/a.py"]), v0)
        write_tree(self.dir, {"skeinlab/c.py": "def h():\n    return 2\n"})
        self.assertNotEqual(stage_code_version(self.dir, ["skeinlab/a.py"]), v0)

    # card S1-R1 (finding S1-I1): every form REVIEW-S1 found silently missed, and the rest of util's refusal list
    REFUSED_BODIES = (
        "import importlib\n", "from importlib import import_module\n", "m = __import__('os')\n",
        "from .. import x\n", "from . import missing\n", "from . import *\n",
        "import skeinlab\n\n\ndef h():\n    return skeinlab.other.k()\n",       # bare package, then attributes
        "import skeinlab.other\n",                                                # binds the name skeinlab
        "import run_all\n", "from run_all import h\n",                            # a top-level file
        "import builtins\nf = builtins.__import__\n", "import os\nf = os.__import__\n",
        "f = getattr(__builtins__, '__import__')\n", "f = __builtins__\n",
        "import sys\nm = sys.modules['skeinlab.other']\n", "from sys import modules\n", "import sys as s\nm = s.modules\n",
        "import runpy\n", "exec(open('x.py').read())\n", "v = eval('1')\n", "c = compile('1', 'x', 'eval')\n",
        "import subprocess\n", "import gc\n", "import inspect\nf = inspect.currentframe()\n",
        "import sys\nf = sys._getframe()\n", "import marshal\nc = marshal.loads(b'')\n",
        "import types\nf = types.FunctionType(None, {})\n", "from types import FunctionType\n",
        "s = object.__subclasses__()\n", "import os\nos.system('x')\n", "from os import system\n", "from os import *\n",
        "v = vars()\n", "g = globals()\n", "f = getattr(object, 'x')\n", "d = object.__dict__\n",
    )

    H = "\n\ndef h():\n    return 1\n"            # b.py reads c.h; card S1-R2 refuses a name a module lacks

    def test_unresolvable_forms_are_refused(self):
        for body in self.REFUSED_BODIES:
            write_tree(self.dir, dict(self.BASE, **{"skeinlab/c.py": body + self.H}))
            with self.assertRaises(DynamicImportRefused, msg=body) as cm:
                module_closure(self.dir, ["skeinlab/a.py"])
            self.assertNotIn("from skeinlab/c.py, which does not define", str(cm.exception), body)   # its own reason

    def test_allowed_forms_pass(self):
        # card S1-R2: a dotted standard name such as `import os.path` is refused now (test_s1r2)
        body = ("import os\nimport json as j\nfrom fractions import Fraction\nimport types\n"
                "ok = isinstance(1, types.FunctionType)\nimport skeinlab.other as o\nfrom . import graphs as g\n")
        write_tree(self.dir, dict(self.BASE, **{"skeinlab/c.py": body + self.H, "skeinlab/graphs.py": "X = 1\n"}))
        self.assertEqual(module_closure(self.dir, ["skeinlab/a.py"]),
                         ["skeinlab/__init__.py", "skeinlab/a.py", "skeinlab/b.py", "skeinlab/c.py",
                          "skeinlab/graphs.py", "skeinlab/other.py"])

    def test_the_source_followers_exception_is_one_file(self):
        body = "def f(o):\n    return vars(o), getattr(o, 'x'), o.__globals__\n"
        write_tree(self.dir, dict(self.BASE, **{"skeinlab/c.py": "from . import stagekit\n" + self.H,
                                                "skeinlab/stagekit.py": body}))
        self.assertIn("skeinlab/stagekit.py", module_closure(self.dir, ["skeinlab/a.py"]))
        write_tree(self.dir, dict(self.BASE, **{"skeinlab/c.py": body + self.H}))
        with self.assertRaises(DynamicImportRefused) as cm:
            module_closure(self.dir, ["skeinlab/a.py"])
        self.assertNotIn("does not define", str(cm.exception))

    def test_b1_closure_leaves_out_the_dispatcher_and_the_report(self):
        files = module_closure(ROOT, run_all.TRACK_B_CODE["B1"])
        for need in ("skeinlab/trackb.py", "skeinlab/stagekit.py", "skeinlab/claims.py", "skeinlab/tspcheck.py",
                     "skeinlab/tspexact.py", "skeinlab/util.py", "skeinlab/__init__.py"):
            self.assertIn(need, files)
        for out in ("run_all.py", "skeinlab/report.py", "skeinlab/status.py", "skeinlab/params.py",
                    "skeinlab/states.py"):
            self.assertNotIn(out, files)
        # card S1-R4: with the interpreter named (card S1-R5: the pinned interpreter B1's own runs in)
        self.assertEqual(run_all.stage_version("B1"),
                         named_version(stage_code_version(ROOT, run_all.TRACK_B_CODE["B1"]), pinned=True))
        self.assertEqual(run_all.stage_version("A3"), named_version(code_version(ROOT)))

    def test_run_all_reexports_the_stage_kit(self):
        from skeinlab import stagekit
        for name in ("MISSING_FILE_SHA256", "StageRefused", "proof_evidence", "seconds", "source_digest",
                     "write_json"):
            self.assertIs(getattr(run_all, name), getattr(stagekit, name), name)
        self.assertTrue(issubclass(run_all.Ctx, stagekit.Ctx))
        self.assertIs(run_all._B1Helpers, stagekit.Helpers)
        # run_all.py is outside B1's code version, so its Ctx may only add Track A's index: evidence and add, which
        # write claim content, must be stagekit's
        self.assertEqual(sorted(k for k in vars(run_all.Ctx) if not k.startswith("__") or k == "__init__"),
                         ["__init__"])
        self.assertEqual(sorted(set(vars(run_all.Ctx(None, None, None, None, None, None, 0)))
                                - set(vars(stagekit.Ctx(None, None, None, None, None, None, 0)))), ["pindex"])


class SourceFollowerRefusals(TempDir):
    """Card S1-R1 (finding A6R3-N1): each pattern that name-following silently missed (REVIEW-A6-R3, V5 to V10) is
    refused; V8 (a method reached only through an argument's class) is stated in source_digest's docstring."""
    VARIANTS = {
        "v5": "def helper():\n    return 1\n\n\ndef root(*, h=helper):\n    return h()\n",
        "v6a": ("def deco(f):\n    def w(*a):\n        return f(*a)\n    return w\n\n\n@deco\ndef root():\n"
                "    return 1\n"),
        "v6b": ("import functools\n\n\ndef deco(f):\n    @functools.wraps(f)\n    def w(*a):\n        return f(*a)\n"
                "    return w\n\n\n@deco\ndef root():\n    return 1\n"),
        "v7": "def helper():\n    return 1\n\n\ndef root():\n    return globals()['helper']()\n",
        "v9": "class K:\n    @staticmethod\n    def s():\n        return 1\n\n\ndef root():\n    return K.s()\n",
        "v10": "class Rule:\n    pass\n\n\nRULES = (Rule,)\n\n\ndef root():\n    return RULES[0]\n",
        "plain": "def helper():\n    return 1\n\n\ndef root():\n    return helper()\n",
    }

    def setUp(self):
        super().setUp()
        import importlib
        import sys
        pkg = "skeinlabtoys1r1"            # outside the standard library, so source_digest follows it
        files = {pkg + "/__init__.py": ""}
        files.update({pkg + "/" + k + ".py": v for k, v in self.VARIANTS.items()})
        write_tree(self.dir, files)
        sys.path.insert(0, self.dir)
        self.addCleanup(sys.path.remove, self.dir)
        for k in list(sys.modules):
            if k.startswith(pkg):
                del sys.modules[k]
        self.mods = {k: importlib.import_module(pkg + "." + k) for k in self.VARIANTS}

    def test_each_missed_pattern_is_refused(self):
        for k in ("v5", "v6a", "v6b", "v7", "v9", "v10"):
            with self.assertRaises(run_all.StageRefused, msg=k):
                run_all.source_digest([self.mods[k].root])

    def test_a_plain_helper_is_still_followed(self):
        _, parts = run_all.source_digest([self.mods["plain"].root])
        self.assertEqual(parts, ["skeinlabtoys1r1.plain.helper", "skeinlabtoys1r1.plain.root"])


class StageGates(unittest.TestCase):
    def test_track_b_runs_in_an_interpreter_of_its_own(self):
        """Card S1-R4 (replacing S1's stage_context): each Track B stage runs in its own interpreter, started with its
        worker module's command, so it never sees run_all.py or a module outside its closure (tests/test_s1r4.py)."""
        from skeinlab import stage_b1
        self.assertEqual(sorted(run_all.WORKERS), sorted(run_all.TRACK_B_CODE))
        self.assertEqual(run_all.worker_command("B1"), stage_b1.COMMAND)

    def test_a_stale_track_b_stage_is_not_reused(self):
        v = run_all.stage_version("B1")
        run_all.check_versions([{"name": "A3", "code_version": "old", "inputs": {}},
                                {"name": "B1", "code_version": v, "inputs": {}}],
                               {"A3": "new", "B1": v}, set())                # Track A: informational only
        with self.assertRaises(run_all.StageRefused):
            run_all.check_versions([{"name": "B1", "code_version": "0" * 64, "inputs": {}}], {"B1": v}, set())


class SplitRun(unittest.TestCase):
    """One small run, then --stage B1 reruns against it (the real migration is the same with config full)."""

    @classmethod
    def setUpClass(cls):
        cls.dir = tempfile.mkdtemp(prefix="skeinlab-s1-run-")
        cls.out = os.path.join(cls.dir, "out")
        assert quiet_main(["--config", "small", "--out", cls.out]) == 0
        cls.track_a = read_bytes(os.path.join(cls.out, "claims.jsonl"))
        cls.b1 = read_bytes(os.path.join(cls.out, "claims", "B1.jsonl"))
        cls.report = read_bytes(os.path.join(cls.out, "REPORT.md"))
        cls.manifest = read_bytes(os.path.join(cls.out, "stages.json"))

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.dir)

    def copy(self, name):
        d = os.path.join(self.dir, name)
        shutil.copytree(self.out, d)
        return d

    def test_the_store_files_and_their_versions(self):
        self.assertEqual(run_all.store_paths(self.out), [os.path.join(self.out, "claims.jsonl"),
                                                        os.path.join(self.out, "claims", "B1.jsonl")])
        a = [loads_strict(x) for x in self.track_a.decode("utf-8").splitlines()]
        b = [loads_strict(x) for x in self.b1.decode("utf-8").splitlines()]
        self.assertTrue(a and b)
        self.assertFalse(any(r["statement"]["formal"].get("milestone") == "B1" for r in a))
        self.assertTrue(all(r["statement"]["formal"].get("milestone") == "B1" for r in b))
        self.assertEqual({r["evidence"]["code_version"] for r in a}, {run_all.stage_version("A3")})
        self.assertEqual({r["evidence"]["code_version"] for r in b}, {run_all.stage_version("B1")})
        man = loads_strict(self.manifest.decode("utf-8"))
        for s in man["stages"]:
            self.assertEqual(s["claims"]["file"], run_all.stage_store(s["name"]))
            self.assertEqual(s["code_version"], run_all.stage_version(s["name"]))
        self.assertIn(b"`claims.jsonl` ", self.report)
        self.assertIn(b"`claims/B1.jsonl` ", self.report)

    def test_rerunning_b1_keeps_track_a_byte_for_byte(self):
        d = self.copy("rerun")
        self.assertEqual(quiet_main(["--config", "small", "--out", d, "--stage", "B1"]), 0)
        self.assertEqual(read_bytes(os.path.join(d, "claims.jsonl")), self.track_a)
        self.assertEqual(read_bytes(os.path.join(d, "claims", "B1.jsonl")), self.b1)
        self.assertEqual(read_bytes(os.path.join(d, "REPORT.md")), self.report)
        self.assertEqual(read_bytes(os.path.join(d, "stages.json")), self.manifest)

    def test_a_pre_s1_tree_migrates(self):
        """A tree written before card S1: B1's claims at the end of claims.jsonl, manifest entries without a file
        key. --stage B1 cuts claims.jsonl back to Track A's lines and writes claims/B1.jsonl."""
        d = self.copy("old")
        with open(os.path.join(d, "claims.jsonl"), "ab") as fh:
            fh.write(self.b1)
        os.remove(os.path.join(d, "claims", "B1.jsonl"))
        man = loads_strict(self.manifest.decode("utf-8"))
        for s in man["stages"]:
            del s["claims"]["file"]
        with open(os.path.join(d, "stages.json"), "w", encoding="utf-8", newline="\n") as fh:
            fh.write(canonical_json(man) + "\n")
        self.assertEqual(quiet_main(["--config", "small", "--out", d, "--stage", "B1"]), 0)
        self.assertEqual(read_bytes(os.path.join(d, "claims.jsonl")), self.track_a)
        self.assertEqual(read_bytes(os.path.join(d, "claims", "B1.jsonl")), self.b1)
        self.assertEqual(read_bytes(os.path.join(d, "stages.json")), self.manifest)

    def test_a_refused_closure_stops_before_any_file_changes(self):
        d = self.copy("refused")
        before = {os.path.join(b, n): read_bytes(os.path.join(b, n)) for b, _, fs in os.walk(d) for n in fs}

        def refuse(root, starts):
            raise DynamicImportRefused("planted by the test")

        saved = run_all.stage_code_version
        run_all.stage_code_version = refuse
        try:
            self.assertEqual(quiet_main(["--config", "small", "--out", d, "--stage", "B1"]), 2)
        finally:
            run_all.stage_code_version = saved
        self.assertEqual({os.path.join(b, n): read_bytes(os.path.join(b, n)) for b, _, fs in os.walk(d) for n in fs},
                         before)
        self.assertEqual(self.left(d), [])                  # card S1-R2: refused before staging, too

    def tree(self, d):
        return {os.path.relpath(os.path.join(b, n), d): read_bytes(os.path.join(b, n))
                for b, _, fs in os.walk(d) for n in fs}

    def left(self, d):
        """Card S1-R3: the per-run folders and the lock left beside d."""
        return (run_all._siblings(d, run_all.STAGING) + run_all._siblings(d, run_all.PREVIOUS) +
                ([d + run_all.LOCK] if os.path.exists(d + run_all.LOCK) else []))

    def test_a_refusal_inside_a_stage_leaves_the_results_unchanged(self):
        """Card S1-R2 (finding F2, Codex F's late refusal): a lemma checker given a keyword-only default is refused by
        source_digest inside the B1 stage, after its files were rewritten in the staging folder; the output folder
        is byte for byte as before and the unfinished run stays in its staging folder. Card S1-R3: the next run
        leaves that folder alone (it is not its own), publishes, and releases the lock. Card S1-R4: B1 runs in an
        interpreter of its own, which a change made in this process cannot reach, so the refusal is planted after the
        stage's interpreter has written its files (tests/test_s1r4.py refuses inside that interpreter)."""
        d = self.copy("late")
        before = self.tree(d)
        real = run_all.run_worker

        def late(name, ctx, *args):
            real(name, ctx, *args)
            raise run_all.StageRefused("planted by the test after stage " + name + " wrote its files")

        run_all.run_worker = late
        try:
            self.assertEqual(quiet_main(["--config", "small", "--out", d, "--stage", "B1"]), 2)
        finally:
            run_all.run_worker = real
        self.assertEqual(self.tree(d), before)
        unfinished = self.left(d)
        self.assertEqual(len(unfinished), 1)
        self.assertTrue(os.path.isdir(unfinished[0]) and run_all.STAGING in unfinished[0])
        self.assertEqual(quiet_main(["--config", "small", "--out", d, "--stage", "B1"]), 0)
        self.assertEqual(self.left(d), unfinished)
        self.assertEqual(read_bytes(os.path.join(d, "claims", "B1.jsonl")), self.b1)
        self.assertEqual(self.tree(d), before)
        shutil.rmtree(unfinished[0])

    def test_a_change_during_the_run_is_not_published(self):
        """Card S1-R4 (outside design review; Bazel's concurrent-change guard): an input that changed after its stage
        read it, or a kept code file saved during the run, stops the run before results are written; the output folder
        is byte for byte as before."""
        d = self.copy("guard")
        before = self.tree(d)
        real_w, real_u, real_c = run_all.run_worker, run_all.input_unchanged, run_all.changed_since_kept
        state = {"after": False}

        def worker(*args):
            res = real_w(*args)
            state["after"] = True
            return res

        def unchanged(path, mark):           # the lemma file "changes" once B1's interpreter has read it
            return not (state["after"] and path.endswith("B1-LEMMAS.md")) and real_u(path, mark)

        for label, patch in (("input", lambda: setattr(run_all, "input_unchanged", unchanged)),
                             ("code", lambda: setattr(run_all, "changed_since_kept", lambda: "planted.py"))):
            state["after"] = False
            run_all.run_worker = worker
            patch()
            buf = io.StringIO()
            try:
                with contextlib.redirect_stdout(buf):
                    code = run_all.main(["--config", "small", "--out", d, "--stage", "B1"])
            finally:
                run_all.run_worker, run_all.input_unchanged, run_all.changed_since_kept = real_w, real_u, real_c
            self.assertEqual(code, 2, label)
            self.assertIn("changed" + (" while the run was going" if label == "input" else " on disk"), buf.getvalue())
            self.assertEqual(self.tree(d), before, label)
            for path in run_all._siblings(d, run_all.STAGING):
                shutil.rmtree(path)
            self.assertEqual(self.left(d), [], label)

    def test_a_malformed_manifest_is_refused_before_any_change(self):
        """Card S1-R2 (finding I3): fields check_reuse, check_versions and main read are checked first."""
        man = loads_strict(self.manifest.decode("utf-8"))
        self.assertIsNone(run_all.manifest_refusal(man))
        for path, value in ((("stages", 0, "code_version"), None), (("stages", 0, "code_version"), ...),
                            (("stages", -1, "code_version"), 7), (("stages", 0, "claims", "lines"), "3"),
                            (("stages", 0, "claims", "lines"), True), (("stages", 0, "log", "sha256"), None),
                            (("stages", 0, "files"), []), (("stages", 0, "name"), ...), (("stages",), {})):
            bad = loads_strict(self.manifest.decode("utf-8"))
            box = bad
            for k in path[:-1]:
                box = box[k]
            if value is ...:
                del box[path[-1]]
            else:
                box[path[-1]] = value
            self.assertIsNotNone(run_all.manifest_refusal(bad), (path, value))
        d = self.copy("malformed")
        del man["stages"][0]["code_version"]
        with open(os.path.join(d, "stages.json"), "w", encoding="utf-8", newline="\n") as fh:
            fh.write(canonical_json(man) + "\n")
        before = self.tree(d)
        self.assertEqual(quiet_main(["--config", "small", "--out", d, "--stage", "B1"]), 2)
        self.assertEqual(self.tree(d), before)
        self.assertEqual(self.left(d), [])

    def test_an_interrupted_publish_is_refused(self):
        """Card S1-R2: OUT missing beside OUT.previous-<run id> means a publish stopped between its renames; refused."""
        d = self.copy("interrupted")
        os.rename(d, d + run_all.PREVIOUS + "1-test")
        try:
            self.assertEqual(quiet_main(["--config", "small", "--out", d, "--stage", "B1"]), 2)
            self.assertFalse(os.path.exists(d))
            self.assertEqual(self.left(d), [d + run_all.PREVIOUS + "1-test"])
        finally:
            os.rename(d + run_all.PREVIOUS + "1-test", d)

    def test_a_foreign_module_origin_stops_before_any_change(self):
        """Card S1-R2 (finding F1): main asks loaded_origins_refusal before any file changes."""
        d = self.copy("origin")
        before = self.tree(d)
        saved = run_all.loaded_origins_refusal
        run_all.loaded_origins_refusal = lambda root: "planted by the test"
        try:
            self.assertEqual(quiet_main(["--config", "small", "--out", d, "--stage", "B1"]), 2)
        finally:
            run_all.loaded_origins_refusal = saved
        self.assertEqual(self.tree(d), before)
        self.assertEqual(self.left(d), [])

    # card S1-R3 (findings R2-F2, R2-I2 and Codex F's open-data case)
    def test_a_held_lock_refuses_a_second_run(self):
        d = self.copy("locked")
        before = self.tree(d)
        with open(d + run_all.LOCK, "w", encoding="utf-8", newline="\n") as fh:
            fh.write("1-other\n")
        try:
            self.assertEqual(quiet_main(["--config", "small", "--out", d, "--stage", "B1"]), 2)
            self.assertEqual(self.tree(d), before)
            self.assertEqual(run_all.lock_holder(d), "1-other")
            self.assertEqual(run_all._siblings(d, run_all.STAGING), [])
        finally:
            os.remove(d + run_all.LOCK)

    def test_a_paused_publisher_publishes_only_its_own_run(self):
        """Codex F's paused-publisher control: run A has finished every stage and pauses just before publishing; run
        B starts on the same output folder and is refused (A holds the lock), touching nothing; A then publishes its
        own folder. Folders beside the output folder that no run of this one made (the S1-R2 names, another run's
        staging folder) are left as they were."""
        d = self.copy("paused")
        unrelated = [d + ".staging", d + ".previous", d + run_all.STAGING + "unrelated"]
        for path in unrelated:
            os.makedirs(path)
            with open(os.path.join(path, "marker.txt"), "w", encoding="utf-8", newline="\n") as fh:
                fh.write("unrelated\n")
        seen = []
        real = run_all.publish

        def paused(work, out, run_id):
            seen.extend([work, os.path.isdir(work)])
            seen.append(quiet_main(["--config", "small", "--out", out, "--stage", "B1"]))        # run B
            seen.append(os.path.isdir(work) and run_all.lock_holder(out) == run_id)
            return real(work, out, run_id)

        run_all.publish = paused
        try:
            self.assertEqual(quiet_main(["--config", "small", "--out", d, "--stage", "B1"]), 0)
        finally:
            run_all.publish = real
        self.assertEqual(seen[1:], [True, 2, True])
        self.assertFalse(os.path.exists(seen[0]))
        self.assertEqual(read_bytes(os.path.join(d, "claims", "B1.jsonl")), self.b1)
        self.assertEqual(self.left(d), [d + run_all.STAGING + "unrelated"])     # no lock, no folder of A's or B's
        for path in unrelated:
            self.assertEqual(read_bytes(os.path.join(path, "marker.txt")), b"unrelated\n")
            shutil.rmtree(path)

    def test_the_reused_stages_are_checked_in_the_copy(self):
        """Card S1-R3: check_reuse reads the run's own copy, so a change to the output folder after the check cannot
        reach the run (Codex F: verification preceded the copy)."""
        d = self.copy("copycheck")
        seen = []
        real = run_all.check_reuse

        def spy(out, config, upto, **kw):
            seen.append((out, bool(kw.get("whole"))))
            return real(out, config, upto, **kw)

        run_all.check_reuse = spy
        try:
            self.assertEqual(quiet_main(["--config", "small", "--out", d, "--stage", "B1"]), 0)
        finally:
            run_all.check_reuse = real
        # the reuse check, then (card S1-R6) the last check reading the tree whole: both in the run's own copy
        self.assertEqual([whole for _, whole in seen], [False, True])
        for out, _ in seen:
            self.assertTrue(os.path.basename(out).startswith(os.path.basename(d) + run_all.STAGING), out)

    def test_stage_inputs_are_recorded_and_checked_on_reuse(self):
        """Codex F's open-data case: every file outside the output folder a stage read is in its manifest entry with
        its SHA-256, and check_reuse refuses a reused stage whose input has changed."""
        man = loads_strict(self.manifest.decode("utf-8"))
        entries = {s["name"]: s for s in man["stages"]}
        from skeinlab import stagekit, trackb
        lemma = trackb.LEMMA_FILE
        # card S1-R4: and the gate file (absent until card A6-R4); card A6-R4: and the review it names for B1's lemmas
        gate_path = os.path.join(run_all.ROOT, *stagekit.GATE_FILE.split("/"))
        want = {lemma: run_all.file_sha256(os.path.join(run_all.ROOT, *lemma.split("/"))),
                stagekit.GATE_FILE: run_all.file_sha256(gate_path) if os.path.exists(gate_path) else run_all.ABSENT}
        if os.path.exists(gate_path):
            gate = loads_strict(read_bytes(gate_path).decode("utf-8"))
            for pid, e in gate["proofs"].items():
                if pid.startswith(trackb.MS + ":"):
                    want[e["review"]] = run_all.file_sha256(os.path.join(run_all.ROOT, *e["review"].split("/")))
        self.assertEqual(entries["B1"]["inputs"], want)
        self.assertIn(run_all.A6_PROOF_FILE, entries["A6c"]["inputs"])
        self.assertIsNone(run_all.manifest_refusal(man))
        d = self.copy("inputs")
        entries["B1"]["inputs"][lemma] = "0" * 64

        def save():
            with open(os.path.join(d, "stages.json"), "w", encoding="utf-8", newline="\n") as fh:
                fh.write(canonical_json(man) + "\n")

        save()                  # card S1-R5: the entry's inputs digest no longer matches
        with self.assertRaises(run_all.StageRefused) as cm:
            run_all.check_reuse(d, "small", len(run_all.STAGES))
        self.assertIn("B1: its recorded inputs do not match their recorded SHA-256", str(cm.exception))
        entries["B1"]["inputs_sha256"] = run_all.sha256_of_obj(entries["B1"]["inputs"])
        save()                  # with the digest made to match, the input itself differs from the disk
        with self.assertRaises(run_all.StageRefused) as cm:
            run_all.check_reuse(d, "small", len(run_all.STAGES))
        self.assertIn(lemma, str(cm.exception))
        entries["B1"]["inputs"] = {lemma: 7}
        self.assertIsNotNone(run_all.manifest_refusal(man))

    def test_check_reuse_reads_each_file_and_refuses_a_change(self):
        n = len(run_all.STAGES)
        files, _, kept = run_all.check_reuse(self.out, "small", n)
        self.assertEqual(sorted(files), ["claims.jsonl", "claims/B1.jsonl"])
        self.assertEqual(b"".join(files["claims/B1.jsonl"]), self.b1)
        d = self.copy("tampered")
        path = os.path.join(d, "claims", "B1.jsonl")
        lines = run_all._lines(path)
        lines[-1] = lines[-1][:-2] + b" \n"                    # one changed byte in B1's last line
        with open(path, "wb") as fh:
            fh.write(b"".join(lines))
        with self.assertRaises(run_all.StageRefused):
            run_all.check_reuse(d, "small", n)
        self.assertEqual(len(run_all.check_reuse(d, "small", n - 1)[0]), 1)   # Track A alone still verifies
        man = loads_strict(self.manifest.decode("utf-8"))
        man["stages"][-1]["claims"]["file"] = "claims.jsonl"
        d2 = self.copy("misfiled")
        with open(os.path.join(d2, "stages.json"), "w", encoding="utf-8", newline="\n") as fh:
            fh.write(canonical_json(man) + "\n")
        with self.assertRaises(run_all.StageRefused):
            run_all.check_reuse(d2, "small", n)


if __name__ == "__main__":
    unittest.main()
