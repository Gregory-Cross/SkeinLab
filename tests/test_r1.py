"""Tests for the A2 review fixes (card A02-R1): I1, I2, I3 (new-piece protocol), I4, N1-N3, N5."""
import contextlib
import io
import os
import random
import shutil
import tempfile
import unittest

import run_all
from skeinlab import algebra as A
from skeinlab import census as census_mod
from skeinlab.census import enumerate_census
from skeinlab.claims import Store, load, make_claim
from skeinlab.holdout import HeldOut, HoldoutError, read_log
from skeinlab.linalg import certify_rank
from skeinlab.linalg_check import check_certificate, check_integer_inverse, check_mod_inverse
from skeinlab.report import ScopeRefused, StoredAnswerRefused, check_scope, load_store, overclaims, rank_text
from skeinlab.status import StatusReader

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def ev(**extra):
    e = {"code_version": "test", "command": "test", "inputs": {}, "outputs": {}, "checker": "none"}
    e.update(extra)
    return e


def sym_low_rank(rng, n, r, lo=-3, hi=3):
    A_ = [[rng.randint(lo, hi) for _ in range(r)] for _ in range(n)]
    return [[sum(A_[i][t] * A_[j][t] for t in range(r)) for j in range(n)] for i in range(n)]


class TempDir(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="skeinlab-r1-")

    def tearDown(self):
        shutil.rmtree(self.dir)


# ---------------------------------------------------------------- N1
class CheckerInputs(unittest.TestCase):
    def test_ragged_tables_refused(self):
        cases = [([[1, 2], [2, 4, 7]], {"field": "Q", "p": None, "rank": 1, "minor_rows": [0], "minor_cols": [0],
                                        "basis_rows": [0], "coefficients": [[1, ["2"]]]}),
                 ([[], [5]], {"field": "Q", "p": None, "rank": 0, "minor_rows": [], "minor_cols": [],
                              "basis_rows": [], "coefficients": [[0, []], [1, []]]}),
                 ([[1, 2], [2]], {"field": "GF(3)", "p": 3, "rank": 1, "minor_rows": [0], "minor_cols": [0],
                                  "basis_rows": [0], "coefficients": [[1, [2]]]})]
        for T, cert in cases:
            ok, why = check_certificate(T, cert, cert["p"])
            self.assertFalse(ok, (T, why))

    def test_non_int_entries_refused(self):
        from fractions import Fraction
        for bad in (Fraction(1, 2), True, "1"):
            T = [[1, 2], [2, bad]]
            ok, _ = check_certificate(T, certify_rank([[1, 2], [2, 4]], None), None)
            self.assertFalse(ok)

    def test_coefficient_parse_errors_return_false(self):
        T = [[1, 2], [2, 4]]
        cert = certify_rank(T, None)
        for s in ("1/0", "2\n", "2 ", "+2"):
            bad = dict(cert, coefficients=[[cert["coefficients"][0][0], [s]]])
            ok, why = check_certificate(T, bad, None)
            self.assertFalse(ok, s)


# ---------------------------------------------------------------- I2
class InverseChecked(unittest.TestCase):
    def test_identity_check(self):
        M = [[2, 1], [1, 1]]
        self.assertTrue(check_integer_inverse(M, 1, [[1, -1], [-1, 2]])[0])
        self.assertFalse(check_integer_inverse(M, 0, [[0, 0], [0, 0]])[0])
        self.assertFalse(check_integer_inverse(M, -1, [[-1, 1], [1, -2]])[0])
        self.assertFalse(check_integer_inverse(M, 1, [[1, -1], [-1, 3]])[0])
        p = 2 ** 61 - 1
        self.assertTrue(check_mod_inverse(M, [[1, p - 1], [p - 1, 2]], p)[0])
        self.assertFalse(check_mod_inverse(M, [[1, 0], [0, 1]], p)[0])

    def test_fake_zero_inverse_is_refused(self):
        # the review's probe P7: with d = 0 and B = 0 every comparison read 0 == 0
        rng = random.Random(3)
        T = sym_low_rank(rng, 30, 4)
        T[27][28] += 1
        T[28][27] += 1
        disc, held = list(range(24)), list(range(24, 30))
        D = [[T[i][j] for j in disc] for i in disc]
        R = [disc[x] for x in certify_rank(D, None)["basis_rows"]]
        old = A.integer_inverse
        A.integer_inverse = lambda M: (0, [[0] * len(M) for _ in M])
        try:
            with self.assertRaises(A.InverseRefused):
                A.prediction_check(T, R, held, disc)
            M = [[T[a][b] for b in R] for a in R]
            with self.assertRaises(A.InverseRefused):
                A.fresh_prediction_check(R, M, disc, {x: [T[x][b] for b in R] for x in disc}, [], [])
        finally:
            A.integer_inverse = old
        self.assertEqual(A.prediction_check(T, R, held, disc)["failures_HH"], 1)

    def test_wrong_mod_inverse_is_refused(self):
        old_max, old_inv = A.EXACT_R_MAX, A._inverse_mod
        A.EXACT_R_MAX = 0
        A._inverse_mod = lambda M, p: [[1 if i == j else 0 for j in range(len(M))] for i in range(len(M))]
        try:
            with self.assertRaises(A.InverseRefused):
                A.checked_inverse([[2, 1], [1, 1]])
        finally:
            A.EXACT_R_MAX, A._inverse_mod = old_max, old_inv


