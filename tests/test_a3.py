"""Tests for card A03: the A2-R1 review nits (R1-N1..N5) and the A3 identity search."""
import contextlib
import io
import os
import shutil
import tempfile
import unittest

import run_all
from skeinlab import algebra as A
from skeinlab import identities as I
from skeinlab.census import enumerate_census, fresh_pieces, piece_class
from skeinlab.claims import Store, load, make_claim
from skeinlab.graphs import BGraph
from skeinlab.holdout import HeldOut, read_log
from skeinlab.params import PARAMS, matchings, proper_colourings
from skeinlab.report import ScopeRefused, check_scope, overclaims, rank_text
from skeinlab.status import StatusReader

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def ev(**extra):
    e = {"code_version": "test", "command": "test", "inputs": {}, "outputs": {}, "checker": "none"}
    e.update(extra)
    return e


class TempDir(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="skeinlab-a3-")

    def tearDown(self):
        shutil.rmtree(self.dir)


def quiet_main(argv):
    with contextlib.redirect_stdout(io.StringIO()):
        return run_all.main(argv)


# ---------------------------------------------------------------- R1-N1
class NegativeRecheck(unittest.TestCase):
    def test_direct_search_agrees_with_cached_search(self):
        C = enumerate_census(1, 4)
        fn = {n: f for n, f, _ in PARAMS}
        self.assertIsNone(run_all.direct_refutation_search(fn["proper-colourings-q3"], C))
        g1, g2, h = run_all.direct_refutation_search(fn["matchings"], C)
        from skeinlab.graphs import glue
        from skeinlab.tables import as_mgraph
        self.assertEqual(fn["matchings"](as_mgraph(C[g1])), fn["matchings"](as_mgraph(C[g2])))
        self.assertNotEqual(fn["matchings"](glue(C[g1], C[h])), fn["matchings"](glue(C[g2], C[h])))


# ---------------------------------------------------------------- R1-N2
class OverclaimGuard(unittest.TestCase):
    def test_review_bypasses_are_refused(self):
        for t in ("connection rank at least 2, and in fact exactly 5.",
                  "connection rank (at least 3; we show it equals 5)",
                  "the connection  rank is 5.", "the connection\nrank is 5.", "the connection-rank is 5.",
                  "the connection rank is five."):
            self.assertTrue(overclaims(t), repr(t))
        for t in ("connection rank at least 5", "a connection matrix of the table"):
            self.assertFalse(overclaims(t), t)

    def test_rank_text_must_match_the_template(self):
        scope = "census:x"
        formal = {"type": "table-rank", "applies_to": scope, "param": "p", "k": 2, "field": "Q", "rank": 3,
                  "rows": 5, "bound_on_connection_rank": "lower"}
        check_scope(make_claim(formal, rank_text("Q", 5, "p", scope, 3, 2), scope, "computed", ev(), gives="yes"))
        with self.assertRaises(ScopeRefused):
            check_scope(make_claim(formal, rank_text("Q", 5, "p", scope, 4, 2), scope, "computed", ev(), gives="yes"))
        with self.assertRaises(ScopeRefused):
            check_scope(make_claim(formal, "The table has rank exactly 3.", scope, "computed", ev(), gives="yes"))


# ---------------------------------------------------------------- R1-N3 (end to end through run_all)
class NegativePathsThroughRunAll(TempDir):
    def test_failing_closure_fresh_check_and_accepted_control(self):
        real_sc, real_fc, real_cc = A.structure_constants, A.fresh_prediction_check, run_all.check_certificate

        def bad_closure(*args, **kw):
            d, N, fails = real_sc(*args, **kw)
            return d, N, [[0, 0]]

        def bad_fresh(*args, **kw):
            res = real_fc(*args, **kw)
            res["failures_NN"] += 1
            return res

        def accept_controls(T, cert, field):
            ok, why = real_cc(T, cert, field)
            return (True, "accepted by the test") if not ok else (ok, why)

        A.structure_constants, A.fresh_prediction_check, run_all.check_certificate = bad_closure, bad_fresh, accept_controls
        try:
            code = quiet_main(["--config", "small", "--out", self.dir])
        finally:
            A.structure_constants, A.fresh_prediction_check, run_all.check_certificate = real_sc, real_fc, real_cc
        self.assertEqual(code, 1)
        recs = load(os.path.join(self.dir, "claims.jsonl"))
        reader = StatusReader(recs)

        def readings(t, kind=None):
            return {reader.read_statement(r["statement_id"]).value for r in recs
                    if r["statement"]["formal"]["type"] == t and (kind is None or r["kind"] == kind)}

        # closure claims stopped at the budget or an empty basis read unknown; every computed one reads no
        self.assertEqual(readings("algebra-closure") - {"unknown"}, {"no"})
        self.assertEqual(readings("algebra-commutative") | readings("algebra-associative"), {"unknown"})
        self.assertEqual(readings("fresh-prediction"), {"no"})
        self.assertEqual(readings("checker-control") - {"unknown"}, {"no"})


