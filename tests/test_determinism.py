"""Two runs of run_all.py give byte-identical results (small configuration, separate processes).

Card D8-1 (outside review, finding M13): the runs are started with PYTHONHASHSEED 1 and 2, but
run_all.launch starts each again pinned to hash seed 0 (card S1-R5), so both hash strings alike.
This shows determinism under the pin, not that the results are independent of the hash seed."""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

from skeinlab.claims import load

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)


def tree_bytes(d):
    out = {}
    for base, _, files in os.walk(d):
        for name in files:
            path = os.path.join(base, name)
            with open(path, "rb") as fh:
                out[os.path.relpath(path, d).replace("\\", "/")] = fh.read()
    return out


class Determinism(unittest.TestCase):
    def test_two_runs_identical(self):
        d = tempfile.mkdtemp(prefix="skeinlab-det-")
        try:
            outs = []
            for i, seed in enumerate(("1", "2")):
                out = os.path.join(d, "run" + str(i))
                env = dict(os.environ)
                env["PYTHONHASHSEED"] = seed
                proc = subprocess.run([sys.executable, "-B", os.path.join(ROOT, "run_all.py"),
                                       "--config", "small", "--out", out],
                                      cwd=ROOT, env=env, capture_output=True, text=True)
                self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
                outs.append(tree_bytes(out))
            self.assertEqual(sorted(outs[0]), sorted(outs[1]))
            for name in outs[0]:
                self.assertEqual(outs[0][name], outs[1][name], name)
                if not name.endswith(".gz"):
                    self.assertNotIn(b"\r", outs[0][name], name)
            for need in ("claims.jsonl", "claims/B1.jsonl", "REPORT.md", "census/k1.json"):
                self.assertIn(need, outs[0])
            recs = load(os.path.join(d, "run0", "claims.jsonl"))
            self.assertTrue(any(r["statement"]["formal"]["type"] == "table-rank" for r in recs))
            # a rerun into the same folder starts a fresh store
            proc = subprocess.run([sys.executable, "-B", os.path.join(ROOT, "run_all.py"),
                                   "--config", "small", "--out", os.path.join(d, "run0")],
                                  cwd=ROOT, capture_output=True, text=True)
            self.assertEqual(proc.returncode, 0)
            self.assertEqual(tree_bytes(os.path.join(d, "run0")), outs[0])
        finally:
            shutil.rmtree(d)


if __name__ == "__main__":
    unittest.main()
