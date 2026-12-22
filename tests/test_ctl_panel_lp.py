"""Regression (card 0021), LP fields of Duet's seven-city panel: the root subtour LP value, the forced subtour LP
value of every edge (SEC; 4,200 exact LPs) and the forced LP with three-tooth combs (COMB) on the rows where the
triage solved it, the E edges whose SEC value does not exceed the nearest-neighbour cost (1,197 rows). LP values
are unique whatever dual is found, so these fields depend on no choice of dual; every value here is the bound a
checked certificate gives (the test asserts certificate bound = LP value). Expected: no mismatch.

Explicit bounds: each LP runs under the caps of BIG (pivots, rounds, rows); a cap reached would read unknown and
fail the comparison, never pass it."""
import itertools
import unittest
from fractions import Fraction

from skeinlab import tspinst as TI
from tests import ctl_support as S

core = S.core
F = S.module("facts")
K = S.module("tsp_check")
TK = S.module("tsp_kind")
KIND = TK.TSPKind()
BIG = {u: 10 ** 8 for u in TK.UNITS}


class DuetPanelLP(unittest.TestCase):
    def test_no_mismatch_in_the_lp_fields(self):
        head, recs = S.duet_panel()
        tol, fields = head["tolerance"], head["edge_fields"]
        B = S.Brute(7)
        E = list(itertools.combinations(range(7), 2))
        compared = {"root LP value": 0, "SEC value": 0, "COMB value": 0}
        wrong, counts = [], {"SEC@OPT and not X3": 0, "root LP = OPT": 0, "unsound": 0, "COMB above SEC": 0}

        def lp(inst, test, target):
            facts = F.FactBase(KIND, inst)
            res = KIND.run(inst, test, target, facts.view(), core.Meter(BIG))
            self.assertEqual(res["outcome"], "yes", (test, target, res["stop"]))
            rec = res["records"][0]
            self.assertIsInstance(facts.add(rec, core.Meter({"check": 10 ** 8})), str)
            self.assertEqual(res["evidence"]["value"], res["evidence"]["lp_value"])     # the certificate is tight
            return Fraction(res["evidence"]["value"]), rec["stmt"]["pred"]["hi"] + 1      # the bound the record states

        for rec in recs:
            inst = TI.make_instance(S.matrix(7, rec["c"]), True)
            cost = B.costs(rec["c"])
            opt, lab, _ = B.labels(cost)
            through = B.through(cost)
            unn = Fraction(rec["UNN"])
            root, claimed = lp(inst, "ROOT", None)
            counts["root LP = OPT"] += 1 if root == opt else 0
            counts["unsound"] += 1 if claimed > opt else 0
            for q, (a, b) in enumerate(E):
                key = (rec["fam"], rec["seed"], q)
                row = dict(zip(fields, rec["edges"][q]))
                compared["root LP value"] += 1
                if not S.near(root, rec["LB"], tol):
                    wrong.append(("root LP value", key, str(root), rec["LB"]))
                sec, claimed = lp(inst, "SEC", K.edge_name(a, b))
                compared["SEC value"] += 1
                if not S.near(sec, row["SEC"], tol):
                    wrong.append(("SEC value", key, str(sec), row["SEC"]))
                counts["unsound"] += 1 if claimed > through[q] else 0
                counts["SEC@OPT and not X3"] += 1 if sec > opt and not row["X3"] else 0
                if lab[q] == "E" and sec <= unn:
                    comb, claimed = lp(inst, "COMB", K.edge_name(a, b))
                    compared["COMB value"] += 1
                    if not S.near(comb, row["COMB"], tol):
                        wrong.append(("COMB value", key, str(comb), row["COMB"]))
                    counts["unsound"] += 1 if claimed > through[q] or comb < sec else 0
                    counts["COMB above SEC"] += 1 if comb > sec else 0
        self.assertEqual(wrong[:10], [])
        self.assertEqual(compared, {"root LP value": 4200, "SEC value": 4200, "COMB value": 1197})
        self.assertEqual({k: counts[k] for k in ("SEC@OPT and not X3", "root LP = OPT", "unsound")},
                         {"SEC@OPT and not X3": 28, "root LP = OPT": 199, "unsound": 0})
        self.assertGreater(counts["COMB above SEC"], 0)


if __name__ == "__main__":
    unittest.main()