# ---------------------------------------------------------------- R1-N5
class FreshRule(unittest.TestCase):
    def test_no_floating_components(self):
        new = fresh_pieces(2, 5, 40)
        self.assertEqual(len(new), 40)
        self.assertTrue(all(piece_class(g) in ("one", "several") for g in new))
        self.assertEqual(piece_class(BGraph(1, 3, ((1, 2),))), "floating")
        self.assertEqual(piece_class(BGraph(1, 3, ((0, 1), (0, 2)))), "several")
        self.assertEqual(piece_class(BGraph(1, 3, ((0, 1), (1, 2)))), "one")


# ---------------------------------------------------------------- A3
class Edits(unittest.TestCase):
    def test_edits_of_a_triangle_with_pendant(self):
        g = BGraph(2, 4, ((0, 1), (0, 2), (1, 2), (2, 3)))   # edge instance
        self.assertEqual(I.instance_class(g), "edge")
        G, de, kept, merged, duv, du, dv = I.edits(g)
        self.assertEqual(de.edges, ((0, 2), (1, 2), (2, 3)))
        self.assertEqual(kept, (3, ((0, 1), (0, 1), (1, 2))))
        self.assertEqual(merged, (3, ((0, 1), (1, 2))))
        self.assertEqual(duv, (2, ((0, 1),)))
        self.assertEqual(du, (3, ((0, 1), (1, 2))))
        self.assertEqual(dv, (3, ((0, 1), (1, 2))))
        h = BGraph(2, 3, ((0, 2),))                          # non-edge instance
        self.assertEqual(I.instance_class(h), "non-edge")
        self.assertEqual(I.edits(h)[1].edges, ((0, 1), (0, 2)))
        self.assertEqual(I.edits(h)[2], (2, ((0, 1),)))

    def test_matchings_up_to(self):
        from skeinlab.graphs import MGraph
        P4 = MGraph(4, ((0, 1), (1, 2), (2, 3)))
        self.assertEqual(I.matchings_up_to(P4, 0), 1)
        self.assertEqual(I.matchings_up_to(P4, 1), 4)
        self.assertEqual(I.matchings_up_to(P4, 2), 5)
        self.assertEqual(I.matchings_up_to(P4, 2), matchings(P4))


class Search(unittest.TestCase):
    def test_circuits_of_a_known_matrix(self):
        # columns: x, y, x + y, 2x, z
        rows = [[x, y, x + y, 2 * x, z] for x, y, z in ((1, 0, 3), (0, 1, 5), (2, 3, 7), (1, 1, 1))]
        rank, circuits, chosen = I.search(rows)
        self.assertEqual(rank, 3)
        supports = {S: v for S, v in circuits}
        self.assertEqual(supports[(0, 3)], [2, -1])
        self.assertEqual(supports[(0, 1, 2)], [1, 1, -1])
        self.assertEqual(supports[(1, 2, 3)], [2, -2, 1])
        self.assertEqual(len(chosen), 2)
        for S, v in circuits:
            self.assertEqual(I.failures_of(rows, I.full_vector(S, v, 5)), [])

    def test_full_rank_has_no_identity(self):
        rows = [[1, 0, 0], [0, 1, 0], [0, 0, 1]]
        self.assertEqual(I.search(rows)[1], [])

    def test_colouring_recurrence_is_found_from_values_alone(self):
        G = I.instance_census(5)
        for q in (2, 3):
            for cls, want in (("edge", [1, -1, 1, 0, 0, 0, 0]), ("non-edge", [1, -1, -1, 0, 0, 0, 0])):
                rows = [[proper_colourings(x, q) for x in I.edits(g)] for g in G if I.instance_class(g) == cls]
                rank, circuits, _ = I.search(rows)
                self.assertIn(want, [I.full_vector(S, v, 7) for S, v in circuits])

    def test_identity_text(self):
        self.assertEqual(I.identity_text("f", ["a", "b", "c"], [1, -2, 0]), "f(a) - 2 f(b) = 0")
        self.assertEqual(I.identity_text("f", ["a", "b"], [-1, 1]), "-f(a) + f(b) = 0")


