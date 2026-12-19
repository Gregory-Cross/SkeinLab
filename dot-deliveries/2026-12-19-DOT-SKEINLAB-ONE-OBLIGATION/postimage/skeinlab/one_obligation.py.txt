"""Bounded repair proposer. No labels and no import of a checker."""
from itertools import combinations
from .wider_exchange import block_candidate, reach_candidate


def _perm(n):
    if n==0:
        yield ()
        return
    def visit(left,store):
        if not left:
            yield tuple(store)
            return
        a=left[0]
        for b in left[1:]:
            store[a]=b
            store[b]=a
            yield from visit(tuple(i for i in left[1:] if i!=b),store)
    yield from visit(tuple(range(n)),[0]*n)


def _cycle(a,b):
    i=b[a[0]]
    k=2
    while i:
        i=b[a[i]]
        k+=2
    return k==len(a)


def port_plans():
    ans={}
    for n in (6,8):
        M=list(_perm(n))
        old=tuple(i^1 for i in range(n))
        R=tuple(tuple((i,j) for i,j in enumerate(m) if i<j) for m in M)
        O=[(m,sum(1<<i for i,r in enumerate(M) if _cycle(m,r))) for m in M if _cycle(m,old)]
        ans[n]=(R,O)
    return ans


class Finder:
    def __init__(self, c, e, plans):
        self.c=c
        self.e=e
        self.plans=plans
        self.cache={}
        self.calls=0
        u,v=e
        self.g=[set() for _ in c]
        for a,b in combinations(range(len(c)),2):
            if a in e or b in e or c[a][b]+c[u][v]<=max(c[u][a]+c[v][b],c[u][b]+c[v][a]):
                self.g[a].add(b)
                self.g[b].add(a)

    def kernel(self,F):
        self.calls+=1
        if F in self.cache:
            return self.cache[F]
        c=self.c
        city=tuple(i for e in F for i in e)
        deg={i:city.count(i) for i in city}
        if max(deg.values())>2 or (len(deg)<len(c) and min(deg.values())==2):
            self.cache[F]=True
            return True
        fixed=tuple((i,j) for i,j in combinations(range(len(city)),2) if city[i]==city[j])
        R,O=self.plans[len(city)]
        obs=[r for m,r in O if all(m[i]==j for i,j in fixed)]
        if not obs:
            self.cache[F]=True
            return True
        old=sum(c[a][b] for a,b in F)
        cheap=0
        for k,r in enumerate(R):
            if all(city[i]!=city[j] for i,j in r) and sum(c[city[i]][city[j]] for i,j in r)<old:
                cheap|=1<<k
        out=all(r&cheap for r in obs)
        self.cache[F]=out
        return out

    def options(self,F,p):
        for t in sorted(self.g[p]):
            e=(min(p,t),max(p,t))
            if e not in F:
                yield t,tuple(sorted(F+(e,)))

    def repair(self,F):
        if self.kernel(F):
            return -1
        occ=tuple(i for e in F for i in e)
        for p in sorted(set(occ)):
            if occ.count(p)==1 and all(self.kernel(S) for _,S in self.options(F,p)):
                return p
        return None


def propose_b(c,e,plans):
    if len(c)<5:
        return None,"size",0
    old,best,_=block_candidate(c,e)
    if old is not None:
        return None,"baseline",0
    if best[0]>2:
        return None,"over-two-pairs",0
    w=best[2]
    u,v=e
    s=Finder(c,e,plans)
    rows=[]
    for a,b in combinations(sorted(s.g[w]),2):
        if (a,b)==e:
            continue
        old=c[u][v]+c[a][w]+c[w][b]
        if old-c[a][b]>c[u][w]+c[w][v]:
            rows.append((a,b,0,-1))
            continue
        for p,q in ((a,b),(b,a)):
            if p in e:
                continue
            new=min(c[u][w]+c[v][p],c[u][p]+c[v][w])-c[q][w]-c[u][v]
            if all(new<c[p][t]-c[q][t] for t in s.g[p] if t not in (q,w) and {q,t}!=set(e)):
                rows.append((a,b,1,p))
                break
        else:
            F=tuple(sorted((e,(min(a,w),max(a,w)),(min(b,w),max(b,w)))))
            repair=s.repair(F)
            if repair is None:
                return None,f"blocked-pair:{w}:{a}:{b}",s.calls
            rows.append((a,b,2 if repair==-1 else 3,repair))
    return (w,tuple(rows)),"checked-candidate",s.calls


def propose_d(c,e,plans):
    _,path,_=reach_candidate(c,e)
    if path is None:
        return None,"baseline",0
    f=None
    for a,b in zip(path,path[1:]):
        x=(min(a,b),max(a,b))
        gone,_,_=reach_candidate(c,e,x)
        if gone is not None:
            f=x
            break
    if f is None:
        return None,"no-single-mark",0
    s=Finder(c,e,plans)
    root=tuple(sorted((e,f)))
    failed=[]
    for z in f:
        trace=[]
        for t,F in s.options(root,z):
            repair=s.repair(F)
            if repair is None:
                failed.append((z,t))
                break
            trace.append((t,repair))
        else:
            return (f,z,tuple(trace)),"checked-candidate",s.calls
    return None,f"marked-branches:{f}:{tuple(failed)}",s.calls
