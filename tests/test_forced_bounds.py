"""Exact certificate, solver, and weakened-rule controls on synthetic instances."""
from fractions import Fraction as Q
from itertools import combinations,permutations
import unittest

from skeinlab.forced_bounds import Instance,close,mincut,parity,tree_bound
from skeinlab.forced_bounds_check import BoundRefused,audit_lp,audit_tree,check_lp,check_tree


def mat(n,default,edits):
    return tuple(tuple(0 if a==b else edits.get((min(a,b),max(a,b)),default)
                       for b in range(n)) for a in range(n))


def edit(c,i,j,v):
    return tuple(tuple(v if a==i and b==j else x for b,x in enumerate(row)) for a,row in enumerate(c))


def prism():
    T=((0,3),(1,4),(2,5))
    c=mat(6,2,{**{(i,j):1 for i,j in combinations(range(6),2) if i//3==j//3},
               (0,3):1,(1,4):0,(2,5):0})
    e=(0,3); tour=(0,1,4,3,5,2)
    return c,e,2,((7,T),),(Q(1,2),)*6,(1,),(0,)*14,5,tour


def base():
    return mat(4,1,{}),(0,1),0,(),(Q(1,2),)*4,(),(0,)*5,4,(0,1,2,3)


def fixture_change(a,**kw):
    fields="costs edge rung cuts pi mu z L tour".split()
    return tuple(kw.get(k,v) for k,v in zip(fields,a))


def witnesses():
    q=base(); h=prism(); c=q[0]; d=h[0]
    return {
        "DOMAIN":("lp",fixture_change(q,costs=list(c))),
        "SHAPE":("lp",fixture_change(q,costs=(*c[:3],c[3]+(0,)))),
        "COST":("lp",fixture_change(q,costs=edit(c,3,3,False))),
        "SYMMETRY":("lp",fixture_change(q,costs=edit(c,3,3,-1))),
        "EDGE":("lp",fixture_change(q,edge=(False,1))),
        "TOUR":("lp",fixture_change(q,tour=(0,1,0,1))),
        "RUNG":("lp",fixture_change(q,rung=0,cuts=((1,()),),mu=(0,))),
        "CUT_FORMAT":("lp",fixture_change(q,rung=1,cuts=[(1,())],mu=(0,))),
        "SHORE":("lp",fixture_change(q,rung=1,cuts=((0,()),),mu=(1,),L=6)),
        "TEETH":("lp",fixture_change(h,cuts=((7,((False,3),(1,4),(2,5))),))),
        "ODD_CUT":("lp",fixture_change(q,rung=2,cuts=((3,((0,2),(1,3))),),mu=(0,))),
        "CUT_ORDER":("lp",fixture_change(q,rung=1,cuts=((2,()),(1,())),mu=(0,0))),
        "VECTOR":("lp",fixture_change(q,pi=list(q[4]))),
        "SIGN":("lp",fixture_change(q,rung=1,cuts=((1,()),(2,())),mu=(0,-1),L=3)),
        "FEASIBILITY":("lp",fixture_change(q,pi=(0,0,1,1),L=5)),
        "VALUE":("lp",fixture_change(q,L=5)),
        "STRICT":("strict",q),
        "PENALTIES":("tree",(d,(0,3),[0]*6,3,h[-1])),
    }


class BoundTests(unittest.TestCase):
    def test_each_refusal(self):
        modes={"lp":audit_lp,"strict":check_lp,"tree":audit_tree}
        for name,(mode,args) in witnesses().items():
            with self.subTest(name=name):
                with self.assertRaisesRegex(BoundRefused,"^"+name+"$"):
                    modes[mode](*args)

    def test_last_positions_and_odd_cases(self):
        q=base(); h=prism(); c=q[0]
        bad=[
            ("SHAPE",fixture_change(q,costs=(*c[:3],list(c[3])))),
            ("COST",fixture_change(q,costs=edit(c,3,2,True))),
            ("SYMMETRY",fixture_change(q,costs=edit(c,3,2,2))),
            ("TOUR",fixture_change(q,tour=(0,1,2,True))),
            ("TOUR",fixture_change(q,tour=(0,True,2,3))),
            ("TOUR",fixture_change(q,tour=(0,2,3,True))),
            ("TOUR",fixture_change(q,tour=(0,1,2,4))),
            ("TOUR",fixture_change(q,tour=(0,1,0,3))),
            ("VECTOR",fixture_change(q,z=(0,0,0,0,False))),
            ("SIGN",fixture_change(q,pi=(0,0,0,0),z=(0,0,0,0,-1),L=2)),
            ("SHORE",fixture_change(q,rung=1,cuts=((1,()),(15,())),mu=(0,1),L=6)),
            ("TEETH",fixture_change(h,cuts=((7,((0,3),(1,4),(2,True))),))),
            ("ODD_CUT",fixture_change(h,cuts=((7,((0,3),(1,4),(2,4),(2,5),(3,4))),),mu=(0,),pi=(0,)*6,L=1)),
            ("ODD_CUT",fixture_change(h,cuts=((7,((0,3),(1,4),(1,4))),),mu=(0,),pi=(0,)*6,L=1)),
            ("FEASIBILITY",fixture_change(q,pi=(0,0,1,1),z=(1,1,1,1,0),L=1)),
        ]
        for name,a in bad:
            with self.subTest(name=name):
                with self.assertRaisesRegex(BoundRefused,"^"+name+"$"):
                    audit_lp(*a)

    def test_prism_exact_ladder(self):
        c,e,*_=prism()
        self.assertEqual(check_lp(*prism()),e)
        b=Instance(c).root().fork(e)
        self.assertTrue(b.B.solve(150))
        b.require_opt()
        s=close(b,False,150,24,0)
        self.assertEqual(s[0],"optimal")
        self.assertEqual(b.values()[-1],4)
        p=close(b,True,150,24,12)
        self.assertEqual(p[0],"optimal")
        self.assertEqual(b.values()[-1],5)
        a,d=b.values()[-1],set(b.cuts)
        self.assertTrue(any(T for _,T in d))
        self.assertEqual(a,Q(5))

    def test_forced_target_on_tight_equations(self):
        c,e,*_=base()
        self.assertEqual(audit_lp(*base()),(4,4))
        # Exactly one unit of the target consumes the forced right hand side.
        q=fixture_change(base(),rung=1,cuts=((1,()),),pi=(0,Q(1,2),Q(1,2),Q(1,2)),mu=(Q(1,2),))
        self.assertEqual(audit_lp(*q),(4,4))
        # Last edge needs z=1, which must be charged in the bound.
        q=fixture_change(base(),pi=(0,0,1,1),z=(0,0,0,0,1))
        self.assertEqual(audit_lp(*q),(4,4))

    def test_mincut_against_all_shores(self):
        for n in range(4,9):
            I=Instance(mat(n,1,{}))
            for seed in range(5):
                x=tuple((i*i+7*j+3*i*j+seed*(i+j))%11 for i,j in I.E)
                small=min(sum(v for (i,j),v in zip(I.E,x) if ((S>>i)^(S>>j))&1)
                          for S in range(1,1<<(n-1)))
                self.assertEqual(mincut(I,x)[0],small)

    def test_wrap_signed_shift_and_tree(self):
        cs=[mat(4,1,{(0,1):10}),mat(4,1,{(1,2):10})]
        for c,e,t in zip(cs,((0,1),(1,2)),((0,2,1,3),(0,1,3,2))):
            p=(Q(-1,4),0,Q(1,4),0)
            L=tree_bound(c,e,p)
            self.assertEqual(check_tree(c,e,p,L,t),e)
            self.assertGreaterEqual(L,12)
        e=(0,1)
        a=mat(4,Q(-1,3),{(0,1):Q(-7,5),(2,3):Q(11,7)})
        I=Instance(a); b=I.root().fork(e)
        st=close(b,True,200,24,12)
        self.assertEqual(st[0],"optimal")
        L=b.values()[-1]
        v=min(sum(a[u][v] for u,v in zip((0,)+t,t+(0,))) for t in permutations((1,2,3))
              if 1 in (t[0],t[-1]))
        self.assertEqual(L,v)
