from fractions import Fraction
from itertools import combinations
import unittest

from skeinlab.vocab20 import _opt_h, cone_distances, features, vectors, V0_NAMES, V1_NAMES


def build(n, lows):
    return tuple(tuple(0 if u==v else 1 if tuple(sorted((u,v))) in lows else 2
                       for v in range(n)) for u in range(n))


class TestVocabulary(unittest.TestCase):
    def test_simplex_nontrivial_balance(self):
        # z2 >= z1+h, and zk+2h<=1. h=1/3, z2=1/3, z1=0.
        self.assertEqual(_opt_h([[1,-1,1],[1,0,2],[0,1,2]],[0,1,1],3),
                         Fraction(1,3))

    def test_cycle_and_rank_shape(self):
        c=build(4,{(0,1),(1,2),(2,3),(0,3)})
        a,b=features(c,(0,1),"V0"),features(c,(0,1),"V1")
        self.assertEqual(len(a),len(V0_NAMES))
        self.assertEqual(len(b),len(V1_NAMES))
        self.assertEqual(a,b[:len(a)])
        f=dict(zip(V0_NAMES,a))
        self.assertEqual(f["knn1_union"],1)
        self.assertEqual(f["cost_rank_weak_max"],2)
        self.assertEqual(f["root0_alpha"],0)
        g=dict(zip(V0_NAMES,features(c,(0,2),"V0")))
        self.assertEqual(g["root0_alpha"],1)
        self.assertEqual(g["lp_edge_reduced_cost"],1)

    def test_exact_cone_controls(self):
        c=build(4,set(combinations(range(4),2)))
        self.assertEqual(cone_distances(c),(0,0,0))
        # A=2,B=4,Q=2; Supnick's B<=Q is violated by 2, others pass.
        ring=build(4,{(0,1),(1,2),(2,3),(0,3)})
        self.assertEqual(cone_distances(ring),(0,Fraction(1,2),0))
        # A=3,B=2,Q=2, and demanded extremes give a radius-1/4 fit.
        x=build(4,set(combinations(range(4),2))-{(0,1)})
        self.assertEqual(cone_distances(x),(Fraction(1,4),Fraction(1,4),Fraction(1,4)))

    def test_refusals_and_edge_binding(self):
        c=build(4,{(0,1),(1,2),(2,3),(0,3)})
        with self.assertRaises(ValueError):
            features(c,(1,0),"V0")
        with self.assertRaises(ValueError):
            features(c,(0,1),"V2")
        with self.assertRaises(ValueError):
            vectors(build(4,{(0,1),(1,2),(2,3)}),"V0")


if __name__=="__main__":
    unittest.main()
