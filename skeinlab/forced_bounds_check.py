"""Independent exact forced-edge certificates; no import of a proposer."""
from fractions import Fraction
from itertools import combinations


class BoundRefused(ValueError):
    """This input does not certify a strict forced-edge exclusion."""


def _number(x):
    return type(x) in (int,Fraction)


def _edge(e,n):
    return type(e) is tuple and len(e)==2 and all(type(x) is int for x in e) and 0<=e[0]<e[1]<n


def cut_value(mask,teeth,f):
    a,b=f
    if ((mask>>a)^(mask>>b))&1:
        return -1 if f in teeth else 1
    return 0


def _domain(c,e):
    if type(c) is not tuple or not 4<=len(c)<=12:
        raise BoundRefused("DOMAIN")
    n=len(c)
    if any(type(r) is not tuple or len(r)!=n for r in c):
        raise BoundRefused("SHAPE")
    if any(not _number(x) for r in c for x in r):
        raise BoundRefused("COST")
    if any(c[i][i]!=0 or any(c[i][j]!=c[j][i] for j in range(i)) for i in range(n)):
        raise BoundRefused("SYMMETRY")
    if not _edge(e,n):
        raise BoundRefused("EDGE")
    return n


def _tour(c,t,n):
    if type(t) is not tuple or len(t)!=n or any(type(i) is not int for i in t) or tuple(sorted(t))!=tuple(range(n)):
        raise BoundRefused("TOUR")
    return sum(c[t[i]][t[(i+1)%n]] for i in range(n))


def _values(L,U,claimed):
    if not _number(claimed) or L!=claimed:
        raise BoundRefused("VALUE")
    return L,U


def _strict(e,L,U):
    if L<=U:
        raise BoundRefused("STRICT")
    return e


def _rational_vector(x,n):
    return type(x) is tuple and len(x)==n and all(_number(v) for v in x)


def audit_lp(c,e,rung,cuts,pi,mu,z,claimed,tour):
    n=_domain(c,e)
    U=_tour(c,tour,n)
    E=tuple(f for f in combinations(range(n),2) if f!=e)
    if type(rung) is not int or rung not in (0,1,2) or (rung==0 and cuts):
        raise BoundRefused("RUNG")
    if type(cuts) is not tuple or any(type(row) is not tuple or len(row)!=2 for row in cuts):
        raise BoundRefused("CUT_FORMAT")
    full=(1<<n)-1
    for mask,T in cuts:
        if type(mask) is not int or not 0<mask<full or mask>full^mask:
            raise BoundRefused("SHORE")
        if type(T) is not tuple or any(not _edge(f,n) for f in T):
            raise BoundRefused("TEETH")
        if T and (rung!=2 or len(T)%2==0 or tuple(sorted(set(T)))!=T or any(cut_value(mask,(),f)==0 for f in T)):
            raise BoundRefused("ODD_CUT")
    if tuple(sorted(set(cuts)))!=cuts:
        raise BoundRefused("CUT_ORDER")
    if not _rational_vector(pi,n) or not _rational_vector(mu,len(cuts)) or not _rational_vector(z,len(E)):
        raise BoundRefused("VECTOR")
    if any(y<0 for y in mu) or any(y<0 for y in z):
        raise BoundRefused("SIGN")
    for k,f in enumerate(E):
        a,b=f
        if pi[a]+pi[b]+sum(y*cut_value(mask,T,f) for (mask,T),y in zip(cuts,mu))-z[k]>c[a][b]:
            raise BoundRefused("FEASIBILITY")
    L=c[e[0]][e[1]]+sum((2-(v in e))*pi[v] for v in range(n))-sum(z)
    L+=sum(y*((1-len(T) if T else 2)-cut_value(mask,T,e)) for (mask,T),y in zip(cuts,mu))
    return _values(L,U,claimed)


def check_lp(c,e,rung,cuts,pi,mu,z,claimed,tour):
    return _strict(e,*audit_lp(c,e,rung,cuts,pi,mu,z,claimed,tour))


def audit_tree(c,e,p,claimed,tour):
    n=_domain(c,e)
    U=_tour(c,tour,n)
    if not _rational_vector(p,n):
        raise BoundRefused("PENALTIES")
    def w(a,b):
        return c[a][b]+p[a]+p[b]
    vertices=set(range(1,n))
    if e[0]==0:
        A={1}
        cost=w(*e)+min(w(0,v) for v in vertices if v!=e[1])
    else:
        A=set(e)
        cost=w(*e)+sum(sorted(w(0,v) for v in vertices)[:2])
    while A!=vertices:
        x,v=min((w(a,b),b) for a in A for b in vertices-A)
        cost+=x
        A.add(v)
    return _values(cost-2*sum(p),U,claimed)


def check_tree(c,e,p,claimed,tour):
    return _strict(e,*audit_tree(c,e,p,claimed,tour))
