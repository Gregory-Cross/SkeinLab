"""Unified certificate dispatch: the scope is the exact original cost matrix."""
from fractions import Fraction
from itertools import combinations
from .exchange_check import check_exclusion
from .wider_exchange_check import check_block,check_path
from .one_obligation_check import check_b,check_d
from .forced_bounds_check import cut_value,check_lp,check_tree


class PipelineRefused(ValueError):
    """This object does not certify the requested original edge exclusion."""


def _number(x):
    return type(x) in (int,Fraction)


def _edge(e,n):
    return type(e) is tuple and len(e)==2 and all(type(i) is int for i in e) and 0<=e[0]<e[1]<n


def _domain(c,e):
    n=len(c)
    if (type(c) is not tuple or not 4<=n<=12 or not _edge(e,n) or
        any(type(r) is not tuple or len(r)!=n for r in c) or
        any(not _number(z) for r in c for z in r) or
        any(c[i][i]!=0 or any(c[i][j]!=c[j][i] for j in range(i)) for i in range(n))):
        raise PipelineRefused("DOMAIN")
    return n


def matrix_id(c):
    s="TSP-SYM-v1\n"+"\n".join(",".join(str(Fraction(x)) for x in r) for r in c)
    return s


def forced_min(c,e):
    """Independent exact continuation proof, only for the scoped diagnostic."""
    n=_domain(c,e)
    s,v=e
    full=(1<<n)-1
    memo={}
    def extend(a,left):
        if not left:
            return c[a][s]
        key=(a,left)
        if key not in memo:
            memo[key]=min(c[a][b]+extend(b,left^(1<<b)) for b in range(n) if left&(1<<b))
        return memo[key]
    return c[s][v]+extend(v,full^(1<<s)^(1<<v))


def priced(c,t):
    n=len(c)
    if type(t) is not tuple or len(t)!=n or any(type(i) is not int for i in t) or tuple(sorted(t))!=tuple(range(n)):
        raise PipelineRefused("TOUR_DATA")
    return sum(c[a][b] for a,b in zip(t,t[1:]+t[:1]))


def verify(c,e,certificate):
    """Return e only on a checked exact original-cost certificate."""
    if type(certificate) is not tuple or len(certificate)!=5:
        raise PipelineRefused("ENVELOPE")
    version,key,target,tag,p=certificate
    if type(version) is not int or version!=1 or type(key) is not str:
        raise PipelineRefused("VERSION")
    if target!=e or type(target) is not tuple or not _edge(target,len(c)):
        raise PipelineRefused("TARGET")
    _domain(c,e)
    if key!=matrix_id(c):
        raise PipelineRefused("MATRIX_BIND")
    arity={"L":6,"T":3,"X":2,"B":2,"Q":2,"RB":2,"RD":3,"F":2}
    if type(tag) is not str or tag not in arity or type(p) is not tuple or len(p)!=arity[tag]:
        raise PipelineRefused("PAYLOAD")
    try:
        if tag=="L":
            rung,rows,pi,mu,L,t=p
            if (type(rows) is not tuple or type(pi) is not tuple or type(mu) is not tuple
                    or len(pi)!=len(c) or len(rows)!=len(mu)):
                raise PipelineRefused("LP_SHAPE")
            za=[]
            for a,b in combinations(range(len(c)),2):
                if (a,b)==e:
                    continue
                val=pi[a]+pi[b]-c[a][b]+sum(y*cut_value(mask,teeth,(a,b)) for (mask,teeth),y in zip(rows,mu))
                za.append(max(0,val))
            return check_lp(c,e,rung,rows,pi,mu,tuple(za),L,t)
        if tag=="T":
            return check_tree(c,e,*p)
        if tag=="X":
            return check_exclusion(c,e,*p)
        if tag=="B":
            return check_block(c,e,*p)
        if tag=="Q":
            return check_path(c,e,*p)
        if tag=="RB":
            return check_b(c,e,*p)
        if tag=="RD":
            return check_d(c,e,*p)
        L,t=p
        U=priced(c,t)
        if not _number(L) or forced_min(c,e)!=L:
            raise PipelineRefused("FORCED_VALUE")
        if L<=U:
            raise PipelineRefused("FORCED_TIE")
        return e
    except (TypeError,IndexError,KeyError,AttributeError) as exc:
        raise PipelineRefused("MALFORMED_PROOF") from exc
