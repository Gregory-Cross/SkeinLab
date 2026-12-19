"""Behavior witnesses for wider exclusion refusal sites and finite controls."""
import unittest
from itertools import combinations, permutations, product

from skeinlab.wider_exchange import block_candidate, path_candidate, reach_candidate
from skeinlab.wider_exchange_check import WiderRefused, check_block, check_path


def network(n, edges):
    return tuple(tuple(0 if i == j else 3 if i < 2 or j < 2 or tuple(sorted((i, j))) in edges else 4
                       for j in range(n)) for i in range(n))


def all_equal(n):
    return network(n, set(combinations(range(2, n), 2)))


def block_only():
    return ((0,3,3,5,4,3),(3,0,5,1,7,3),(3,5,0,7,7,7),
            (5,1,7,0,3,2),(4,7,7,3,0,6),(3,3,7,2,6,0))


def pairs(n, w):
    return tuple((x,y,-1) for x,y in combinations((i for i in range(n) if i!=w),2) if (x,y)!=(0,1))


def refusal_cases():
    c = network(6, {(2,3),(4,5)})
    eq = all_equal(5)
    e = (0,1)
    row = pairs(5,2)
    dia = ((1,*c[0][1:]),*c[1:])
    badcost = ((False,*c[0][1:]),*c[1:])
    graph = network(6, {(2,3),(3,4),(4,5)})
    k35 = network(10, {(i,j) for i in range(2,5) for j in range(5,10)})
    return {
        "MATRIX": ("path",(list(c),e,"cut",())),
        "ROW": ("path",((c[0]+(0,),*c[1:]),e,"cut",())),
        "COST": ("path",(badcost,e,"cut",())),
        "SYMMETRY": ("path",(dia,e,"cut",())),
        "EDGE": ("path",(c,(False,1),"cut",())),
        "BLOCK_SIZE": ("block",(network(4,set()),e,2,())),
        "CITY": ("block",(eq,e,0,pairs(5,0))),
        "ROWS": ("block",(eq,e,2,list(row))),
        "COVERAGE": ("block",(eq,e,2,())),
        "SINGLE_GAIN": ("block",(eq,e,2,row)),
        "DIRECTION": ("block",(eq,e,2,((0,3,0),*row[1:]))),
        "BLOCK_GAIN": ("block",(eq,e,2,tuple((a,b,b) for a,b,_ in row))),
        "PATH_VERTICES": ("path",(c,e,"cut",[])),
        "PATH_KIND": ("path",(c,e,"invalid",())),
        "CUT_SIZE": ("path",(k35,e,"cut",(2,3,4))),
        "CUT_COMPONENTS": ("path",(eq,e,"cut",())),
        "LEAF_COUNT": ("path",(graph,e,"leaves",(2,5))),
        "LEAF_DEGREE": ("path",(eq,e,"leaves",(2,3,4))),
        "REACH_SCOPE": ("path",(c,e,"reach",(2,))),
        "REACH_LIVE": ("path",(eq,e,"reach",())),
    }


def two_costs(c, e):
    result = {}
    for tail in permutations(range(1,len(c))):
        tour = (0,*tail,0)
        es = {tuple(sorted((a,b))) for a,b in zip(tour,tour[1:])}
        val = sum(c[a][b] for a,b in es)
        t = e in es
        result[t] = min(val,result.get(t,val))
    return result[True],result[False]


class WiderTests(unittest.TestCase):
    def test_refusals(self):
        for name,(fn,args) in refusal_cases().items():
            with self.subTest(name=name):
                with self.assertRaisesRegex(WiderRefused,"^"+name+"$"):
                    (check_block if fn=="block" else check_path)(*args)

    def test_block_only(self):
        e=(0,1); c=block_only()
        b,_,work=block_candidate(c,e)
        self.assertIsNotNone(b)
        self.assertGreater(work[1],0)
        self.assertTrue(any(p!=-1 for _,_,p in b[1]))
        self.assertEqual(check_block(c,e,*b),e)
        self.assertEqual(two_costs(c,e),(21,20))

    def test_cut_only_vs_block(self):
        W=range(2,8); e=(0,1)
        c=network(8,{(i,j) for i,j in combinations(W,2) if (i<5)==(j<5)})
        self.assertIsNone(block_candidate(c,e)[0])
        self.assertEqual(path_candidate(c,e)[0],("cut",()))
        self.assertEqual(check_path(c,e,"cut",()),e)
        self.assertEqual(check_path(c,e,"reach",()),e)
        self.assertEqual(two_costs(c,e),(25,24))

    def test_bipartite_cut_and_ties(self):
        c=network(8,{(i,j) for i in (2,3) for j in (4,5,6,7)})
        self.assertEqual(path_candidate(c,(0,1))[0],("cut",(2,3)))
        self.assertEqual(check_path(c,(0,1),"cut",(2,3)),(0,1))
        a=all_equal(5)
        self.assertIsNone(block_candidate(a,(0,1))[0])
        self.assertIsNone(path_candidate(a,(0,1))[0])
        self.assertIsNone(reach_candidate(a,(0,1))[0])

    def test_reach_exhaustive_five_internal_vertices(self):
        W=tuple(range(2,7))
        pairs0=tuple(combinations(W,2))
        for mask in product((0,1),repeat=len(pairs0)):
            g={e for e,b in zip(pairs0,mask) if b}
            c=network(7,g)
            expected=any(all(tuple(sorted((a,b))) in g for a,b in zip(p,p[1:])) for p in permutations(W))
            cert,route,_=reach_candidate(c,(0,1))
            self.assertEqual(bool(route),expected)
            self.assertEqual(bool(cert),not expected)
            if expected:
                with self.assertRaisesRegex(WiderRefused,"^REACH_LIVE$"):
                    check_path(c,(0,1),"reach",())
            else:
                self.assertEqual(check_path(c,(0,1),"reach",()),(0,1))
