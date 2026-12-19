"""Tests for card S1-R4 (Codex F's recheck of S1-R3, 2026-12-16-CODEX-F-SKEINLAB-S1-R3-RECHECK, with Claude A's
decisions on it). The threat model is unchanged: accidental drift, not a hostile author.

- The gate (R3-F1 to R3-F3, closed by construction): a proof binds the code version of the stage writing it and the
  files read so far, and reads yes only while both match what its review read (reviews/gate.json). Each of Codex F's
  five escaping pairs changes the code version, so the gated proof reads unknown ("re-review") while the finer,
  advisory source binding stays the same.
- The stage's own interpreter: a method attached to a closure class from a file outside the closure changes the
  answer in one process while the closure's version stays the same (the sixth pair, found in writing S1-R4); in the
  stage's interpreter that file never runs, and an interpreter that has loaded it is refused (Claude A's
  preloaded-module control).
- R3-F4: a read at import time is an input of every stage, and so is a file found absent.
- R3-I1: a lock that cannot be removed leaves the run's status and a marker; R3-I2: recovery is found whatever the
  case; R3-I3: a new entry without inputs, and an old one holding proofs, are refused; R3-N1: the dispatcher checks
  its own code against its bytes.
Codex F's three proposed permanent checks are here: the swapped-unit pair, the read moved to import time, and the
paused losing reader. Both editions of every pair are written at the same paths."""
import ast
import contextlib
import hashlib
import importlib
import io
import linecache
import os
import shutil
import subprocess
import sys
import tempfile
import time
import unittest

import run_all
import skeinlab
from skeinlab import stagekit
from skeinlab.util import DynamicImportRefused, canonical_json, loads_strict, module_closure, sha256_of_obj

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PKG = os.path.join(ROOT, "skeinlab")


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)


def quiet_main(argv):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = run_all.main(argv)
    return code, buf.getvalue()


class TempDir(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="skeinlab-s1r4-")
        self.addCleanup(shutil.rmtree, self.dir, True)


class Copy(TempDir):
    """A copy of the whole package under self.dir, imported as skeinlab in place of the real one and put back after
    (test_s1r3.PackageCopy's method; no tests of its own)."""

    def setUp(self):
        super().setUp()
        shutil.copytree(PKG, os.path.join(self.dir, "skeinlab"), ignore=shutil.ignore_patterns("__pycache__"))
        self.saved = {n: m for n, m in sys.modules.items() if n == "skeinlab" or n.startswith("skeinlab.")}
        self.meta = list(sys.meta_path)
        self.drop()
        sys.path.insert(0, self.dir)
        self.addCleanup(self.restore)

    def drop(self):
        for n in [n for n in sys.modules if n == "skeinlab" or n.startswith("skeinlab.")]:
            del sys.modules[n]
        importlib.invalidate_caches()
        linecache.clearcache()

    def restore(self):
        self.drop()
        sys.modules.update(self.saved)
        sys.meta_path[:] = self.meta
        sys.path.remove(self.dir)

    def fresh(self, *names):
        """A fresh import of the copy (a new snapshot and new read logs): the modules named."""
        self.drop()
        return [importlib.import_module("skeinlab." + m) for m in names]

    def put(self, rel, text):
        write(os.path.join(self.dir, *rel.split("/")), text)


# Codex F's extended pairs that escaped S1-R3 (SOURCE: extended.json of his recheck, rows unit-order,
# unit-default-order, unit-attribute-order, method-alias and named-method), copied as data; @E@ is the edition.
UNITS = ("class Minutes(int):\n    def ticks(self):\n        return 60 * int(self)\n"
         "class Seconds(int):\n    def ticks(self):\n        return int(self)\n")
F_PAIRS = {
    "unit-order": (UNITS + "units = @E@\ndef root(n): return units[0].ticks() if n > 4 else 0\n",
                   "(Minutes(1), Seconds(1))", "(Seconds(1), Minutes(1))", False),
    "unit-default-order": (UNITS + "units = @E@\ndef root(n,units=units): return units[0].ticks() if n > 4 else 0\n",
                           "(Minutes(1), Seconds(1))", "(Seconds(1), Minutes(1))", False),
    "unit-attribute-order": (UNITS + "units = @E@\nclass Box:\n    modes = units\n"
                             "def root(n): return Box.modes[0].ticks() if n > 4 else 0\n",
                             "(Minutes(1), Seconds(1))", "(Seconds(1), Minutes(1))", False),
    "method-alias": ("def get_price(self): return @E@\nclass Box: pass\nBox.price=get_price\n"
                     "def root(n): return Box().price() if n > 4 else 0\n", "1", "2", False),
    "named-method": ("from collections import namedtuple\nScale=namedtuple(\"Scale\",\"x\")\n"
                     "def to_ticks(self): return @E@ * self.x\nScale.ticks=to_ticks\n"
                     "def root(n,t): return t.ticks() if n > 4 else 0\n", "1", "2", True),
}


