"""Tests for card A05: A5 censuses, new pieces, the restricted Hamiltonian table, --stage."""
import contextlib
import gzip
import io
import os
import shutil
import tempfile
import unittest

import run_all
from skeinlab import scaling as S
from skeinlab import tsp
from skeinlab.claims import load, make_claim
from skeinlab.graphs import BGraph, glue
from skeinlab.params import hamiltonian_cycles
from skeinlab.report import ScopeRefused, check_scope, rank_text
from skeinlab.status import StatusReader

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def quiet_main(argv):
    with contextlib.redirect_stdout(io.StringIO()):
        return run_all.main(argv)


def tree_bytes(d):
    out = {}
    for base, _, files in os.walk(d):
        for name in files:
            path = os.path.join(base, name)
            with open(path, "rb") as fh:
                out[os.path.relpath(path, d).replace("\\", "/")] = fh.read()
    return out


class Census(unittest.TestCase):
    def test_layers_cover_burnside(self):
        for k, m, be in ((1, 3, True), (2, 2, True), (3, 1, True), (2, 3, False), (4, 1, False)):
            got, classes = S.layer(k, m, be)
            self.assertEqual(classes, S.burnside_layer(k, m, be), (k, m, be))
            self.assertTrue(all(g.n == k + m for g in got))
            self.assertEqual(len(set(got)), len(got))

    def test_boundary_edge_factor(self):
        # pieces with boundary edges are a no-boundary-edge piece times a boundary graph
        for k, m in ((2, 2), (3, 1)):
            self.assertEqual(len(S.layer(k, m, True)[0]), 2 ** (k * (k - 1) // 2) * len(S.layer(k, m, False)[0]))

    def test_levels_are_prefixes(self):
        pieces, layers = S.a5_census(3, 1, 2)
        self.assertEqual([x[0] for x in layers], ["m<=0", "m<=1", "m<=1+2nb"])
        self.assertEqual(len(pieces), sum(x[3] for x in layers))
        sizes = [S.interior_size(g) for g in pieces]
        self.assertEqual(sizes, sorted(sizes))


class NewPieces(unittest.TestCase):
    def test_deterministic_and_attached(self):
        a, ta = S.new_pieces(3, 2, 20)
        b, tb = S.new_pieces(3, 2, 20)
        self.assertEqual((a, ta), (b, tb))
        self.assertEqual(len(a), 20)
        self.assertTrue(all(S.interior_size(g) == 2 for g in a))
        from skeinlab.census import piece_class
        self.assertTrue(all(piece_class(g) != "floating" for g in a))

    def test_stops_when_classes_run_out(self):
        got, tries = S.new_pieces(1, 1, 5)    # only one attached class has one interior vertex
        self.assertEqual(len(got), 1)
        self.assertEqual(tries, 2000)

    def test_only_the_protocol_calls_the_generator(self):
        users = []
        for base, _, files in os.walk(ROOT):
            if any(part in base for part in ("results", ".git", "__pycache__")):
                continue
            for f in files:
                if f.endswith(".py") and not f.startswith("test_"):
                    path = os.path.join(base, f)
                    with open(path, encoding="utf-8") as fh:
                        if "new_pieces(" in fh.read():
                            users.append(os.path.relpath(path, ROOT))
        self.assertEqual(sorted(users), [os.path.join("skeinlab", "holdout.py"), os.path.join("skeinlab", "scaling.py")])


class Restricted(unittest.TestCase):
    def test_direct_construction_matches_the_filter(self):
        for k, m_max in ((2, 3), (4, 2), (3, 2)):
            rp = S.restricted_census(k, m_max)
            want = []
            for m in range(m_max + 1):
                want += [g for g in S.layer(k, m, True)[0] if all(d == 1 for d in S.boundary_degrees(g))]
            self.assertEqual(sorted(rp), sorted(want), (k, m_max))

    def test_path_covers_by_hand(self):
        ms = tsp.perfect_matchings(4)
        # 0-4-1 and 2-5-3 with the edge 4-5: one cover, pairing {01, 23}
        g = BGraph(4, 6, ((0, 4), (1, 4), (2, 5), (3, 5), (4, 5)))
        self.assertEqual(S.path_covers(g, ms), [1, 0, 0])
        # 0-4, 1-4, 2-4, 3-4: vertex 4 would need degree 4; no cover
        g = BGraph(4, 5, ((0, 4), (1, 4), (2, 4), (3, 4)))
        self.assertEqual(S.path_covers(g, ms), [0, 0, 0])

    def test_factorisation_against_direct_counts(self):
        k = 4
        rp = S.restricted_census(k, 2)
        ms, H = tsp.matrix(k)
        A = [S.path_covers(g, ms) for g in rp]
        for i in range(0, len(rp), 3):
            for j in range(0, len(rp), 5):
                direct = hamiltonian_cycles(glue(rp[i], rp[j]))
                pred = sum(A[i][a] * H[a][b] * A[j][b] for a in range(3) for b in range(3))
                self.assertEqual(direct, pred, (i, j))

    def test_m0_pieces_are_the_boundary_matchings(self):
        rp = [g for g in S.restricted_census(6, 0)]
        self.assertEqual(sorted(g.edges for g in rp), tsp.perfect_matchings(6))


class RankText(unittest.TestCase):
    def test_a5_rank_text_is_checked(self):
        formal = {"type": "a5-rank", "applies_to": "s", "param": "matchings", "k": 2, "field": "Q", "rank": 4,
                  "rows": 8, "bound_on_connection_rank": "lower"}
        ev = {"code_version": "x", "command": "x", "inputs": {}, "outputs": {}, "checker": "x"}
        good = make_claim(formal, rank_text("Q", 8, "matchings", "s", 4, 2), "s", "computed", ev, gives="yes")
        check_scope(good)
        bad = make_claim(formal, rank_text("Q", 8, "matchings", "s", 5, 2), "s", "computed", ev, gives="yes")
        with self.assertRaises(ScopeRefused):
            check_scope(bad)


class Stages(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dir = tempfile.mkdtemp(prefix="skeinlab-a5-")
        cls.out = os.path.join(cls.dir, "run")
        cls.code = quiet_main(["--config", "small", "--out", cls.out])
        cls.full = tree_bytes(cls.out)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.dir)

    def copy(self, name):
        d = os.path.join(self.dir, name)
        shutil.copytree(self.out, d)
        return d

    def test_full_small_run_and_a5_readings(self):
        self.assertEqual(self.code, 0)
        recs = load(os.path.join(self.out, "claims.jsonl"))
        reader = StatusReader(recs)

        def reads(t):
            return {r["statement"]["formal"]["param"] if "param" in r["statement"]["formal"] else t:
                    reader.read_statement(r["statement_id"]).value
                    for r in recs if r["statement"]["formal"]["type"] == t}
        self.assertEqual(set(reads("a5-ham2-factorisation").values()), {"yes"})
        self.assertEqual(set(reads("a5-ham2-comparison").values()), {"yes"})
        self.assertEqual(set(reads("a5-rank1-factorisation").values()), {"yes"})
        rnd = [reader.read_statement(r["statement_id"]).value for r in recs
               if r["statement"]["formal"]["type"] == "a5-interpretable"
               and r["statement"]["formal"]["param"] == "random-control"]
        self.assertTrue(rnd)
        self.assertEqual(set(rnd), {"no"})
        # each k: frozen pieces in the store before its one look, every query frozen
        from skeinlab.holdout import read_log
        looks = [e for e in read_log(os.path.join(self.out, "holdout_log.jsonl")) if e["event"] == "look"
                 and e["split"].startswith("a5-new:")]
        self.assertEqual(len(looks), 4)
        frozen = {r["id"] for r in recs if r["statement"]["formal"]["type"] == "a5-fresh-prediction"
                  and r["kind"] == "conjecture"}
        self.assertTrue(all(q in frozen for e in looks for q in e["queries"]))

    def test_stage_rerun_is_byte_identical(self):
        d = self.copy("stage")
        self.assertEqual(quiet_main(["--config", "small", "--out", d, "--stage", "A5"]), 0)
        self.assertEqual(tree_bytes(d), self.full)

    def test_stage_refuses_a_changed_earlier_output(self):
        d = self.copy("tamper")
        path = os.path.join(d, "tables", "matchings-k1.json.gz")
        with open(path, "rb") as fh:
            data = gzip.decompress(fh.read())
        with open(path, "wb") as fh:
            fh.write(gzip.compress(data.replace(b'"k":1', b'"k":1 '), mtime=0))
        before = tree_bytes(d)
        self.assertEqual(quiet_main(["--config", "small", "--out", d, "--stage", "A5"]), 2)
        self.assertEqual(tree_bytes(d), before)

    def test_stage_refuses_a_changed_claim_line(self):
        d = self.copy("claims")
        path = os.path.join(d, "claims.jsonl")
        with open(path, "rb") as fh:
            lines = fh.read().splitlines(keepends=True)
        i = next(i for i, x in enumerate(lines) if b'"gives":"yes"' in x)
        lines[i] = lines[i].replace(b'"gives":"yes"', b'"gives":"no"')
        with open(path, "wb") as fh:
            fh.write(b"".join(lines))
        self.assertEqual(quiet_main(["--config", "small", "--out", d, "--stage", "A5"]), 2)

    def test_stage_refuses_without_a_manifest_or_with_another_config(self):
        d = self.copy("nomanifest")
        self.assertEqual(quiet_main(["--config", "full", "--out", d, "--stage", "A5"]), 2)
        os.remove(os.path.join(d, "stages.json"))
        self.assertEqual(quiet_main(["--config", "small", "--out", d, "--stage", "A5"]), 2)


if __name__ == "__main__":
    unittest.main()
