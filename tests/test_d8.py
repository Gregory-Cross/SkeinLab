"""Tests for card D8-2 (outside review of b603441, findings M1 to M9, M14, M15, G4, G8 and proposals P10 and P11). Each
refusal it added stands beside a control that passes. Run through `python run_tests.py`, which pins the interpreter:
the tests that run the pipeline in their own process need it."""
import ast
import contextlib
import copy
import gzip
import io
import os
import py_compile
import shutil
import subprocess
import sys
import tempfile
import unittest
from fractions import Fraction
from unittest import mock

import run_all
import skeinlab
from skeinlab import krylov_orbit as KQ
from skeinlab import stagekit, util
from skeinlab import states as ST
from skeinlab import trackb as TRACKB
from skeinlab import tspcheck as TC
from skeinlab import tspexact as TX
from skeinlab import tspinst as TI
from skeinlab.claims import ClaimError, load, make_claim
from skeinlab.linalg import certify_rank
from skeinlab.linalg_check import check_certificate
from skeinlab.holdout import read_log
from skeinlab.util import canonical_json, content_sha256, loads_strict
from tests.test_krq import run_stage_tests          # a function, so its tests are not collected here

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TIMEOUT = 600
PROBE = "SKEINLAB_D8_PROBE"


def ev(**extra):
    e = {"code_version": "test", "command": "test", "inputs": {}, "outputs": {}, "checker": "none"}
    e.update(extra)
    return e


def said(argv):
    """(exit status, text printed) of run_all.main in this process."""
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = run_all.main(argv)
    return code, buf.getvalue()