# ---------------------------------------------------------------- I3 (protocol and check)
class FreshProtocol(TempDir):
    def test_pieces_exist_only_inside_the_look(self):
        calls = []
        real = census_mod.fresh_pieces

        def spy(k, n, m):
            calls.append((k, n, m))
            return real(k, n, m)

        census_mod.fresh_pieces = spy
        try:
            store = Store(os.path.join(self.dir, "claims.jsonl"), fresh=True)
            q = store.append(make_claim({"type": "x"}, "frozen", "s", "conjecture", ev(stop="frozen"),
                                        gives="unknown"))
            log = os.path.join(self.dir, "log.jsonl")
            h = HeldOut.fresh(2, 5, 7, log, store.ids)
            self.assertEqual(calls, [])
            self.assertIsNone(h._items)
            with self.assertRaises(HoldoutError):
                h.look(["not-frozen"])
            self.assertEqual(calls, [])
            new = h.look([q])
            self.assertEqual(calls, [(2, 5, 7)])
            with self.assertRaises(HoldoutError):
                h.look([q])
            with self.assertRaises(HoldoutError):
                HeldOut.fresh(2, 5, 7, log, store.ids)
        finally:
            census_mod.fresh_pieces = real
        self.assertEqual(len(new), 7)
        events = read_log(log)
        self.assertEqual([e["event"] for e in events], ["created", "look"])
        self.assertEqual(events[1]["size"], 7)
        self.assertIn("items_sha256", events[1])

    def test_new_pieces_are_outside_the_census(self):
        C = set(enumerate_census(2, 4))
        new = census_mod.fresh_pieces(2, 5, 30)
        self.assertEqual(len(set(new)), 30)
        self.assertTrue(all(g.n == 5 and g.k == 2 and g not in C for g in new))
        self.assertEqual(new, census_mod.fresh_pieces(2, 5, 30))

    def test_only_the_protocol_calls_the_generator(self):
        users = []
        for base, _, files in os.walk(ROOT):
            if any(part in base for part in ("results", ".git", "__pycache__")):
                continue
            for f in files:
                if f.endswith(".py") and not f.startswith("test_"):
                    path = os.path.join(base, f)
                    with open(path, encoding="utf-8") as fh:
                        if "fresh_pieces(" in fh.read():
                            users.append(os.path.relpath(path, ROOT))
        self.assertEqual(sorted(users), [os.path.join("skeinlab", "census.py"), os.path.join("skeinlab", "holdout.py")])

    def test_fresh_check_low_rank_and_perturbed(self):
        rng = random.Random(11)
        T = sym_low_rank(rng, 40, 4)
        disc, new = list(range(24)), list(range(24, 40))
        D = [[T[i][j] for j in disc] for i in disc]
        R = [disc[x] for x in certify_rank(D, None)["basis_rows"]]
        M = [[T[a][b] for b in R] for a in R]
        v = {x: [T[x][b] for b in R] for x in disc}
        rows = [[T[h][x] for x in disc] for h in new]
        nn = [[None] * a + [T[new[a]][new[b]] for b in range(a, len(new))] for a in range(len(new))]
        res = A.fresh_prediction_check(R, M, disc, v, rows, nn)
        self.assertEqual(res["failures_ND"] + res["failures_NN"], 0)
        self.assertEqual(res["pairs_NN"], 16 * 17 // 2)
        self.assertEqual(res["pairs_ND"], 16 * (24 - len(R)))
        nn[3][9] += 1
        rows[5][next(t for t, x in enumerate(disc) if x not in R)] += 1
        res = A.fresh_prediction_check(R, M, disc, v, rows, nn)
        self.assertEqual((res["failures_ND"], res["failures_NN"]), (1, 1))


# ---------------------------------------------------------------- I1, I4: readings
def read(store_path, cid):
    recs = load(store_path)
    by = {r["id"]: r for r in recs}
    return StatusReader(recs).read_statement(by[cid]["statement_id"]).value


class Readings(TempDir):
    def test_estimate_reads_unknown_even_if_it_says_yes(self):
        path = os.path.join(self.dir, "c.jsonl")
        s = Store(path, fresh=True)
        a = s.append(make_claim({"type": "t", "n": 1}, "rank 3", "s", "estimate", ev(checker_result="FAIL: x"),
        gives="yes"))
        b = s.append(make_claim({"type": "t", "n": 2}, "conj", "s", "conjecture", ev(stop="frozen"), gives="unknown",
                                rests_on=[a]))
        self.assertEqual(read(path, a), "unknown")
        self.assertEqual(read(path, b), "unknown")

    def test_rank_outcome_refused(self):
        kind, gives, extra = run_all.rank_outcome(False, "minor determinant is 0 over Q")
        self.assertEqual((kind, gives), ("estimate", "unknown"))
        self.assertTrue(extra["stop"].startswith("checker refused: "))

    def test_failing_checks_read_no_for_the_positive_statement(self):
        path = os.path.join(self.dir, "c.jsonl")
        s = Store(path, fresh=True)
        for i, (fails, unproved, want) in enumerate([(3, 0, "no"), (0, 0, "yes"), (0, 5, "unknown"), (1, 5, "no")]):
            gives, extra = run_all.check_outcome(fails, unproved)
            for t in ("algebra-closure", "fresh-prediction", "discovery-reaches-rank"):
                c = s.append(make_claim({"type": t, "case": i}, "the positive statement holds", "s", "computed",
                                        ev(failures=fails, **extra), gives=gives))
                self.assertEqual(read(path, c), want, (t, fails, unproved))
        self.assertEqual(run_all.control_outcome(True), "no")
        self.assertEqual(run_all.control_outcome(False), "yes")
        self.assertEqual(run_all.recheck_outcome(False)[0], "unknown")


# ---------------------------------------------------------------- N5
class PerturbedControl(unittest.TestCase):
    def test_every_control_refused_over_every_field(self):
        rng = random.Random(5)
        T = sym_low_rank(rng, 12, 3, lo=-2, hi=4)
        for p in run_all.FIELDS:
            cert = certify_rank(T, p)
            self.assertTrue(check_certificate(T, cert, p)[0])
            names = []
            for name, Tc, bad, note in run_all.corrupt_controls(T, cert):
                names.append(name)
                if bad is not None:
                    self.assertFalse(check_certificate(Tc, bad, p)[0], (p, name))
            self.assertIn("perturbed-table", names)


# ---------------------------------------------------------------- N2, N3
def formal_pred(**kw):
    f = {"type": "gluing-prediction", "applies_to": "discovery:x", "param": "p", "k": 1, "basis_size": 3,
         "discovery_size": 40, "presented_as": "finding"}
    f.update(kw)
    return make_claim({k: v for k, v in f.items() if v is not None}, "summary", "discovery:x", "computed", ev(),
    gives="yes")


class ReportGuards(unittest.TestCase):
    def test_stored_answer_fails_closed(self):
        check_scope(formal_pred())
        for bad in (dict(presented_as="Finding"), dict(discovery_size=None), dict(discovery_size="40"),
                    dict(basis_size=None), dict(basis_size=40), dict(basis_size=41)):
            with self.assertRaises(StoredAnswerRefused, msg=str(bad)):
                check_scope(formal_pred(**bad))
        check_scope(formal_pred(presented_as="candidate", basis_size=40))

    def test_overclaim_texts(self):
        for t in ("f has connection rank 5.", "connection rank: 5.", "the rank of the connection matrix is 5.",
                  "The connection rank of p at k = 1 equals exactly 3."):
            self.assertTrue(overclaims(t), t)
        for t in ("the connection rank is at least 5", "a connection matrix", "rank 5 of the table"):
            self.assertFalse(overclaims(t), t)
        for fld in ("Q", "GF(2)", "GF(2^61-1)"):
            self.assertFalse(overclaims(rank_text(fld, 648, "matchings", "census:k=3", 8, 3)))
        rec = make_claim({"type": "table-rank", "applies_to": "c", "bound_on_connection_rank": "lower"},
                         "So f has connection rank 5.", "c", "computed", ev(), gives="yes")
        with self.assertRaises(ScopeRefused):
            check_scope(rec)


# ---------------------------------------------------------------- end to end (small configuration)
OUTCOME_KEYS = {"holds", "failures", "agrees", "symmetric", "checker_result", "burnside_count", "certified_rank",
                "found", "stores_answers", "M_nonsingular", "reason", "f_G1", "glued_G1", "pairs_HH", "pairs_ND"}


def quiet_main(argv):
    with contextlib.redirect_stdout(io.StringIO()):
        return run_all.main(argv)


class EndToEnd(TempDir):
    def test_refused_certificate_licenses_nothing_downstream(self):
        real = run_all.check_certificate

        def refuse_q(T, cert, field):
            if cert.get("p") is None:
                return False, "refused by the test"
            return real(T, cert, field)

        run_all.check_certificate = refuse_q
        try:
            code = quiet_main(["--config", "small", "--out", self.dir])
        finally:
            run_all.check_certificate = real
        self.assertEqual(code, 1)
        recs = load_store(run_all.store_paths(self.dir))      # every store file (card S1)
        reader = StatusReader(recs)
        by = {r["id"]: r for r in recs}
        refused = {r["id"] for r in recs if r["statement"]["formal"].get("type") == "table-rank"
                   and r["statement"]["formal"].get("field") == "Q"}
        self.assertTrue(refused)
        down = set(refused)
        changed = True
        while changed:
            changed = False
            for r in recs:
                if r["id"] not in down and any(d in down for d in r["rests_on"]):
                    down.add(r["id"])
                    changed = True
        types = {by[i]["statement"]["formal"]["type"] for i in down}
        self.assertTrue({"gluing-prediction", "fresh-prediction", "discovery-reaches-rank", "algebra-closure",
                         "algebra-commutative", "algebra-associative"} <= types, types)
        for i in down:
            self.assertNotEqual(reader.read_statement(by[i]["statement_id"]).value, "yes", by[i]["statement"]["text"])
        # and the statements whose only pieces are downstream (e.g. the frozen fresh conjecture) do not read yes
        sids = {by[i]["statement_id"] for i in down}
        for sid in sids:
            self.assertNotEqual(reader.read_statement(sid).value, "yes")

    def test_small_run_statements_are_outcome_free(self):
        self.assertEqual(quiet_main(["--config", "small", "--out", self.dir]), 0)
        recs = load_store(run_all.store_paths(self.dir))      # every store file (card S1)
        self.assertEqual(len(run_all.store_paths(self.dir)), 2)
        for r in recs:
            bad = OUTCOME_KEYS & set(r["statement"]["formal"])
            self.assertFalse(bad, (r["statement"]["formal"]["type"], bad))
        reader = StatusReader(recs)
        fresh = [r for r in recs if r["statement"]["formal"]["type"] == "fresh-prediction"]
        frozen = [r for r in fresh if r["kind"] == "conjecture"]
        tested = [r for r in fresh if r["kind"] == "computed"]
        self.assertEqual(len(frozen), len(tested))
        self.assertEqual({r["statement_id"] for r in frozen}, {r["statement_id"] for r in tested})
        # the frozen pieces come before the fresh look in the log, the tested pieces after
        pos = {r["id"]: n for n, r in enumerate(recs)}
        for k in {r["statement"]["formal"]["k"] for r in fresh}:
            self.assertLess(max(pos[r["id"]] for r in frozen if r["statement"]["formal"]["k"] == k),
                            min(pos[r["id"]] for r in tested if r["statement"]["formal"]["k"] == k))
        # card A6-R4: its one look at H_t also uses HeldOut's generator form ("fresh:"), and is not a fresh-piece look
        a6r4 = {r["id"] for r in recs if r["statement"]["formal"]["type"] == "a6-matchings-rank-prediction"}
        looks = [e for e in read_log(os.path.join(self.dir, "holdout_log.jsonl")) if e["event"] == "look"
                 and e["split"].startswith("fresh:") and not a6r4 & set(e["queries"])]
        self.assertEqual(len(looks), 4)
        self.assertTrue(all(q in {r["id"] for r in frozen} for e in looks for q in e["queries"]))
        rand = [r for r in tested if r["statement"]["formal"]["param"] == "random-control"]
        self.assertTrue(all(reader.read_statement(r["statement_id"]).value == "no" for r in rand))


if __name__ == "__main__":
    unittest.main()
