"""Synthetic behavior witnesses for every one-obligation checker refusal."""
import unittest
from itertools import permutations
from skeinlab.one_obligation import Finder,port_plans,propose_b
from skeinlab.one_obligation_check import RepairRefused,check_b,check_d,_kernel


def bcase():
    c=((0,4,2,7,11,7),(4,0,5,4,2,7),(2,5,0,5,1,11),
       (7,4,5,0,11,8),(11,2,1,11,0,7),(7,7,11,8,7,0))
    rows=((0,2,0,-1),(0,4,1,4),(0,5,0,-1),(1,2,1,2),(1,4,0,-1),
          (1,5,1,5),(2,4,0,-1),(2,5,2,-1),(4,5,0,-1))
    return c,(0,1),3,rows


def dcase(alt=False):
    h=3 if alt else 2
    c=((0,4,1,9,2,h),(4,0,7,6,6,7),(1,7,0,5,4,6),
       (9,6,5,0,9,8),(2,6,4,9,0,9),(h,7,6,8,9,0))
    rows=((0,4),(1,-1),(3,-1))+(((5,-1),) if alt else ())
    return c,(0,1),(2,4),2,rows


def change(rows,k,new):
    return rows[:k]+(new,)+rows[k+1:]


def refusal_cases():
    c,e,w,r=bcase()
    d,_,f,z,s=dcase()
    eq=tuple(tuple(0 if a==b else 1 for b in range(5)) for a in range(5))
    u=((0,3,0,-1),(0,4,0,-1),(1,3,0,-1),(1,4,0,-1),(3,4,0,-1))
    return {
        "DOMAIN":("B",(list(c),e,w,r)),
        "SHAPE":("B",((*c[:-1],c[-1]+(0,)),e,w,r)),
        "COST":("B",((*c[:-1],(*c[-1][:-1],False)),e,w,r)),
        "SYMMETRY":("B",((*c[:-1],(*c[-1][:-1],-1)),e,w,r)),
        "EDGE":("B",(c,(False,1),w,r)),
        "CITY":("B",(c,e,0,r)),
        "ROWS":("B",(c,e,w,list(r))),
        "COVERAGE":("B",(c,e,w,r[:-1])),
        "BUDGET":("B",(c,e,w,tuple((a,b,2,-1) if i<3 else (a,b,k,p) for i,(a,b,k,p) in enumerate(r)))),
        "ACTION":("B",(c,e,w,change(r,0,(0,2,0,5)))),
        "SINGLE":("B",(eq,e,2,u)),
        "BLOCK":("B",(c,e,w,change(r,1,(0,4,1,0)))),
        "KERNEL":("B",(eq,e,2,change(u,0,(0,3,2,-1)))),
        "REVEAL":("B",(c,e,w,change(r,7,(2,5,3,9)))),
        "MARK":("D",(d,e,(0,2),z,s)),
        "DIRECTION":("D",(d,e,f,0,s)),
        "D_ROWS":("D",(d,e,f,z,list(s))),
        "D_COVERAGE":("D",(d,e,f,z,s[:-1])),
        "TRIPLES":("D",(d,e,f,z,change(s,0,(0,-1)))),
        "D_REVEAL":("D",(d,e,f,z,change(s,0,(0,0)))),
        "PATH":("D",dcase(True)),
    }


def conditional(c,e):
    r={}
    for tail in permutations(range(1,len(c))):
        seq=(0,*tail,0)
        ed={tuple(sorted((a,b))) for a,b in zip(seq,seq[1:])}
        v=sum(c[a][b] for a,b in ed)
        k=e in ed
        r[k]=min(v,r.get(k,v))
    return r[True],r[False]


class RepairTests(unittest.TestCase):
    def test_refusals(self):
        for name,(mode,args) in refusal_cases().items():
            with self.subTest(name=name):
                with self.assertRaisesRegex(RepairRefused,"^"+name+"$"):
                    (check_b if mode=="B" else check_d)(*args)

    def test_positive_cases(self):
        c,e,w,r=bcase()
        self.assertEqual(check_b(c,e,w,r),e)
        self.assertEqual(propose_b(c,e,port_plans())[0],(w,r))
        self.assertEqual(conditional(c,e),(26,24))
        c,e,f,z,s=dcase()
        self.assertEqual(check_d(c,e,f,z,s),e)
        self.assertEqual(conditional(c,e),(29,26))

    def test_all_outside_matchings_needed(self):
        F=((0,1),(2,3),(4,5))
        R=((0,2),(1,4),(3,5))
        c=tuple(tuple(0 if a==b else 2 if tuple(sorted((a,b))) in F
                      else 1 if tuple(sorted((a,b))) in R else 6 for b in range(6)) for a in range(6))
        self.assertFalse(_kernel(c,F))
        self.assertFalse(Finder(c,(0,1),port_plans()).kernel(F))
        self.assertEqual(conditional(c,(0,1)),(9,17))

    def test_singletons_ties_and_proper_cycle(self):
        F=((0,1),(0,2),(2,3))
        c=tuple(tuple(0 if a==b else 5 if tuple(sorted((a,b))) in F else 1
                      for b in range(5)) for a in range(5))
        self.assertTrue(_kernel(c,F))
        eq=tuple(tuple(0 if a==b else 1 for b in range(5)) for a in range(5))
        self.assertFalse(_kernel(eq,F))
        self.assertTrue(_kernel(eq,((0,1),(0,2),(1,2))))
        self.assertFalse(_kernel(tuple(tuple(r[:4]) for r in eq[:4]),((0,1),(0,3),(1,2),(2,3))))