def as_reviewed(k, u, values):
    """Card S1-R5: within a fresh import of the copy (stagekit k, util u), every proof id reads as reviewed at the gate
    values `values` by a review file reviews/REVIEW-T.md, whose read is recorded as gate_entry records a real one (a
    caller may no longer hand proof_evidence the gate values itself). Card S1-R6: recorded in the gate reader's log."""
    path = os.path.join(k.ROOT, "reviews", "REVIEW-T.md")

    def entry(proof_id):
        u._record(path, "cd" * 32, gate=True)
        return {k.CODE_KEY: values[k.CODE_KEY], k.INPUTS_KEY: values[k.INPUTS_KEY]}, {"reviews/REVIEW-T.md": "cd" * 32}, None

    k.gate_entry = entry


class Gate(Copy):
    """R3-F1 to R3-F3: the gate catches every escaping pair through the code version. Card S1-R5: each proof binds a
    proof file (proof.md in the copy), read before its key is taken, and names it (files=)."""

    def proof_file(self, k):
        """{"proof.md": its SHA-256}, read through the copy's util (so it is among the reads the key covers)."""
        path = os.path.join(self.dir, "proof.md")
        if not os.path.exists(path):
            write(path, "the proof\n")
        return {"proof.md": k.file_sha256(path)}

    def edition(self, text):
        self.put("skeinlab/sample.py", text)
        k, u, m = self.fresh("stagekit", "util", "sample")
        version = k.named_version(u.stage_code_version(self.dir, ["skeinlab/sample.py"]))
        args = (m.Scale(1),) if hasattr(m, "Scale") else ()
        probe = [k.probe_call(m.root, n, *args) for n in (1, 2, 3, 4)]
        answer = k.probe_call(m.root, 5, *args)
        src = k.source_digest([m.root])[0]
        ctx = k.Ctx("small", os.path.join(self.dir, "out"), None, os.path.join(self.dir, "log"), version, "test", 0)
        bound = k.gate_bound(ctx, dict(self.proof_file(k), source=src, probe=sha256_of_obj(probe)))
        return k, u, ctx, bound, src, probe, answer

    def test_each_escaping_pair_reads_re_review(self):
        for name, (text, one, two, _) in sorted(F_PAIRS.items()):
            k1, u1, ctx1, b1, s1, p1, a1 = self.edition(text.replace("@E@", one))
            own = {x: v for x, v in b1.items() if x not in (k1.CODE_KEY, k1.INPUTS_KEY)}   # its own bound objects
            as_reviewed(k1, u1, b1)                                      # the review read edition 1
            ev, same = k1.proof_evidence(ctx1, "m", "r", b1, own, {"R": "a" * 64}, {}, "T:" + name, files=["proof.md"])
            self.assertTrue(same, name)
            k2, u2, ctx2, b2, s2, p2, a2 = self.edition(text.replace("@E@", two))
            self.assertEqual((s1, p1), (s2, p2), name)        # the pair still escapes the source binding and probe
            self.assertNotEqual(a1, a2, name)                  # while the answer beyond the probe changes
            self.assertNotEqual(b1[k2.CODE_KEY], b2[k2.CODE_KEY], name)
            as_reviewed(k2, u2, b1)
            ev, same = k2.proof_evidence(ctx2, "m", "r", b2, own, {"R": "a" * 64}, {}, "T:" + name, files=["proof.md"])
            self.assertFalse(same, name)
            self.assertTrue(ev["stop"].startswith("re-review: the stage's code_version differ"), ev["stop"])

    def test_a_proof_must_be_gated(self):
        ctx = stagekit.Ctx("small", self.dir, None, None, "a" * 64, "test", 0)
        with self.assertRaises(stagekit.StageRefused):
            stagekit.proof_evidence(ctx, "m", "r", {"f": "b" * 64}, {"f": "b" * 64}, {"R": "a" * 64}, {}, "T:x")
        with self.assertRaises(stagekit.StageRefused):
            stagekit.gate_bound(ctx, {stagekit.CODE_KEY: "b" * 64})
        with self.assertRaises(stagekit.StageRefused):
            stagekit.gate_bound(stagekit.Ctx("small", self.dir, None, None, "v", "test", 0), {})

    def test_reviews_written_before_the_gate_read_re_review(self):
        k, = self.fresh("stagekit")
        ctx = k.Ctx("small", os.path.join(self.dir, "out"), None, None, "a" * 64, "test", 0)
        f = self.proof_file(k)
        bound = k.gate_bound(ctx, dict(f, f="b" * 64))
        ev, same = k.proof_evidence(ctx, "m", "r", bound, dict(f, f="b" * 64), {"R": "a" * 64}, {}, "T:none",
                                    files=["proof.md"])
        self.assertFalse(same)
        self.assertEqual(ev["reviewed"][k.CODE_KEY], k.MISSING_FILE_SHA256)
        self.assertTrue(ev["stop"].startswith("re-review"), ev["stop"])

    def gate(self, k, entries, review_text=None, listed=None):
        """Write a review file and GATE_FILE with `entries` ({proof id: (code version, inputs)}), the review's SHA-256
        given as `listed` (default: its true SHA-256); the review quotes each entry's key unless review_text is given."""
        rel = "reviews/REVIEW-TEST.md"
        if review_text is None:
            review_text = "# the review\n\n" + "".join(
                "- " + k.gate_line(p, {k.CODE_KEY: c, k.INPUTS_KEY: i}) + "\n" for p, (c, i) in sorted(entries.items()))
        self.put(rel, review_text)
        with open(os.path.join(self.dir, *rel.split("/")), "rb") as fh:
            sha = hashlib.sha256(fh.read()).hexdigest()
        self.put(k.GATE_FILE, canonical_json({"reviews": {rel: listed or sha},
                                              "proofs": {p: {k.CODE_KEY: c, k.INPUTS_KEY: i, "review": rel}
                                                         for p, (c, i) in entries.items()}}) + "\n")
        return rel, sha

    def ctx(self, k, version):
        return k.Ctx("small", os.path.join(self.dir, "out"), None, None, version, "test", 0)

    def evidence(self, k, ctx, bound, pid):
        f = {"proof.md": bound["proof.md"], "f": "b" * 64}
        return k.proof_evidence(ctx, "m", "r", bound, f, {"R": "a" * 64}, {}, pid, files=["proof.md"])

    def test_the_gate_file_holds_what_a_review_read(self):
        k, = self.fresh("stagekit")
        first = self.ctx(k, "a" * 64)
        b_first = k.gate_bound(first, dict(self.proof_file(k), f="b" * 64))         # the run the review read
        rel, sha = self.gate(k, {"T:p": (b_first[k.CODE_KEY], b_first[k.INPUTS_KEY])})
        ctx = self.ctx(k, "a" * 64)                                                  # the next run
        bound = k.gate_bound(ctx, dict(self.proof_file(k), f="b" * 64))
        self.assertEqual(bound, b_first)              # the gate file and its review are left out of the inputs
        ev, same = self.evidence(k, ctx, bound, "T:p")
        self.assertTrue(same)
        self.assertEqual(ev["review_sha256"], {"R": "a" * 64, rel: sha})
        self.assertEqual(ev["gate_review"], {rel: sha})                              # card S1-R5: its read record
        self.assertEqual(ev["reads"]["gate"], {k.GATE_FILE: ev["reads"]["gate"][k.GATE_FILE], rel: sha})
        self.assertIsNone(k.proof_record_refusal({"evidence": ev, "gives": "yes"}))
        # reading the gate file and its review does not change the inputs a later proof binds (a review cannot name
        # itself) ...
        self.assertEqual(k.gate_bound(ctx, dict(self.proof_file(k), f="b" * 64)), bound)
        # ... but both are inputs of the stage, checked again on reuse (card S1-R6: as the gate reader's reads)
        self.assertLessEqual({k.GATE_FILE, rel}, set(k.inputs_map(ctx.out, k.all_stage_reads(ctx))))
        self.assertFalse({k.GATE_FILE, rel} & set(k.inputs_map(ctx.out, k.stage_reads(ctx))))
        self.assertFalse(self.evidence(k, ctx, bound, "T:other")[1])
        self.put(k.GATE_FILE, "{\"proofs\": {}}\n")
        with self.assertRaises(k.StageRefused):            # within one stage the gate file changed while read
            self.evidence(k, ctx, bound, "T:p")
        ctx = self.ctx(k, "a" * 64)                        # card S1-R5: in the next stage it reads damaged, not raised
        bound = k.gate_bound(ctx, dict(self.proof_file(k), f="b" * 64))
        ev, same = self.evidence(k, ctx, bound, "T:p")
        self.assertFalse(same)
        self.assertIn(k.GATE_FILE + " is damaged", ev["stop"])

    def test_a_gate_entry_whose_review_does_not_match_reads_unknown(self):
        """Claude A: an edit of the gate file without a matching review reads unknown."""
        k, = self.fresh("stagekit")
        for listed, missing in (("d" * 64, False), (None, True)):
            ctx = self.ctx(k, "a" * 64)
            bound = k.gate_bound(ctx, dict(self.proof_file(k), f="b" * 64))
            entries = {"T:p": (bound[k.CODE_KEY], bound[k.INPUTS_KEY])}
            rel, _ = self.gate(k, entries, listed=listed)
            if missing:
                os.remove(os.path.join(self.dir, *rel.split("/")))
            ctx = self.ctx(k, "a" * 64)
            bound = k.gate_bound(ctx, dict(self.proof_file(k), f="b" * 64))
            ev, same = self.evidence(k, ctx, bound, "T:p")
            self.assertFalse(same)
            self.assertIn("names the review " + rel, ev["stop"])
            self.assertEqual(ev["reviewed"][k.CODE_KEY], k.MISSING_FILE_SHA256)

    def test_a_new_key_beside_an_old_review_reads_unknown(self):
        """Outside design review, gap G6: a script that writes a new key into an entry whose review file (unchanged, its
        SHA-256 still right) approved another key reads unknown, since the review does not quote the new key."""
        k, = self.fresh("stagekit")
        b_old = k.gate_bound(self.ctx(k, "a" * 64), dict(self.proof_file(k), f="b" * 64))
        rel, sha = self.gate(k, {"T:p": (b_old[k.CODE_KEY], b_old[k.INPUTS_KEY])})
        b_new = k.gate_bound(self.ctx(k, "c" * 64), dict(self.proof_file(k), f="b" * 64))
        with open(os.path.join(self.dir, *rel.split("/")), "rb") as fh:
            review = fh.read().decode("utf-8")
        self.gate(k, {"T:p": (b_new[k.CODE_KEY], b_new[k.INPUTS_KEY])}, review_text=review)    # the drifted index
        new = self.ctx(k, "c" * 64)
        b_new = k.gate_bound(new, dict(self.proof_file(k), f="b" * 64))
        ev, same = self.evidence(k, new, b_new, "T:p")
        self.assertFalse(same)
        self.assertIn("which does not quote that key", ev["stop"])
        self.assertEqual(ev["reviewed"][k.CODE_KEY], k.MISSING_FILE_SHA256)
        self.gate(k, {"T:p": (b_new[k.CODE_KEY], b_new[k.INPUTS_KEY])},       # quoted with backquotes: accepted
                  review_text="text\n`" + k.gate_line("T:p", b_new) + "`\n")
        new = self.ctx(k, "c" * 64)
        b_new = k.gate_bound(new, dict(self.proof_file(k), f="b" * 64))
        self.assertTrue(self.evidence(k, new, b_new, "T:p")[1])

    def test_a_stale_gate_entry_reads_re_review(self):
        """Claude A: an entry for an older code version reads unknown (the intended behaviour after any edit)."""
        k, = self.fresh("stagekit")
        b_old = k.gate_bound(self.ctx(k, "a" * 64), dict(self.proof_file(k), f="b" * 64))
        self.gate(k, {"T:p": (b_old[k.CODE_KEY], b_old[k.INPUTS_KEY])})
        new = self.ctx(k, "c" * 64)
        b_new = k.gate_bound(new, dict(self.proof_file(k), f="b" * 64))
        ev, same = self.evidence(k, new, b_new, "T:p")
        self.assertFalse(same)
        self.assertTrue(ev["stop"].startswith("re-review: the stage's code_version differ"), ev["stop"])


