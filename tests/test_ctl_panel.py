"""Regression (card 0021): Duet's seven-city panel of controller design R1 (200 instances, 4,200 edges), the
fields that depend on no choice of LP dual, recomputed with the controller's own tests and compared with the
values Duet recorded (tests/data/ctl_duet_panel_n7.jsonl; Duet's code is not run). This module holds the fields
that need no LP: label, OPT, nearest-neighbour cost, JV and MAX3 with their gains, X2, X3 and the plain 1-tree
bound. tests/test_ctl_panel_lp.py holds the LP fields. Expected, as in the triage (check c3): no mismatch.

Conventions of the recorded rows: JV gain and MAX3 margin are those of the first witness in index order when the
test passes, else the greatest over the witnesses; the nearest-neighbour tour starts at city 0; the 1-tree is
rooted at city 0 with no penalties. The counts at the end are what the triage observed on this panel; nothing in
the controller uses them (MAX3 implies X3, in particular, is author evidence only)."""
import itertools
import unittest
from fractions import Fraction

from skeinlab import tspinst as TI
from skeinlab.util import file_sha256
from tests import ctl_support as S

core = S.core
F = S.module("facts")
K = S.module("tsp_check")
TK = S.module("tsp_kind")
KIND = TK.TSPKind()
BIG = {u: 10 ** 8 for u in TK.UNITS}
FIXTURE_SHA256 = "eb76f0b98ce9e767f17f9002314494d01e0afae68733613170754cefa8ec4b20"
SOURCE_SHA256 = "d1d41b1664779f7631715bfff33a28f2ad05bc83e68dc8bf13aa8ba824324a0d"


def evidence(inst, test, target=None):
    res = KIND.run(inst, test, target, F.FactBase(KIND, inst).view(), core.Meter(BIG))
    return res["outcome"], res["evidence"]


class DuetPanelFast(unittest.TestCase):
    def test_the_fixture_is_the_bound_one(self):
        self.assertEqual(file_sha256(S.PANEL_FILE), FIXTURE_SHA256)
        head, recs = S.duet_panel()
        self.assertEqual((head["source_sha256"], head["rows"], head["n"], len(recs)), (SOURCE_SHA256, 4200, 7, 200))
        self.assertEqual(head["edge_fields"], ["lab", "JV", "JVgain", "MAX3", "MAX3marg", "X2", "X3", "TREE0", "SEC",
                                               "COMB"])
        self.assertEqual([(r["fam"], r["seed"]) for r in recs],
                         [(f, s) for f in ("euclid", "uniform") for s in range(100)])
        self.assertTrue(all(len(r["c"]) == 21 and len(r["edges"]) == 21 for r in recs))

    def test_no_mismatch_in_4200_rows(self):
        head, recs = S.duet_panel()
        tol, fields = head["tolerance"], head["edge_fields"]
        B = S.Brute(7)
        E = list(itertools.combinations(range(7), 2))
        compared, wrong, bad_rows = {}, [], set()
        counts = {k: 0 for k in ("E edges", "MAX3 and not JV", "MAX3 and not X2", "X2 and not MAX3",
                                 "X3 and not MAX3", "MAX3 and not X3", "JV and not MAX3", "X2 and not X3",
                                 "unsound")}

        def cmp(name, key, ok, mine, theirs):
            compared[name] = compared.get(name, 0) + 1
            if not ok:
                wrong.append((name, key, str(mine), theirs))
                bad_rows.add(key)

        for rec in recs:
            inst = TI.make_instance(S.matrix(7, rec["c"]), True)
            cost = B.costs(rec["c"])
            opt, lab, _ = B.labels(cost)
            _, nn = evidence(inst, "NN")
            for q, (a, b) in enumerate(E):
                key = (rec["fam"], rec["seed"], q)
                row = dict(zip(fields, rec["edges"][q]))
                name = K.edge_name(a, b)
                jv, ev = evidence(inst, "JV", name)
                gain = Fraction(ev["gain"] if jv == "yes" else ev["best_gain"])
                m3, ev = evidence(inst, "MAX3", name)
                margin = Fraction(ev["margin"] if m3 == "yes" else ev["best_margin"])
                x2, _ = evidence(inst, "X2", name)
                x3, _ = evidence(inst, "X3", name)
                _, ev = evidence(inst, "TREE0", name)
                for verdict in (jv, m3, x2, x3):
                    self.assertIn(verdict, ("yes", "no"))
                J, M, X2, X3 = (v == "yes" for v in (jv, m3, x2, x3))
                cmp("label", key, lab[q] == row["lab"], lab[q], row["lab"])
                cmp("OPT", key, S.near(opt, rec["OPT"], tol), opt, rec["OPT"])
                cmp("NN cost", key, S.near(nn["cost"], rec["UNN"], tol), nn["cost"], rec["UNN"])
                cmp("JV verdict", key, J is row["JV"], J, row["JV"])
                cmp("JV gain", key, S.near(gain, row["JVgain"], tol), gain, row["JVgain"])
                cmp("MAX3 verdict", key, M is row["MAX3"], M, row["MAX3"])
                cmp("MAX3 margin", key, S.near(margin, row["MAX3marg"], tol), margin, row["MAX3marg"])
                cmp("X2 verdict", key, X2 is row["X2"], X2, row["X2"])
                cmp("X3 verdict", key, X3 is row["X3"], X3, row["X3"])
                cmp("TREE0 value", key, S.near(Fraction(ev["value"]), row["TREE0"], tol), ev["value"], row["TREE0"])
                for label, cond in (("E edges", lab[q] == "E"), ("MAX3 and not JV", M and not J),
                                    ("MAX3 and not X2", M and not X2), ("X2 and not MAX3", X2 and not M),
                                    ("X3 and not MAX3", X3 and not M), ("MAX3 and not X3", M and not X3),
                                    ("JV and not MAX3", J and not M), ("X2 and not X3", X2 and not X3),
                                    ("unsound", (J or M or X2 or X3) and lab[q] != "E")):
                    counts[label] += 1 if cond else 0
        self.assertEqual(wrong[:10], [])
        self.assertEqual(len(bad_rows), 0)                                   # 0 of 4,200 rows mismatch
        self.assertEqual(compared, {k: 4200 for k in ("label", "OPT", "NN cost", "JV verdict", "JV gain",
                                                      "MAX3 verdict", "MAX3 margin", "X2 verdict", "X3 verdict",
                                                      "TREE0 value")})
        self.assertEqual(counts, {"E edges": 2680, "MAX3 and not JV": 604, "MAX3 and not X2": 20,
                                  "X2 and not MAX3": 876, "X3 and not MAX3": 1250, "MAX3 and not X3": 0,
                                  "JV and not MAX3": 0, "X2 and not X3": 0, "unsound": 0})


if __name__ == "__main__":
    unittest.main()
