"""No floating point anywhere, fits included (card S1, decision D1: fits are integer fixed-point), and no float
in any claim.

Scans every .py file of the repository except notes/, by tokens (so comments and
strings do not count), and refuses: float literals (1.5, 1e3, 2j), the names `float` and
`complex`, the true division operator `/` and `/=` (on ints it makes a float; exact code uses
Fraction helpers or //), and importing math, cmath or statistics. Card D8-1 (outside review,
finding M10): also a power without a modulus whose exponent begins with a unary minus, `~` or
the name Fraction (`2 ** -k`, `x **= -1`, `pow(3, -k)`, `pow(2, exp=-1)`, `9 ** Fraction(1, 2)`,
`fractions.Fraction` too), and in the pipeline (skeinlab/ but util.py, and run_all.py)
`json.loads` and `json.load`, which read 1.5 as a float (util.loads_strict refuses it); every
name of an import statement is checked, dotted or aliased (`import os.path, math`), and every
name a from-import binds (`from fractions import math`; card D8-1-R1, review nit N1). A static
scan cannot see every way a float arises; at run time claims.check_no_floats and
util.loads_strict refuse a float in every claim and every data file read.
"""
import io
import keyword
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


def is_pipeline(path):
    """The code a run executes: run_all.py and skeinlab/ less util.py (the one place that parses JSON)."""
    rel = os.path.relpath(path, ROOT).replace("\\", "/")
    return rel == "run_all.py" or (rel.startswith("skeinlab/") and rel != "skeinlab/util.py")


def _op(tok, *strings):
    return tok.type == tokenize.OP and tok.string in strings


def _bad_exponent(toks, j):
    """True if the expression starting at toks[j] begins, after any opening parentheses, with a unary minus, `~`, or
    the name Fraction or fractions.Fraction (card D8-1, M10; card D8-1-R1, nit N3)."""
    while j < len(toks) and _op(toks[j], "("):
        j += 1
    if j >= len(toks):
        return False
    if _op(toks[j], "-", "~"):
        return True
    if toks[j].type == tokenize.NAME and toks[j].string == "fractions" and j + 2 < len(toks) and _op(toks[j + 1], "."):
        j += 2
    return toks[j].type == tokenize.NAME and toks[j].string == "Fraction"


def _pow_bad(toks, j):
    """toks[j] opens pow's argument list: True if the call has no modulus and its exponent, positional or exp=,
    begins as _bad_exponent refuses. A trailing comma adds no argument (card D8-1-R1, nit N3)."""
    pos, kw = [], {}
    for s in _arg_starts(toks, j):
        if s >= len(toks) or _op(toks[s], ")"):
            continue
        if toks[s].type == tokenize.NAME and s + 1 < len(toks) and _op(toks[s + 1], "="):
            kw[toks[s].string] = s + 2
        else:
            pos.append(s)
    exp = pos[1] if len(pos) >= 2 else kw.get("exp")
    return exp is not None and len(pos) < 3 and "mod" not in kw and _bad_exponent(toks, exp)


def _arg_starts(toks, j):
    """toks[j] is the opening parenthesis of a call: the index of each top-level argument's first token."""
    depth, starts = 0, [j + 1]
    for k in range(j, len(toks)):
        if _op(toks[k], "(", "[", "{"):
            depth += 1
        elif _op(toks[k], ")", "]", "}"):
            depth -= 1
            if depth == 0:
                break
        elif _op(toks[k], ",") and depth == 1:
            starts.append(k + 1)
    return starts


def _statement_start(toks, i):
    return i == 0 or toks[i - 1].type in (tokenize.NEWLINE, tokenize.INDENT, tokenize.DEDENT, tokenize.ENCODING) \
        or _op(toks[i - 1], ";", ":")