class ImportTimeReads(Copy):
    """R3-F4 (Codex F's permanent check: a data read moved to import time) and recorded absence."""
    SAMPLE = ("import os\nfrom .util import read_bytes\n\n"
              "RATE = int(read_bytes(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "
              "'rate.txt')))\n\n\ndef root(n):\n    return RATE if n > 4 else 0\n")

    def edition(self, rate):
        self.put("rate.txt", rate + "\n")
        self.put("skeinlab/sample.py", self.SAMPLE)
        self.put("proof.md", "the proof\n")
        k, u, m = self.fresh("stagekit", "util", "sample")
        ctx = k.Ctx("small", os.path.join(self.dir, "out"), None, None,
                    k.named_version(u.stage_code_version(self.dir, ["skeinlab/sample.py"])), "test", 0)
        f = {"proof.md": k.file_sha256(os.path.join(self.dir, "proof.md"))}
        return k, u, ctx, m.root(5), k.gate_bound(ctx, f), k.inputs_map(ctx.out, k.all_stage_reads(ctx))  # S1-R6

    def test_a_read_at_import_time_is_an_input_and_gates_the_proof(self):
        k1, u1, c1, a1, b1, i1 = self.edition("1")
        k2, u2, c2, a2, b2, i2 = self.edition("2")
        self.assertNotEqual(a1, a2)
        self.assertEqual(c1.version, c2.version)                     # the same code ...
        self.assertEqual(sorted(i1), ["proof.md", "rate.txt", k1.GATE_FILE])     # ... but the read is an input
        self.assertEqual(i1[k1.GATE_FILE], "absent")                 # (as is the gate file, found absent)
        self.assertNotEqual(i1["rate.txt"], i2["rate.txt"])
        as_reviewed(k2, u2, b1)
        ev, same = k2.proof_evidence(c2, "m", "r", b2, {"proof.md": b2["proof.md"]}, {"R": "a" * 64}, {}, "T:p",
                                     files=["proof.md"])
        self.assertFalse(same)
        self.assertTrue(ev["stop"].startswith("re-review: the stage's inputs differ"), ev["stop"])

    def test_a_file_found_absent_is_an_input(self):
        k, u = self.fresh("stagekit", "util")
        ctx = k.Ctx("small", os.path.join(self.dir, "out"), None, None, "a" * 64, "test", 0)
        path = os.path.join(self.dir, "proof.md")
        self.assertFalse(u.exists(path))
        self.assertEqual(k.inputs_map(ctx.out, k.stage_reads(ctx)), {"proof.md": u.ABSENT})
        self.assertTrue(run_all.input_unchanged(path, u.ABSENT))
        write(path, "now it exists\n")
        self.assertFalse(run_all.input_unchanged(path, u.ABSENT))
        with self.assertRaises(k.StageRefused):                       # within one stage: it changed while read
            u.exists(path)
            k.inputs_map(ctx.out, k.stage_reads(ctx))
        ctx = k.Ctx("small", os.path.join(self.dir, "out"), None, None, "a" * 64, "test", 0)    # the next stage
        self.assertTrue(u.exists(path))                               # found present, then read: its SHA-256
        u.read_bytes(path)
        self.assertEqual(len(k.inputs_map(ctx.out, k.stage_reads(ctx))["proof.md"]), 64)
        with self.assertRaises(k.StageRefused):                       # absent, then present: changed while read
            k.inputs_map(ctx.out, [(path, u.ABSENT), (path, u.PRESENT)])

    def test_other_ways_to_look_at_files_are_refused(self):
        for body in ("import os\n\n\ndef root():\n    return os.path.exists('x')\n",
                     "import os\n\n\ndef root():\n    return os.listdir('.')\n",
                     "import os\n\n\ndef root():\n    return os.path.isdir('x')\n",
                     "from . import source_bytes\n\n\ndef root():\n    return source_bytes('x')\n"):
            d = tempfile.mkdtemp(dir=self.dir)
            write(os.path.join(d, "skeinlab", "__init__.py"), "def source_bytes(p):\n    return b''\n")
            write(os.path.join(d, "skeinlab", "unit.py"), body)
            with self.assertRaises(DynamicImportRefused, msg=body):
                module_closure(d, ["skeinlab/unit.py"])