class Planted(unittest.TestCase):
    def test_planted_holds_up_to_n_max_and_fails_one_vertex_later(self):
        # the full configuration's case (n_max = 6, n = 7) is checked by every full run_all
        nmax = 4
        t = (nmax - 1) // 2
        fn = PARAMS[[n for n, _, _ in PARAMS].index("matchings")][1]
        for g in I.instance_census(nmax):
            du = I.edits(g)[5]
            self.assertEqual(fn(du), I.matchings_up_to(du, t))
        new = I.fresh_instances(nmax + 1)
        self.assertTrue(any(fn(I.edits(g)[5]) != I.matchings_up_to(I.edits(g)[5], t) for g in new))


class InstancesProtocol(TempDir):
    def test_instances_exist_only_inside_the_look(self):
        import skeinlab.identities as mod
        calls = []
        real = mod.fresh_instances

        def spy(n, m):
            calls.append((n, m))
            return real(n, m)

        mod.fresh_instances = spy
        try:
            store = Store(os.path.join(self.dir, "c.jsonl"), fresh=True)
            q = store.append(make_claim({"type": "x"}, "frozen", "s", "conjecture", ev(stop="frozen"), gives="unknown"))
            h = HeldOut.instances(5, 9, os.path.join(self.dir, "log.jsonl"), store.ids)
            self.assertEqual(calls, [])
            new = h.look([q])
            self.assertEqual(calls, [(5, 9)])
        finally:
            mod.fresh_instances = real
        self.assertEqual(len(new), 9)
        self.assertTrue(all(g.n == 5 and g.k == 2 for g in new))
        self.assertTrue(h.split_id.startswith("instances:"))
        self.assertEqual(read_log(os.path.join(self.dir, "log.jsonl"))[1]["size"], 9)

    def test_only_the_protocol_calls_the_instance_generator(self):
        users = []
        for base, _, files in os.walk(ROOT):
            if any(part in base for part in ("results", ".git", "__pycache__")):
                continue
            for f in files:
                if f.endswith(".py") and not f.startswith("test_"):
                    path = os.path.join(base, f)
                    with open(path, encoding="utf-8") as fh:
                        if "fresh_instances(" in fh.read():
                            users.append(os.path.relpath(path, ROOT))
        self.assertEqual(sorted(users), [os.path.join("skeinlab", "holdout.py"), os.path.join("skeinlab", "identities.py")])


class SmallRunA3(TempDir):
    def test_small_run_freezes_before_the_look_and_refuses_the_plant(self):
        self.assertEqual(quiet_main(["--config", "small", "--out", self.dir]), 0)
        recs = load(os.path.join(self.dir, "claims.jsonl"))
        reader = StatusReader(recs)
        held = [r for r in recs if r["statement"]["formal"]["type"] == "identity-heldout"
                and "milestone" not in r["statement"]["formal"]]     # A6 reuses the search under its own tag
        frozen = [r for r in held if r["kind"] == "conjecture"]
        tested = [r for r in held if r["kind"] != "conjecture"]
        self.assertEqual(len(frozen), len(tested))
        self.assertEqual({r["kind"] for r in tested}, {"enumerated-with-coverage"})
        pos = {r["id"]: n for n, r in enumerate(recs)}
        self.assertLess(max(pos[r["id"]] for r in frozen), min(pos[r["id"]] for r in tested))
        look = [e for e in read_log(os.path.join(self.dir, "holdout_log.jsonl"))
                if e["event"] == "look" and e["split"].startswith("instances:")]
        self.assertEqual(len(look), 1)
        self.assertEqual(sorted(look[0]["queries"]), sorted(r["id"] for r in frozen))
        plant = [r for r in tested if r["statement"]["formal"]["planted"]]
        self.assertEqual(len(plant), 1)
        self.assertEqual(reader.read_statement(plant[0]["statement_id"]).value, "no")
        ctrl = [r for r in recs if r["statement"]["formal"]["type"] == "planted-control"]
        self.assertEqual([reader.read_statement(r["statement_id"]).value for r in ctrl], ["yes"])
        comps = [r for r in recs if r["statement"]["formal"]["type"] == "identity-comparison"
                 and r["statement"]["formal"]["param"].startswith("proper-colourings")]
        self.assertEqual({reader.read_statement(r["statement_id"]).value for r in comps}, {"yes"})


if __name__ == "__main__":
    unittest.main()