def put(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as fh:
        fh.write(data)


def get(path):
    with open(path, "rb") as fh:
        return fh.read()


class TempDir(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="skeinlab-d8-")
        self.addCleanup(shutil.rmtree, self.dir, True)


class Pins(TempDir):
    """M3: UTF-8 mode is pinned as the hash seed is, in runs, stage interpreters and the suite."""

    CODE = "from skeinlab.stagekit import pinned_refusal; print(pinned_refusal())"

    def refusal(self, *flags):
        p = subprocess.run([sys.executable, "-B"] + list(flags) + ["-c", self.CODE], cwd=ROOT, env=stagekit.pinned_env(),
                           capture_output=True, encoding="utf-8", timeout=TIMEOUT)
        self.assertEqual(p.returncode, 0, p.stderr)
        return p.stdout.strip()

    def test_the_other_utf8_mode_is_not_pinned(self):
        self.assertEqual(self.refusal("-X", "utf8=" + str(stagekit.PINNED_UTF8)), "None")
        other = str(1 - stagekit.PINNED_UTF8)
        self.assertIn("UTF-8 mode " + other, self.refusal("-X", "utf8=" + other))

    def test_the_pinned_interpreter_and_the_flags_name_the_same_mode(self):
        with mock.patch.object(stagekit, "interpreter", lambda: {"utf8_mode": 1 - stagekit.PINNED_UTF8}):
            self.assertEqual(stagekit.pinned_interpreter()["utf8_mode"], stagekit.PINNED_UTF8)
        self.assertEqual(stagekit.PINNED_FLAGS, ["-B", "-X", "utf8=" + str(stagekit.PINNED_UTF8)])
        self.assertEqual(stagekit.WORKER_FLAGS[:3], stagekit.PINNED_FLAGS)

    def test_the_launcher_pins_it(self):
        """The outside review's case: the seed already 0 and the other UTF-8 mode. The launcher starts again, pinned."""
        out = os.path.join(self.dir, "none")
        for env, want in ((stagekit.pinned_env(), "REFUSED: no " + run_all.MANIFEST),
                          (dict(stagekit.pinned_env(), SKEINLAB_PINNED_START="1"), "though it was started pinned")):
            p = subprocess.run([sys.executable, "-B", "-X", "utf8=" + str(1 - stagekit.PINNED_UTF8), "run_all.py", "--check",
                                "--out", out], cwd=ROOT, env=env, capture_output=True, encoding="utf-8", timeout=TIMEOUT)
            self.assertEqual(p.returncode, 2, p.stdout + p.stderr)
            self.assertIn(want, p.stdout)

    def suite(self, *args):
        env = dict(stagekit.pinned_env(), PYTHONHASHSEED="7")
        env[PROBE] = "1"
        p = subprocess.run([sys.executable, "-B", "-X", "utf8=" + str(1 - stagekit.PINNED_UTF8), "run_tests.py"] + list(args),
                           cwd=ROOT, env=env, capture_output=True, encoding="utf-8", timeout=TIMEOUT)
        return p.returncode, p.stdout + p.stderr

    def test_run_tests_pins_the_suite(self):
        code, text = self.suite("tests.test_d8.PinProbe")
        self.assertEqual(code, 0, text)
        self.assertIn("Ran 1 test", text)
        self.assertNotIn("skipped", text)
        self.assertEqual(self.suite("discover", "-s", "tests", "-p", "no_such_file*.py")[0], 5)      # zero tests fail
        self.assertEqual(self.suite("tests.test_d8.NoSuchClass")[0], 1)


class PinProbe(unittest.TestCase):
    @unittest.skipUnless(os.environ.get(PROBE), "run by Pins.test_run_tests_pins_the_suite")
    def test_this_process_is_pinned(self):
        self.assertIsNone(stagekit.pinned_refusal())
        self.assertNotIn("SKEINLAB_PINNED_TESTS", os.environ)


class BeforeAnyStage(TempDir):
    """M1 and M9: what a run refuses before its first stage. run_stages is replaced, so reaching it is the control."""

    def start(self, out):
        reached = []

        def stages(*args, **kw):
            reached.append(1)
            raise run_all.StageRefused("reached the stages")

        with mock.patch.object(run_all, "run_stages", stages):
            code, text = said(["--config", "small", "--out", out])
        self.assertEqual(code, 2, text)
        for path in run_all._siblings(out, run_all.STAGING) if reached else ():
            shutil.rmtree(path)
        self.assertEqual(run_all._siblings(out, run_all.STAGING), [], text)
        self.assertFalse(os.path.exists(out + run_all.LOCK))
        return bool(reached), text

    def test_a_stray_store_file_is_refused_first(self):
        out = os.path.join(self.dir, "out")
        put(os.path.join(out, "claims", "B1.jsonl"), b"")
        self.assertEqual(self.start(out)[0], True)                          # the control
        put(os.path.join(out, "claims", ".B1.jsonl.swp"), b"an editor's file")
        reached, text = self.start(out)
        self.assertFalse(reached)
        self.assertIn(".B1.jsonl.swp, which no stage writes", text)
        self.assertNotIn("rerun", text)
        self.assertEqual(get(os.path.join(out, "claims", ".B1.jsonl.swp")), b"an editor's file")      # nothing deleted

    def test_a_tree_that_cannot_be_copied_is_a_refusal(self):
        out = os.path.join(self.dir, "out")
        put(os.path.join(out, "claims.jsonl"), b"")

        def half(src, dst, *args, **kw):
            os.makedirs(dst)
            raise shutil.Error([("a", "b", "a dangling link")])

        with mock.patch.object(run_all.shutil, "copytree", half):
            reached, text = self.start(out)
        self.assertFalse(reached)
        self.assertIn("cannot be copied to work in", text)
        self.assertEqual(os.listdir(out), ["claims.jsonl"])
        self.assertEqual(self.start(out)[0], True)                          # the control

    def test_a_track_a_module_that_looks_at_a_file_is_refused(self):
        """The outside review's case: a switch file tested by os.path.exists in params.py, which Track B does not
        import. Before, a run completed and recorded nothing about it."""
        root = os.path.join(self.dir, "repo")
        for sub in ("skeinlab", "handoffs", "reviews"):
            shutil.copytree(os.path.join(ROOT, sub), os.path.join(root, sub), ignore=shutil.ignore_patterns("__pycache__"))
        shutil.copyfile(os.path.join(ROOT, "run_all.py"), os.path.join(root, "run_all.py"))
        path = os.path.join(root, "skeinlab", "params.py")
        put(path, get(path) + b"\n\ndef d8_switch():\n    import os\n    return os.path.exists(\"switch\")\n")
        p = subprocess.run([sys.executable] + stagekit.PINNED_FLAGS + ["run_all.py", "--config", "small", "--out",
                                                                       os.path.join(self.dir, "out")],
                           cwd=root, env=stagekit.pinned_env(), capture_output=True, encoding="utf-8", timeout=TIMEOUT)
        self.assertEqual(p.returncode, 2, p.stdout + p.stderr)
        self.assertIn("skeinlab/params.py reads os.path.exists", p.stdout)
        self.assertNotIn("census", p.stdout)
        self.assertEqual(os.listdir(self.dir), ["repo"])


class Labels(unittest.TestCase):
    """M2: the matrix of a label table is the checker's own c + M 1_e, and its columns the checker's own cities."""

    def labels(self, i, change=None):
        opt, g, others, _ = TX.held_karp(i.c)
        tours, _ = TX.walk_back(i.c, g, others, 0, opt, 10, i.symmetric)
        real = TX.label_tables
        R = {"failures": [], "work": {}}

        def tables(inst, tour):
            a, b = real(inst, tour)
            return change(inst, a, b) if change else (a, b)

        with mock.patch.object(TX, "label_tables", tables):
            return TRACKB.labels_by_tables(i, tours[0], opt, R), R["failures"]

    @staticmethod
    def drift(add):
        """Every b table computed, honestly, for a matrix with `add` more on one arc that is not e."""
        def change(inst, a, b):
            out = {}
            for e, (cm, g, others) in b.items():
                u, v = next((x, y) for x in range(inst.n) for y in range(x + 1, inst.n) if (x, y) not in (e, e[::-1]))
                bad = [list(r) for r in cm]
                bad[u][v] += add
                if inst.symmetric:
                    bad[v][u] += add
                _, h, o, _ = TX.held_karp(bad)
                out[e] = (bad, h, o)
            return a, out
        return change

    def test_a_table_of_another_matrix_is_refused(self):
        for fam in ("F1", "F8"):
            i = TI.family_instance(fam, "test", 5, 9)
            lab, failures = self.labels(i)
            opt, arg, _ = TX.brute_force(i)
            self.assertEqual((lab, failures), (TX.labels_by_enumeration(i, opt, arg[0])[0], []))      # the control
            lab, failures = self.labels(i, self.drift(1000))
            self.assertIsNone(lab)
            self.assertIn("is of another matrix than c + M 1_e", failures[0])

    def test_columns_named_otherwise_are_refused(self):
        def a_side(inst, a, b):
            return {s: (g, list(reversed(o))) for s, (g, o) in a.items()}, b

        def b_side(inst, a, b):
            return a, {e: (cm, g, list(reversed(o))) for e, (cm, g, o) in b.items()}

        for change in (a_side, b_side):
            lab, failures = self.labels(TI.family_instance("F8", "test", 5, 9), change)
            self.assertIsNone(lab)
            self.assertIn("names other cities than its checker", failures[0])


class HeldOut(unittest.TestCase):
    """M4: OPT is the dynamic program's bound only when a checked tour attains it; an open row decides nothing."""

    def test_opt_needs_a_tour_that_attains_the_bound(self):
        def R(cost, bound):
            return {"tours": {"ls": ([0, 1, 2], cost)}, "bounds": {} if bound is None else {"dp-potential": Fraction(bound)}}

        self.assertEqual(TRACKB.certified_opt(R(10, 10)), (10, None))
        for case, word in ((R(14, 10), "the best checked tour costs 14"), (R(14, None), "no dynamic-program bound")):
            opt, why = TRACKB.certified_opt(case)
            self.assertIsNone(opt)
            self.assertIn(word, why)

    @staticmethod
    def row(key, n, **kw):
        return dict({"key": key, "n": n, "family": key.split("/")[0], "metric": True, "opt": 10, "lp": "10", "one_tree": "10",
                     "U": 10}, **kw)

    def rows(self, **h1):
        return ([self.row("F1/n12/" + str(i), 12) for i in range(10)] + [self.row("F6/n9/0", 9)] +
                [self.row("H1/m1", 9, **dict({"opt": 14, "lp": "12", "one_tree": "12", "U": 14}, **h1))])

    def read(self, rows):
        return {k: v[0] for k, v in TRACKB.heldout_results(rows, 1).items()}

    def test_known_rows_read_yes_or_no(self):
        self.assertEqual(self.read(self.rows()), {"K1": "yes", "K2": "yes", "K3": "yes", "K4": "yes"})
        self.assertEqual(self.read(self.rows(opt=13))["K3"], "no")
        bad = self.rows()
        for r in bad[:2]:
            r["opt"] = 11
        self.assertEqual(self.read(bad)["K2"], "no")
        bad = self.rows()
        bad[10]["opt"] = 20
        self.assertEqual(self.read(bad)["K4"], "no")

    def test_an_open_row_reads_unknown(self):
        self.assertEqual(self.read(self.rows(opt=None)), {"K1": "yes", "K2": "yes", "K3": "unknown", "K4": "unknown"})
        rows = self.rows()
        rows[0]["opt"] = None
        self.assertEqual(self.read(rows)["K2"], "yes")          # 9 of 10 hold whatever the open one is
        rows[1]["lp"] = None
        self.assertEqual(self.read(rows)["K2"], "unknown")
        for r in rows[2:4]:
            r["opt"] = 11
        self.assertEqual(self.read(rows)["K2"], "no")           # at most 8 of 10 can hold
        rows = self.rows()
        rows[3]["one_tree"] = None
        self.assertEqual(self.read(rows)["K1"], "unknown")
        rows[10]["opt"] = 20
        rows[0]["opt"] = None
        self.assertEqual(self.read(rows)["K4"], "no")           # one over the maximum settles it


class Certificates(unittest.TestCase):
    def test_a_certificate_over_another_field_is_refused(self):
        """M5: [[2]] has rank 1 over Q and 0 over GF(2)."""
        q, two = certify_rank([[2]], None), certify_rank([[2]], 2)
        self.assertTrue(check_certificate([[2]], q, None)[0])
        self.assertTrue(check_certificate([[2]], two, 2)[0])
        for cert, field in ((q, 2), (two, None), (two, 3), (q, False), (two, "2")):
            ok, why = check_certificate([[2]], cert, field)
            self.assertFalse(ok)
            self.assertIn("not the field asked for", why)

    def test_blocks_must_partition_the_indices(self):
        """M6: overlapping, repeated and missing blocks."""
        eye = [[1, 0], [0, 1]]
        self.assertEqual(run_all.certify_blocks(eye, None)[:2], (2, True))          # the control
        for M, blocks in (([[1]], [[0], [0]]), (eye, [[0, 1], [1]]), (eye, [[0]]), (eye, [[0, 2], [1]])):
            with mock.patch.object(ST, "blocks", lambda m, b=blocks: b):
                total, ok, whys, _ = run_all.certify_blocks(M, None)
            self.assertEqual((total, ok, whys), (0, False, ["the blocks do not partition the indices"]))


class ControlsBeforeTheLook(TempDir):
    """C1 (SkeinRev's review of card 0007): a failed control stops the orbit test before its prediction is stored and
    before its look. That the look is taken when every control passes is test_krq's test_frozen_before_one_look."""

    def stopped(self, word, *patches):
        """Run the stage tests at config small, where the look is at t = 14, with a control made to fail."""
        real, asked = KQ.propose_krylov_orbit, []

        def propose(t):
            asked.append(t)
            a, counts, q = real(t)
            return (a, counts, (q[0], q[1] + 1) + q[2:]) if t == 12 and not patches else (a, counts, q)

        with contextlib.ExitStack() as stack:
            for p in (mock.patch.object(KQ, "propose_krylov_orbit", propose),) + patches:
                stack.enter_context(p)
            with self.assertRaises(run_all.StageRefused) as cm:
                run_stage_tests(self.dir, {})
        self.assertIn("the look at t = 14 is not taken, since a control failed: card 0007 control t=12: " + word, str(cm.exception))
        self.assertEqual(max(asked), 12)                                    # no proposal was made at t = 14
        looks = [e for e in read_log(os.path.join(self.dir, "holdout_log.jsonl")) if e["event"] == "look"]
        self.assertEqual(len(looks), 1)                                     # A6-R4's own, at t = 12
        recs = [r["statement"]["formal"] for r in load(os.path.join(self.dir, "claims.jsonl"))]
        self.assertIn(("a6-krylov-orbit-control", 12), [(f["type"], f.get("t")) for f in recs])
        self.assertNotIn(("a6-matchings-rank-prediction", 14), [(f["type"], f.get("t")) for f in recs])

    def test_a_control_the_checker_refuses(self):
        self.stopped("K: nonzero quotient Krylov residual")

    def test_a_control_with_another_rank(self):
        real = run_all.orbit_check

        def off(t, proposal):
            res, why = real(t, proposal)
            return (dict(res, rank=res["rank"] + 1), why) if t == 12 else (res, why)

        self.stopped("rank 9934, expected 9933", mock.patch.object(run_all, "orbit_check", off))


class Claims(unittest.TestCase):
    """M7: what a claim gives is always written out, and a conjecture gives unknown."""

    F = {"type": "t", "applies_to": "s"}

    def test_gives_has_no_default(self):
        with self.assertRaises(TypeError):
            make_claim(self.F, "t", "s", "computed", ev())
        ctx = stagekit.Ctx("small", "out", None, None, "a" * 64, "test", 0)
        with self.assertRaises(TypeError):
            ctx.add(self.F, "t", "s", "computed", ev())
        self.assertEqual(make_claim(self.F, "t", "s", "computed", ev(), "yes")["gives"], "yes")     # the control

    def test_a_conjecture_gives_unknown(self):
        for gives in ("yes", "no"):
            with self.assertRaises(ClaimError) as cm:
                make_claim(self.F, "t", "s", "conjecture", ev(stop="frozen"), gives)
            self.assertIn("a conjecture gives unknown", str(cm.exception))
        make_claim(self.F, "t", "s", "conjecture", ev(stop="frozen"), "unknown")                     # the control


class CheckerBoundary(unittest.TestCase):
    """M15: a malformed certificate that makes a checker raise is a refusal where trackb calls it."""

    def test_a_raise_becomes_a_refusal_that_names_the_checker(self):
        i = TI.family_instance("F1", "test", 5, 0)
        cases = ((TC.check_potential, (i.c, 0, None), "check_potential raised TypeError"),
                 (TC.check_one_tree, (i, None), "check_one_tree raised AttributeError"),
                 (TC.check_one_tree, (i, [1]), "check_one_tree raised AttributeError"))
        for f, args, word in cases:
            with self.assertRaises((TypeError, AttributeError)):
                f(*args)
            got = TRACKB._checked(f, *args)
            self.assertTrue(TC.refused(got))
            self.assertIn(word, got.reason)
        self.assertEqual(TRACKB._checked(TC.check_tour, i, [0, 1, 2, 3, 4]), TC.check_tour(i, [0, 1, 2, 3, 4]))   # controls
        self.assertIn("missing or repeated", TRACKB._checked(TC.check_tour, i, [0, 1, 1, 3, 4]).reason)

    def test_every_site_is_wrapped(self):
        """trackb calls a check of tspcheck directly only in its controls, where a raise must stop the run."""
        sites = []
        for f in ast.parse(get(os.path.join(ROOT, "skeinlab", "trackb.py"))).body:
            for node in ast.walk(f):
                g = node.func if isinstance(node, ast.Call) else None
                if isinstance(g, ast.Attribute) and isinstance(g.value, ast.Name) and g.value.id == "TC" and \
                        g.attr.startswith("check_"):
                    sites.append(f.name)
        self.assertEqual(set(sites), {"mutation_controls", "run_controls"})

    def test_the_solver_records_the_refusal(self):
        i = TI.family_instance("F1", "test", 6, 0)
        real = TRACKB.TB.one_tree_bound

        def broken(*args, **kw):
            best, _, traj, w = real(*args, **kw)
            return best, None, traj, w

        with mock.patch.object(TRACKB.TB, "one_tree_bound", broken):
            R = TRACKB.solve_instance(i, "T3", TRACKB.CONFIGS["small"])
        self.assertIn("raised AttributeError", R["refusals"]["one-tree"])
        self.assertNotIn("one-tree", R["bounds"])
        self.assertEqual(len(R["failures"]), 1)
        self.assertIn("one-tree", TRACKB.solve_instance(i, "T3", TRACKB.CONFIGS["small"])["bounds"])     # the control


class Content(TempDir):
    """G8 and P11: a .gz file is named by its decompressed bytes."""

    def test_the_digest_is_of_the_content(self):
        data = canonical_json({"a": list(range(400))}).encode() + b"\n"
        one, two = gzip.compress(data, 9, mtime=0), gzip.compress(data, 1, mtime=7)
        self.assertNotEqual(one, two)
        self.assertEqual(content_sha256("x.json.gz", one), content_sha256("x.json.gz", two))
        self.assertEqual(content_sha256("x.json.gz", one), util.sha256_hex(data))
        self.assertNotEqual(content_sha256("x.json", one), content_sha256("x.json", two))            # only .gz names
        others = {content_sha256("x.json.gz", b) for b in (gzip.compress(data + b" ", mtime=0), one[:-9], one + b"tail", data,
                                                            b"")}
        self.assertEqual(len(others), 5)                    # another content, a cut file, a tail, no gzip at all, nothing
        self.assertNotIn(util.sha256_hex(data), others)

    def test_every_record_uses_it(self):
        obj = {"a": [1, 2]}
        sha = stagekit.write_json(self.dir, "t.json.gz", obj)
        path = os.path.join(self.dir, "t.json.gz")
        want = util.sha256_hex(canonical_json(obj) + "\n")
        mark = util.read_mark()
        self.assertEqual((sha, util.file_sha256(path), util.peek_sha256(path)), (want,) * 3)
        self.assertEqual(util.reads_since(mark), [(os.path.abspath(path), want)])


class Interpreter(TempDir):
    """G4 and P10 (c): a version names the interpreter by what it is, not where it lies, and a difference is explained."""

    def test_the_folder_is_recorded_and_not_matched(self):
        it = stagekit.interpreter()
        self.assertEqual(set(it) - set(stagekit.interpreter_identity(it)), {"executable", "stdlib"})
        v = stagekit.named_version("d" * 64)
        with mock.patch.object(sys, "executable", os.path.join(self.dir, "python.exe")):
            self.assertEqual(stagekit.named_version("d" * 64), v)
        with mock.patch.object(stagekit, "stdlib_sha256", lambda: "0" * 64):
            self.assertNotEqual(stagekit.named_version("d" * 64), v)

    def test_the_library_digest_covers_every_source_file_but_installed_packages(self):
        for rel in ("a.py", "pkg/b.py", "pkg/deep/c.py", "site-packages/x.py", "pkg/__pycache__/b.py", "notes.txt"):
            put(os.path.join(self.dir, *rel.split("/")), rel.encode())
        digest, count = util.folder_digest(self.dir, stagekit.STDLIB_SKIP)
        self.assertEqual(count, 3)
        for rel, same in (("site-packages/x.py", True), ("pkg/__pycache__/b.py", True), ("notes.txt", True),
                          ("pkg/deep/c.py", False)):
            put(os.path.join(self.dir, *rel.split("/")), b"edited")
            self.assertEqual(util.folder_digest(self.dir, stagekit.STDLIB_SKIP)[0] == digest, same, rel)

    def test_a_library_that_cannot_be_named_gives_no_version(self):
        with mock.patch.object(stagekit, "_STDLIB", {}), \
                mock.patch.object(stagekit.sysconfig, "get_paths", lambda: {"stdlib": self.dir}):
            with self.assertRaises(stagekit.StageRefused) as cm:
                stagekit.named_version("d" * 64)
        self.assertIn("holds no .py file", str(cm.exception))

    def test_a_difference_names_the_part(self):
        it = stagekit.interpreter()
        v = stagekit.named_version("d" * 64)
        other = dict(it, utf8_mode=7, executable="elsewhere")
        self.assertEqual(stagekit.version_difference(v, it, "e" * 64, it), "the code files")
        self.assertEqual(stagekit.version_difference(v, it, "d" * 64, other),
                         "the interpreter (utf8_mode " + str(it["utf8_mode"]) + " then, 7 now)")
        both = stagekit.version_difference(v, it, "e" * 64, other)
        self.assertTrue(both.startswith("the code files and the interpreter (utf8_mode"), both)
        for old in (None, {"python": "x"}):
            self.assertIn("not known", stagekit.version_difference(v, old, "d" * 64, it))

    def test_a_stage_that_is_not_reused_says_why(self):
        v = run_all.stage_version("B1")
        s = {"name": "B1", "code_version": v, "inputs": {}, "interpreter": stagekit.pinned_interpreter()}
        run_all.check_versions([s], {"B1": v}, set())                                                 # the control
        with self.assertRaises(run_all.StageRefused) as cm:
            run_all.check_versions([dict(s, code_version="0" * 64)], {"B1": v}, set())
        self.assertIn("what differs: the code files", str(cm.exception))


TOY = ("from .stagerun import run\n\nCOMMAND = \"import skeinlab.stage_toy as w; w.main()\"\n\n\ndef body(ctx):\n    pass\n\n\n"
       "def main():\n    run(\"toy\", COMMAND, (\"skeinlab/stage_toy.py\",), body)\n")


class StaleBytecode(TempDir):
    """M14: a stage's interpreter reads no bytecode cache; an interpreter that did is refused with the cause."""

    def worker(self, flags):
        out = os.path.join(self.dir, "out")
        os.makedirs(out, exist_ok=True)
        req = {"stage": "toy", "config": "small", "out": out, "store": os.path.join(out, "claims", "toy.jsonl"), "prior": [],
               "fresh": True, "log": os.path.join(out, "log.jsonl"), "command": "test",
               "result": os.path.join(out, "worker-toy.json")}
        return subprocess.run([sys.executable] + flags + ["-c", "import skeinlab.stage_toy as w; w.main()", canonical_json(req)],
                              cwd=self.dir, env=stagekit.pinned_env(), capture_output=True, encoding="utf-8", timeout=TIMEOUT)

    def test_a_stale_cache_of_the_package_file_never_runs(self):
        pkg = os.path.join(self.dir, "skeinlab")
        shutil.copytree(os.path.join(ROOT, "skeinlab"), pkg, ignore=shutil.ignore_patterns("__pycache__"))
        put(os.path.join(pkg, "stage_toy.py"), TOY.encode())
        init = os.path.join(pkg, "__init__.py")
        text = get(init)
        put(init, text + b"D8 = 1\n")
        with mock.patch.object(sys, "pycache_prefix", None):           # this process's own cache is switched off
            py_compile.compile(init, doraise=True, invalidation_mode=py_compile.PycInvalidationMode.TIMESTAMP)
        st = os.stat(init)
        put(init, text + b"D8 = 2\n")                                   # another code, the same size and time
        os.utime(init, ns=(st.st_atime_ns, st.st_mtime_ns))
        code = "import skeinlab; print(skeinlab.D8, skeinlab.SELF_CHECKED)"
        p = subprocess.run([sys.executable, "-B", "-c", code], cwd=self.dir, env=stagekit.pinned_env(), capture_output=True,
                           encoding="utf-8", timeout=TIMEOUT)
        self.assertEqual(p.stdout.split(), ["1", "False"], p.stderr)    # the fixture: without the flag, the cache runs
        p = self.worker(stagekit.WORKER_FLAGS)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)

    def test_the_refusal_names_the_cache(self):
        self.assertIsNone(run_all.loaded_origins_refusal(ROOT))                                      # the control
        with mock.patch.object(skeinlab, "SELF_CHECKED", False):
            self.assertIn("delete the folder skeinlab/__pycache__", run_all.loaded_origins_refusal(ROOT))