TOY_STAGE = ("from .sample import root\nfrom .stagerun import run\n\nCOMMAND = \"@PRE@import skeinlab.stage_toy as w; "
             "w.main()\"\n\n\ndef body(ctx):\n    ctx.failures.append(\"root(5) = \" + str(root(5)))\n\n\n"
             "def main():\n    run(\"toy\", COMMAND, (\"skeinlab/stage_toy.py\",), body)\n")
BOX = "class Box:\n    pass\n\n\ndef root(n):\n    return Box().price() if n > 4 and hasattr(Box, 'price') else 0\n"
OUTSIDE = "from .sample import Box\n\n\ndef get_price(self):\n    return @E@\n\n\nBox.price = get_price\n"


class OwnInterpreter(Copy):
    """The sixth pair, and the stage's own interpreter (skeinlab/stagerun.py) that closes it."""

    def setUp(self):
        super().setUp()
        self.put("skeinlab/sample.py", BOX)

    def test_in_one_process_an_attachment_from_outside_the_closure_escapes_the_version(self):
        got = []
        for e in ("1", "2"):
            self.put("skeinlab/outside.py", OUTSIDE.replace("@E@", e))
            k, u, m, _ = self.fresh("stagekit", "util", "sample", "outside")
            got.append((k.named_version(u.stage_code_version(self.dir, ["skeinlab/sample.py"])), m.root(5)))
        self.assertEqual(got[0][0], got[1][0])                       # the closure's version is the same
        self.assertEqual((got[0][1], got[1][1]), (1, 2))             # the answer is not

    def test_the_closure_check_names_a_module_outside_the_closure(self):
        """Claude A's preloaded-module control, in this process."""
        self.put("skeinlab/stage_toy.py", TOY_STAGE.replace("@PRE@", ""))
        self.put("skeinlab/outside.py", OUTSIDE.replace("@E@", "1"))
        k, u, _ = self.fresh("stagekit", "util", "stage_toy")
        closure = u.module_closure(self.dir, ["skeinlab/stage_toy.py"])
        u.stage_code_version(self.dir, ["skeinlab/stage_toy.py"])
        self.assertIsNone(k.closure_refusal(self.dir, closure))
        importlib.import_module("skeinlab.outside")
        self.assertIn("skeinlab.outside", k.closure_refusal(self.dir, closure))

    def worker(self, pre_module, pre_command, flags=None, env=None):
        self.put("skeinlab/stage_toy.py", TOY_STAGE.replace("@PRE@", pre_module))
        flags = stagekit.WORKER_FLAGS if flags is None else flags
        out = os.path.join(self.dir, "out")
        os.makedirs(out, exist_ok=True)
        result = os.path.join(out, "worker-toy.json")
        if os.path.exists(result):
            os.remove(result)
        req = {"stage": "toy", "config": "small", "out": out, "store": os.path.join(out, "claims", "toy.jsonl"),
               "prior": [], "fresh": True, "log": os.path.join(out, "holdout_log.jsonl"), "command": "test",
               "result": result}
        command = pre_command + "import skeinlab.stage_toy as w; w.main()"
        p = subprocess.run([sys.executable] + flags + ["-c", command, canonical_json(req)], cwd=self.dir,
                           capture_output=True, text=True, timeout=300, env=env or stagekit.pinned_env())
        res = None
        if os.path.exists(result):
            with open(result, encoding="utf-8") as fh:
                res = loads_strict(fh.read())
        return p.returncode, res, p.stdout + p.stderr

    def test_in_its_own_interpreter_the_stage_never_runs_the_outside_file(self):
        seen = []
        for e in ("1", "2"):
            self.put("skeinlab/outside.py", OUTSIDE.replace("@E@", e))
            code, res, text = self.worker("", "")
            self.assertEqual(code, 0, text)
            seen.append((res["version"], res["failures"]))
        self.assertEqual(seen[0], seen[1])
        self.assertEqual(seen[0][1], ["root(5) = 0"])

    def test_an_interpreter_that_loaded_a_module_outside_the_closure_is_refused(self):
        """Claude A's preloaded-module control, end to end: the worker module's own command imports skeinlab.outside
        first, so the command check passes and the closure check refuses."""
        self.put("skeinlab/outside.py", OUTSIDE.replace("@E@", "1"))
        code, res, text = self.worker("import skeinlab.outside; ", "import skeinlab.outside; ")
        self.assertEqual(code, 2, text)
        self.assertIn("skeinlab.outside", res["refused"])

    def test_an_interpreter_started_otherwise_is_refused(self):
        self.put("skeinlab/outside.py", OUTSIDE.replace("@E@", "1"))
        code, res, text = self.worker("", "import skeinlab.outside; ")       # the command differs from the module's
        self.assertEqual((code, res), (2, None), text)
        self.assertIn("was not started as", text)
        W = stagekit.WORKER_FLAGS       # card S1-R5: without -E; card D8-2: UTF-8 mode pinned, no bytecode cache
        self.assertEqual(W, ["-B", "-X", "utf8=1", "-s", "-S", "-X", "pycache_prefix=run_all.py/no-bytecode-cache"])
        for flags in ([f for f in W if f != "-S"], [f for f in W if f != "-s"], ["-E"] + W,     # site, user site, -E
                      W[:1] + W[3:], W[:5], ["-B", "-s", "-S"]):                                # card D8-2: either -X, both
            code, res, text = self.worker("", "", flags)
            self.assertEqual((code, res), (2, None), (flags, text))
            self.assertIn("was not started as", text)
        # card S1-R5 (Codex Q's S1-R4 finding 4): a worker started with another seed, or with another PYTHON variable,
        # is refused
        for extra in ({"PYTHONHASHSEED": "1"}, {"PYTHONPATH": self.dir}):
            code, res, text = self.worker("", "", None, dict(stagekit.pinned_env(), **extra))
            self.assertEqual(code, 2, (extra, text))
            self.assertIn("not pinned" if "PYTHONHASHSEED" in extra else "environment sets PYTHONPATH", text)