def violations(path, pipeline=None):
    with open(path, "rb") as fh:
        src = fh.read()
    pipeline = is_pipeline(path) if pipeline is None else pipeline
    toks = [t for t in tokenize.tokenize(io.BytesIO(src).readline) if t.type not in (tokenize.COMMENT, tokenize.NL)]
    bad = []
    for i, tok in enumerate(toks):
        where = os.path.relpath(path, ROOT) + ":" + str(tok.start[0])
        prev = toks[i - 1] if i else None
        if tok.type == tokenize.NUMBER:
            s = tok.string.lower()
            if not s.startswith(("0x", "0o", "0b")) and ("." in s or "e" in s or "j" in s):
                bad.append(where + " float literal " + tok.string)
        elif tok.type == tokenize.NAME and tok.string in ("float", "complex"):
            bad.append(where + " name " + tok.string)
        elif _op(tok, "/", "/="):
            bad.append(where + " true division")
        elif _op(tok, "**", "**="):
            # a binary power follows an operand; `**` after "(", ",", "{" or a keyword unpacks a mapping
            binary = _op(tok, "**=") or prev is not None and (
                prev.type in (tokenize.NUMBER, tokenize.STRING) or _op(prev, ")", "]", "}")
                or (prev.type == tokenize.NAME and not keyword.iskeyword(prev.string)))
            if binary and _bad_exponent(toks, i + 1):
                bad.append(where + " negative or Fraction exponent")
        elif (tok.type == tokenize.NAME and tok.string == "pow" and i + 1 < len(toks) and _op(toks[i + 1], "(")
              and not (prev is not None and (_op(prev, ".") or (prev.type == tokenize.NAME and prev.string == "def")))):
            if _pow_bad(toks, i + 1):
                bad.append(where + " negative or Fraction exponent in pow")
        elif (pipeline and tok.type == tokenize.NAME and tok.string == "json" and i + 2 < len(toks)
              and _op(toks[i + 1], ".") and toks[i + 2].string in ("loads", "load")):
            bad.append(where + " json." + toks[i + 2].string + " outside util")
        elif tok.type == tokenize.NAME and tok.string == "import" and _statement_start(toks, i):
            j = i + 1
            while j < len(toks) and toks[j].type == tokenize.NAME:      # each item's first name is its top module
                if toks[j].string in FORBIDDEN_MODULES:
                    bad.append(where + " imports " + toks[j].string)
                while j < len(toks) and not (toks[j].type == tokenize.NEWLINE or _op(toks[j], ",", ";")):
                    j += 1
                if j < len(toks) and _op(toks[j], ","):
                    j += 1
                else:
                    break
        elif tok.type == tokenize.NAME and tok.string == "from" and _statement_start(toks, i) and i + 1 < len(toks):
            mod = toks[i + 1]
            if mod.type == tokenize.NAME and mod.string in FORBIDDEN_MODULES:
                bad.append(where + " imports " + mod.string)
            # card D8-1-R1 (review nit N1): each name the statement binds, `from fractions import math` included
            j = i + 2
            while j < len(toks) and toks[j].type != tokenize.NEWLINE and not _op(toks[j], ";"):
                name = toks[j]
                item = name.type == tokenize.NAME and (_op(toks[j - 1], ",", "(") or toks[j - 1].string == "import")
                if item and name.string in FORBIDDEN_MODULES:
                    bad.append(where + " imports " + name.string)
                if item and pipeline and mod.type == tokenize.NAME and mod.string == "json" \
                        and name.string in ("loads", "load"):
                    bad.append(where + " json." + name.string + " outside util")
                j += 1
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

    BAD_D8 = {      # card D8-1 (outside review, finding M10): forms the guard missed, each refused alone
        "import os.path, math\n": "imports math",
        "import os as o, cmath\n": "imports cmath",
        "if True: import statistics\n": "imports statistics",
        "def w(k):\n    return 2 ** -k\n": "negative or Fraction exponent",
        "def w(k):\n    return 2 ** (-k)\n": "negative or Fraction exponent",
        "def w(k):\n    return pow(3, -k)\n": "negative or Fraction exponent in pow",
        "from fractions import Fraction\nr = 9 ** Fraction(1, 2)\n": "negative or Fraction exponent",
        "c = complex(1, 2)\n": "name complex",
        "import json\nv = json.loads('1.5')\n": "json.loads outside util",
        "from json import dumps, loads\n": "json.loads outside util",
        # card D8-1-R1 (review nits N1, N3)
        "from fractions import math\n": "imports math",
        "from . import (graphs,\n    cmath)\n": "imports cmath",
        "x = 2\nx **= -1\n": "negative or Fraction exponent",
        "y = pow(2, exp=-1)\n": "negative or Fraction exponent in pow",
        "y = pow(2, -1,)\n": "negative or Fraction exponent in pow",
        "z = 2 ** ~3\n": "negative or Fraction exponent",
        "import fractions\nr = 9 ** fractions.Fraction(1, 2)\n": "negative or Fraction exponent",
        "import json\nv = json.load(open('f'))\n": "json.load outside util",
    }
    GOOD_D8 = (     # their passing controls: exact powers, three-argument pow, mapping unpacking, a pipeline-free json
        "def w(k, p):\n    return 2 ** k + pow(3, k) + pow(3, -1, 7) + (k + 1) ** 2\n",
        "def f(**kw):\n    return dict(kw, **{'a': 1}, **({} if kw else {'b': 2}))\n",
        "g = lambda **kw: kw\n",
        "import os.path, json\n",
        "y = pow(2, exp=3, mod=5) + pow(2, -1, 7,) + pow(2, -1, mod=7)\n",
        "from fractions import Fraction as math_free\nx = 3\nx **= 2\n",
        "from . import graphs\n",
    )

    def _scan(self, text, pipeline=True):
        import tempfile
        import shutil
        d = tempfile.mkdtemp(prefix="skeinlab-guard-")
        try:
            p = os.path.join(d, "case.py")
            with open(p, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(text)
            return violations(p, pipeline=pipeline)
        finally:
            shutil.rmtree(d)

    def test_guard_catches_card_d8_forms(self):
        for text, word in self.BAD_D8.items():
            got = self._scan(text)
            self.assertEqual(len(got), 1, (text, got))
            self.assertIn(word, got[0], text)

    def test_guard_passes_card_d8_controls(self):
        for text in self.GOOD_D8:
            self.assertEqual(self._scan(text), [], text)
        # json.loads is refused only in the pipeline: tests and util.py may parse JSON
        self.assertEqual(self._scan("import json\nv = json.loads('1')\n", pipeline=False), [])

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