class PublishedOutputs(unittest.TestCase):
    """M8 and the 40 + 1 statements, on one small run."""

    @classmethod
    def setUpClass(cls):
        cls.dir = tempfile.mkdtemp(prefix="skeinlab-d8-run-")
        cls.out = os.path.join(cls.dir, "out")
        code, text = said(["--config", "small", "--out", cls.out])
        assert code == 0, text[-3000:]

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.dir, True)

    def tree(self, name):
        d = os.path.join(self.dir, name)
        shutil.copytree(self.out, d)
        return d

    def check(self, d):
        return said(["--check", "--out", d])

    def test_the_intact_tree_and_a_recompressed_file_read_as_stored(self):
        d = self.tree("intact")
        code, text = self.check(d)
        self.assertEqual(code, 0, text)
        self.assertNotIn("note:", text)
        path = os.path.join(d, run_all.UNKNOWNS)
        put(path, gzip.compress(gzip.decompress(get(path)), 1, mtime=7))
        self.assertNotEqual(get(path), get(os.path.join(self.out, run_all.UNKNOWNS)))
        self.assertEqual(self.check(d)[0], 0)

    def test_an_edited_report_and_a_lost_list_are_refused(self):
        d = self.tree("edited")
        path = os.path.join(d, "REPORT.md")
        intact = get(path)
        self.assertIn(b"reads yes", intact)
        edited = intact.replace(b"reads yes", b"reads no", 1)
        put(path, edited)
        code, text = self.check(d)
        self.assertEqual(code, 2, text)
        self.assertIn("REPORT.md does not match its recorded SHA-256", text)
        mpath = os.path.join(d, run_all.MANIFEST)
        man = loads_strict(get(mpath).decode("utf-8"))
        honest = copy.deepcopy(man)
        man["outputs"]["REPORT.md"] = util.sha256_hex(edited)           # the manifest edited to match
        put(mpath, (canonical_json(man) + "\n").encode())
        code, text = self.check(d)
        self.assertEqual(code, 2, text)
        self.assertIn("REPORT.md is not what this code writes from the claims", text)
        put(path, intact)
        put(mpath, (canonical_json(honest) + "\n").encode())
        self.assertEqual(self.check(d)[0], 0)                           # the control
        os.remove(os.path.join(d, run_all.UNKNOWNS))
        code, text = self.check(d)
        self.assertEqual(code, 2, text)
        self.assertIn(run_all.UNKNOWNS + " is missing", text)

    def test_another_versions_outputs_are_not_built_again(self):
        d = self.tree("other")
        mpath = os.path.join(d, run_all.MANIFEST)
        man = loads_strict(get(mpath).decode("utf-8"))
        self.assertEqual(man["outputs_version"], run_all.stage_version("A1-A2"))
        man["outputs_version"] = "0" * 64
        put(mpath, (canonical_json(man) + "\n").encode())
        code, text = self.check(d)
        self.assertEqual(code, 0, text)
        self.assertIn("were not built again to compare: the code that wrote them is another version", text)
        for key, word in (("outputs_version", "its outputs are not"), ("outputs", "was written before card D8-2")):
            del man[key]
            if key == "outputs":
                man.pop("outputs_version", None)
            put(mpath, (canonical_json(man) + "\n").encode())
            code, text = self.check(d)
            self.assertEqual(code, 2, text)
            self.assertIn(word, text)

    def test_statements_name_statements_and_not_claims(self):
        recs = load(os.path.join(self.out, "claims.jsonl"))
        ids, sids = {r["id"] for r in recs}, {r["statement_id"]: r for r in recs}
        seen = {"discovery-reaches-rank": 0, "planted-control": 0}
        for r in recs:
            f = r["statement"]["formal"]
            if f["type"] in seen:
                named = f["prediction" if f["type"] == "discovery-reaches-rank" else "identity"]
                self.assertEqual(sids[named]["statement"]["formal"]["type"],
                                 "gluing-prediction" if f["type"] == "discovery-reaches-rank" else "identity-heldout")
                seen[f["type"]] += 1
            self.assertFalse(ids & set(str(v) for v in f.values()), f["type"])       # no statement names a claim
        self.assertTrue(all(seen.values()), seen)


if __name__ == "__main__":
    unittest.main()