class KeptBytes(Copy):
    """Outside design review (Bazel's concurrent-change guard): skeinlab.changed_since_kept names a kept code file whose
    bytes on disk differ from those the process ran; run_all asks it before writing results (tests/test_s1.py)."""

    def test_a_save_after_import_is_named(self):
        k, = self.fresh("stagekit")
        pkg = sys.modules["skeinlab"]
        self.assertIsNone(pkg.changed_since_kept())
        path = os.path.join(self.dir, "skeinlab", "stagekit.py")
        with open(path, "ab") as fh:
            fh.write(b"# saved while the run was going\n")
        self.assertEqual(pkg.changed_since_kept(), os.path.normcase(os.path.abspath(path)))


class Interpreter(unittest.TestCase):
    def test_the_version_names_the_interpreter(self):
        it = stagekit.interpreter()
        self.assertEqual(sorted(it), ["cache_tag", "executable", "hash_randomization", "hash_seed", "optimize", "platform",
                                      "python", "stdlib", "stdlib_sha256", "utf8_mode"])      # cards S1-R5 and D8-2
        self.assertEqual((it["python"], it["platform"]), (sys.version, sys.platform))
        self.assertEqual((it["hash_randomization"], it["utf8_mode"], it["optimize"]),
                         (sys.flags.hash_randomization, sys.flags.utf8_mode, sys.flags.optimize))
        self.assertEqual(stagekit.named_version("d" * 64), sha256_of_obj(
            {"files": "d" * 64, "interpreter": {k: v for k, v in it.items() if k not in ("executable", "stdlib")}}))
        self.assertEqual(run_all.stage_version("B1"),       # card S1-R5: B1's own interpreter is pinned
                         stagekit.named_version(run_all.stage_code_version(ROOT, run_all.TRACK_B_CODE["B1"]), True))

    def test_the_b1_worker_command_is_the_worker_modules_own(self):
        from skeinlab import stage_b1
        self.assertEqual(run_all.worker_command("B1"), stage_b1.COMMAND)
        self.assertEqual(run_all.TRACK_B_CODE["B1"], stage_b1.STARTS)
        self.assertEqual(sorted(run_all.WORKERS), sorted(run_all.TRACK_B_CODE))


