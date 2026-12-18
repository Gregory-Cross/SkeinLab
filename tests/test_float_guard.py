"""No floating point anywhere, fits included (card S1, decision D1: fits are integer fixed-point), and no float
in any claim.

Scans every .py file of the repository except notes/, by tokens (so comments and
strings do not count), and refuses: float literals (1.5, 1e3, 2j), the name `float`, the true
division operator `/` and `/=` (on ints it makes a float; exact code uses Fraction helpers or
//), and importing math, cmath or statistics.
"""
import io
import os
import tokenize
import unittest

from skeinlab.claims import load

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
FORBIDDEN_MODULES = ("math", "cmath", "statistics")


def python_files():
    out = []
    for base, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in (".git", "__pycache__", "results", "scratch", ".venv")]
        for name in files:
            if name.endswith(".py"):
                out.append(os.path.join(base, name))
    return sorted(out)


def violations(path):
    with open(path, "rb") as fh:
        src = fh.read()
    toks = list(tokenize.tokenize(io.BytesIO(src).readline))
    bad = []
    for i, tok in enumerate(toks):
        where = os.path.relpath(path, ROOT) + ":" + str(tok.start[0])
        if tok.type == tokenize.NUMBER:
            s = tok.string.lower()
            if not s.startswith(("0x", "0o", "0b")) and ("." in s or "e" in s or "j" in s):
                bad.append(where + " float literal " + tok.string)
        elif tok.type == tokenize.NAME and tok.string == "float":
            bad.append(where + " name float")
        elif tok.type == tokenize.OP and tok.string in ("/", "/="):
            bad.append(where + " true division")
        elif tok.type == tokenize.NAME and tok.string in ("import", "from"):
            j = i + 1
            while j < len(toks) and toks[j].type == tokenize.NAME:
                if toks[j].string in FORBIDDEN_MODULES:
                    bad.append(where + " imports " + toks[j].string)
                if toks[j + 1].string != ",":
                    break
                j += 2
    return bad


class FloatGuard(unittest.TestCase):
    def test_guard_catches_known_bad(self):
        import tempfile
        import shutil
        d = tempfile.mkdtemp(prefix="skeinlab-guard-")
        try:
            p = os.path.join(d, "bad.py")
            with open(p, "w", encoding="utf-8", newline="\n") as fh:
                fh.write("import os, math\nx = 1.5\ny = float('2')\nz = 3 / 4\nw = 1e3\nok = 7 // 2\n")
            kinds = " ".join(violations(p))
            for word in ("imports math", "float literal 1.5", "name float", "true division", "float literal 1e3"):
                self.assertIn(word, kinds)
            self.assertEqual(len(violations(p)), 5)
        finally:
            shutil.rmtree(d)

    def test_no_float_code(self):
        # notes/ holds the coordinator's side scripts, not pipeline code (notes/spanning_tree_upper_bound.py
        # divides Fractions, exact, which this token-level guard cannot tell from float division)
        # card S1 (decision D1): fits are integer fixed-point, so skeinlab/fits.py is no longer exempt
        files = [p for p in python_files() if not os.path.relpath(p, ROOT).replace("\\", "/").startswith("notes/")]
        self.assertGreater(len(files), 10)
        bad = []
        for p in files:
            bad += violations(p)
        self.assertEqual(bad, [])

    def test_committed_claims_load_strictly(self):
        path = os.path.join(ROOT, "results", "claims.jsonl")
        if not os.path.exists(path):
            self.skipTest("results/claims.jsonl not built yet (run python run_all.py)")
        self.assertGreater(len(load(path)), 0)
        # card S1: every Track B store file too
        d = os.path.join(ROOT, "results", "claims")
        for name in sorted(os.listdir(d)) if os.path.isdir(d) else []:
            if name.endswith(".jsonl"):
                self.assertGreater(len(load(os.path.join(d, name))), 0, name)


if __name__ == "__main__":
    unittest.main()
