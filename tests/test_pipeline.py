"""Unified-boundary and independent synthetic positive/negative controls."""
from itertools import permutations
import unittest
from skeinlab.pipeline_check import PipelineRefused,verify,matrix_id,forced_min
from skeinlab.pipeline import improve,starts,local,timing_control,run
from skeinlab.one_obligation import port_plans


def matrix(n,heavy=None):
    return tuple(tuple(0 if i==j else 10 if (min(i,j),max(i,j))==heavy else 1
                       for j in range(n)) for i in range(n))


def base():
    c=matrix(4,(0,1))
    e=(0,1)
    z=(1,matrix_id(c),e,"T",((0,)*4,13,(0,2,1,3)))
    return c,e,z


def refusals():
    c,e,z=base(); d=matrix(4)
    return {
        "DOMAIN":(list(c),e,(*z[:3],"F",(13,(0,2,1,3)))),
        "TOUR_DATA":(c,e,(*z[:3],"F",(13,[0,2,1,3]))),
        "ENVELOPE":(c,e,list(z)),
        "VERSION":(c,e,(True,*z[1:])),
        "TARGET":(c,e,(*z[:2],(0,2),*z[3:])),
        "MATRIX_BIND":(c,e,(1,matrix_id(matrix(4,(1,2))),*z[2:])),
        "PAYLOAD":(c,e,(*z[:4],list(z[4]))),
        "LP_SHAPE":(c,e,(*z[:3],"L",(0,(),[0]*4,(),10,(0,2,1,3)))),
        "FORCED_VALUE":(c,e,(*z[:3],"F",(14,(0,2,1,3)))),
        "FORCED_TIE":(d,e,(1,matrix_id(d),e,"F",(4,(0,1,2,3)))),
    }


class PipelineTests(unittest.TestCase):
    def test_refusals(self):
        for b,args in refusals().items():
            with self.subTest(tag=b):
                if b in ("LP_SHAPE","DOMAIN","TOUR_DATA"):
                    # The underlying checker would also refuse the non-tuple vector.
                    from skeinlab.forced_bounds_check import BoundRefused
                    err=(PipelineRefused,BoundRefused)
                else:
                    err=PipelineRefused
                with self.assertRaisesRegex(err,"^"+b+"$"):
                    verify(*args)

    def test_positive_envelopes_and_cold(self):
        c,e,z=base()
        self.assertEqual(verify(c,e,z),e)
        self.assertEqual(verify(c,e,(*z[:3],"F",(13,(0,2,1,3)))),e)
        self.assertEqual(forced_min(c,e),13)
        hk=timing_control(c,(),(0,2,1,3))
        self.assertEqual((hk[0],hk[1],hk[5],hk[6]),("optimal","13","optimal","13"))
        v=run(c,(0,)*4,(),(0,)*4,port_plans())
        self.assertEqual(v[2][-1],"4")
        self.assertTrue(any(t[1][2]==e for t in v[6]))

    def test_signed_incumbents_against_independent_enumeration(self):
        for n in (4,5,6):
            for seed in range(3):
                c=tuple(tuple(0 if i==j else (min(i,j)*7+max(i,j)*11+i*j+seed*29)%17-8
                              for j in range(n)) for i in range(n))
                cheap=starts(c)[0]
                greedy,_=local(c,cheap)
                best,_,capped=improve(c,greedy)
                cost=lambda t:sum(c[a][b] for a,b in zip(t,t[1:]+t[:1]))
                ref=min(cost((0,)+t) for t in permutations(range(1,n)))
                self.assertFalse(capped)
                self.assertEqual(cost(best),ref)
                self.assertLessEqual(cost(greedy),cost(cheap))