class Dispatcher(unittest.TestCase):
    """R3-N1: the dispatcher's self-check, and the dispatcher reads only through util (so a read in it is recorded)."""

    def test_the_dispatcher_checked_its_code_against_its_bytes(self):
        self.assertTrue(run_all.DISPATCHER_SELF_CHECKED)
        self.assertIn(os.path.normcase(os.path.abspath(run_all.__file__)), skeinlab.snapshot_files())

    def test_the_dispatcher_reads_only_through_util(self):
        with open(os.path.join(ROOT, "run_all.py"), "rb") as fh:
            tree = ast.parse(fh.read())
        names = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)}
        self.assertFalse(names & {"open", "source_bytes"})
        reads = {"read_bytes", "read_lines", "file_sha256", "exists", "source_bytes", "open"}
        for st in tree.body:                      # at import time no read: run_all is not run by the package's loader
            if isinstance(st, (ast.FunctionDef, ast.ClassDef)):
                continue
            called = {n.func.id for n in ast.walk(st) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)}
            self.assertFalse(called & reads, ast.dump(st)[:200])


class Lock(TempDir):
    """R3-I1 (Codex F's permanent check: a paused losing reader) and R3-I2."""

    @unittest.skipUnless(os.name == "nt", "a file held open blocks its removal only on Windows")
    def test_a_paused_reader_leaves_the_runs_status_and_a_marker(self):
        out = os.path.join(self.dir, "out")
        ready = os.path.join(self.dir, "ready")
        procs = []

        def run_locked(*args):          # the run completes while a second run, paused, holds the lock open
            procs.append(subprocess.Popen([sys.executable, "-B", "-c",
                                           "import sys, time\nf = open(sys.argv[1], 'rb')\nopen(sys.argv[2], 'w')."
                                           "close()\ntime.sleep(60)\n", out + run_all.LOCK, ready]))
            for _ in range(60):
                if os.path.exists(ready):
                    break
                time.sleep(1)                   # whole seconds: the float guard bans float literals
            return 0

        saved = run_all._run_locked, run_all.RELEASE_TRIES
        run_all._run_locked, run_all.RELEASE_TRIES = run_locked, 2
        try:
            code, text = quiet_main(["--config", "small", "--out", out])
        finally:
            run_all._run_locked, run_all.RELEASE_TRIES = saved
            for p in procs:
                p.kill()
                p.wait()
        self.assertEqual(code, 0, text)                                  # the release failure changes nothing
        self.assertIn("could not be removed", text)
        holder = run_all.lock_holder(out)
        self.assertTrue(os.path.exists(out + run_all.LOCK + run_all.UNRELEASED + holder))
        code, text = quiet_main(["--config", "small", "--out", out])     # a third run is told that run has ended
        self.assertEqual(code, 2)
        self.assertIn("has ended but could not remove its lock", text)

    def test_a_previous_tree_spelled_with_other_case_is_found(self):
        os.makedirs(os.path.join(self.dir, "OUT.previous-1-a"))
        out = os.path.join(self.dir, "out")
        self.assertEqual(run_all._siblings(out, run_all.PREVIOUS), [os.path.join(self.dir, "OUT.previous-1-a")])
        code, text = quiet_main(["--config", "small", "--out", out, "--stage", "B1"])
        self.assertEqual(code, 2)
        self.assertIn("a publish was interrupted", text)


class Entries(unittest.TestCase):
    """R3-I3 and the gate on reuse."""
    BASE = {"claims": {"file": "claims.jsonl", "lines": 0, "sha256": "e" * 64}, "log": {"lines": 0, "sha256": "e" * 64},
            "files": {}}

    def entry(self, name, version, **extra):
        return dict(self.BASE, name=name, code_version=version, **extra)

    def test_a_new_entry_without_inputs_is_refused(self):
        man = {"config": "small", "stages": [self.entry("A3", "v", interpreter={"python": "x"})]}   # card S1-R6
        self.assertIn("no inputs", run_all.manifest_refusal(man))
        man["stages"][0]["inputs"] = {}
        self.assertIsNone(run_all.manifest_refusal(man))

    def test_an_old_entry_holding_proofs_is_not_reused(self):
        old = self.entry("A6a", "v")
        with self.assertRaises(run_all.StageRefused) as cm:               # card S1-R5: with or without proofs
            run_all.check_versions([old], {"A6a": "w"}, set())
        self.assertIn("records no inputs", str(cm.exception))
        with self.assertRaises(run_all.StageRefused) as cm:
            run_all.check_versions([old], {"A6a": "v"}, {"A6a"})
        self.assertIn("records no inputs, so what it read cannot be checked again (card S1-R5: no unverifiable stage "
                      "is reused, and it holds proofs)", str(cm.exception))

    def test_a_stage_holding_proofs_needs_this_runs_version(self):
        s = self.entry("A6a", "v", inputs={})
        run_all.check_versions([s], {"A6a": "v"}, {"A6a"})
        with self.assertRaises(run_all.StageRefused):
            run_all.check_versions([s], {"A6a": "w"}, {"A6a"})

    def test_proof_stages_reads_each_stages_segment(self):
        proof = canonical_json({"kind": "proof"}).encode("utf-8") + b"\n"
        other = canonical_json({"kind": "computed"}).encode("utf-8") + b"\n"
        kept = [dict(self.BASE, name="A5", claims={"file": "claims.jsonl", "lines": 2}),
                dict(self.BASE, name="A6a", claims={"file": "claims.jsonl", "lines": 1})]
        self.assertEqual(run_all.proof_stages(kept, {"claims.jsonl": [other, other, proof]}), {"A6a"})
        self.assertEqual(run_all.proof_stages(kept, {"claims.jsonl": [proof, other, other]}), {"A5"})


if __name__ == "__main__":
    unittest.main()
