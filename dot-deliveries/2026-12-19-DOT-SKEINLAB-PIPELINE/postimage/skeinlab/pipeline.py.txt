"""Label-blind original-cost tour search and certificate-proposal pipeline."""
from fractions import Fraction
from itertools import combinations
import time
from .forced_bounds import Basis,Instance,close,coeff,rhs,tree_bound
from .forced_bounds_check import audit_tree
from .exchange import propose_exclusion
from .wider_exchange import block_candidate,path_candidate,reach_candidate
from .one_obligation import port_plans,propose_b,propose_d
from .pipeline_check import matrix_id,priced,verify


def ring(t):
    i=t.index(0)
    t=t[i:]+t[:i]
    return min(t,(0,)+t[:0:-1])


def _cost(c,t):
    return sum(c[a][b] for a,b in zip(t,t[1:]+t[:1]))


def starts(c):
    n=len(c)
    R=set(range(n))
    out=set()
    for a in range(n):
        seq=[a]
        avail=R-{a}
        while avail:
            v=min(avail,key=lambda v:(c[seq[-1]][v],v))
            avail.remove(v)
            seq.append(v)
        out.add(ring(tuple(seq)))
    return sorted(out,key=lambda t:(_cost(c,t),t))


def local(c,seed):
    n=len(c)
    work=0
    t=seed
    for _ in range(12):
        best=(_cost(c,t),t)
        old=best[0]
        for i in range(1,n-1):
            for j in range(i+2,n+1):
                q=ring(t[:i]+t[i:j][::-1]+t[j:])
                cand=(_cost(c,q),q)
                best=min(best,cand)
                work+=1
        for k in (1,2):
            for i in range(1,n-k+1):
                base=t[:i]+t[i+k:]
                for j in range(1,len(base)+1):
                    if j==i:
                        continue
                    q=ring(base[:j]+t[i:i+k]+base[j:])
                    best=min(best,(_cost(c,q),q))
                    work+=1
        if best[0]>=old:
            break
        t=best[1]
    return t,work


def improve(c,seed):
    """Budgeted minimization, not a relied-upon proof of optimum."""
    n=len(c)
    order=[sorted(range(n),key=lambda j:(c[i][j],j)) for i in range(n)]
    mst={0:0}
    memo={}
    visits=0
    best=seed
    U=_cost(c,seed)
    stopped=False
    def vertices(mask):
        return tuple(i for i in range(n) if mask>>i&1)
    def lower_mst(mask,W):
        if mask not in mst:
            seen={W[0]}
            weight=0
            while len(seen)<len(W):
                x,j=min((c[i][j],j) for i in seen for j in W if j not in seen)
                weight+=x
                seen.add(j)
            mst[mask]=weight
        return mst[mask]
    def walk(prefix,mask,g):
        nonlocal visits,best,U,stopped
        if visits>=25000:
            stopped=True
            return
        visits+=1
        a=prefix[-1]
        if not mask:
            value=g+c[a][0]
            if value<U:
                best=ring(prefix)
                U=value
            return
        key=(a,mask)
        if key in memo and memo[key]<=g:
            return
        memo[key]=g
        W=vertices(mask)
        bound=g+lower_mst(mask,W)+min(c[a][x] for x in W)+min(c[x][0] for x in W)
        if bound>=U:
            return
        for j in order[a]:
            if mask>>j&1:
                walk(prefix+(j,),mask^(1<<j),g+c[a][j])
                if stopped:
                    return
    walk((0,),(1<<n)-2,0)
    return best,visits,stopped


def root_solution(c):
    I=Instance(c)
    root=I.root()
    if not root.B.solve(384):
        raise ArithmeticError("root cap")
    root.require_opt()
    return I,root


def seed_cuts(I,stored):
    return tuple(sorted({(I.canon(mask),()) for mask,_ in stored}))


def weighted_tree(c,e,p):
    """Producer version returns the minimum forced set as well as its value."""
    n=len(c); E=tuple(combinations(range(n),2))
    w={f:c[f[0]][f[1]]+p[f[0]]+p[f[1]] for f in E}
    root=sorted((f for f in E if f[0]==0),key=lambda f:(w[f],f))
    T=[]
    labels=list(range(n))
    if e[0]==0:
        T.extend((e,next(f for f in root if f!=e)))
    else:
        T.extend((*root[:2],e))
        labels[e[0]]=e[1]
    for a,b in sorted((f for f in E if f[0]!=0),key=lambda f:(w[f],f)):
        x,y=labels[a],labels[b]
        if x!=y:
            T.append((a,b))
            labels=[y if z==x else z for z in labels]
    v=sum(w[f] for f in T)-2*sum(p)
    return v,tuple(sorted(T))


def optimal_tree_penalties(n,cuts,pi,mu):
    full=(1<<n)-1
    W=tuple((full^m if m&1 else m,y) for (m,T),y in zip(cuts,mu))
    if any(T for m,T in cuts):
        raise ValueError("subtour rows only")
    return tuple(-pi[i]-sum(y for m,y in W if m>>i&1) for i in range(n))


def cold_hk(c,e):
    n=len(c)
    base,T=weighted_tree(c,e,(0,)*n)
    ordered=e+tuple(i for i in range(n) if i not in e)
    anchor=tuple(sorted(tuple(sorted((a,b))) for a,b in zip(ordered,ordered[1:]+ordered[:1])))
    seen=[T] if anchor==T else [T,anchor]
    best=base
    bestp=(0,)*n
    piv=0
    vset=tuple(range(2,n))
    m=len(vset)
    for r in range(64):
        A=[]; b=[]
        for S in seen:
            deg=[0]*n
            for i,j in S:
                deg[i]+=1
                deg[j]+=1
            row={0:1}
            for k,v in enumerate(vset,1):
                if deg[v]!=2:
                    row[k]=2-deg[v]
                    row[k+m]=deg[v]-2
            A.append(row)
            b.append(sum(c[i][j] for i,j in S)-base)
        d=1+2*m
        B=Basis(A,b,list(range(d,d+len(A))),set(range(d)))
        B.reprice({0:1})
        if not B.solve(384):
            return "pivot-cap",best,bestp,r+1,piv+B.work
        piv+=B.work
        p=(0,0)+tuple(Fraction(B.numerator(k)-B.numerator(k+m),B.den) for k in range(1,m+1))
        val,W=weighted_tree(c,e,p)
        master=base+Fraction(B.value,B.den)
        if val>master:
            raise ArithmeticError("master inconsistency")
        if val>best:
            best,bestp=val,p
        if val==master:
            return "optimal",val,p,r+1,piv
        if W in seen:
            raise ArithmeticError("repeated tree")
        seen.append(W)
    return "tree-cap",best,bestp,64,piv


def _lp_value(c,e,r,pi,mu):
    L=c[e[0]][e[1]]+sum((2-(i in e))*v for i,v in enumerate(pi))
    L+=sum(y*(rhs(a)-coeff(a,e)) for a,y in zip(r,mu))
    for a,b in combinations(range(len(c)),2):
        if (a,b)!=e:
            L+=min(0,c[a][b]-pi[a]-pi[b]-sum(y*coeff(z,(a,b)) for z,y in zip(r,mu)))
    return L


def run(c,pi,stored,p,plans):
    n=len(c)
    E=tuple(combinations(range(n),2))
    digest=matrix_id(c)
    times={}
    counts={}
    proof={}
    status={}
    ts=time.perf_counter_ns()
    choices=starts(c)
    tour0=choices[0]
    U=_cost(c,tour0)
    times["nn"]=time.perf_counter_ns()-ts
    mu=tuple(y for m,y in stored)
    rows=tuple((m,()) for m,y in stored)
    T0={}
    L0={}
    def issue(e,stage,tag,payload):
        z=(1,digest,e,tag,payload)
        if verify(c,e,z)!=e or e in proof:
            raise ArithmeticError("checker failed or duplicate")
        proof[e]=(stage,z)
    ts=time.perf_counter_ns()
    for e in E:
        L=_lp_value(c,e,rows,pi,mu)
        L0[e]=L
        if L>U:
            issue(e,"cheap-lp","L",(1,rows,pi,mu,L,tour0))
        else:
            T=tree_bound(c,e,p)
            T0[e]=T
            if T>U:
                issue(e,"cheap-tree","T",(p,T,tour0))
    times["cheap"]=time.perf_counter_ns()-ts
    ts=time.perf_counter_ns()
    loc=[]
    moves=0
    for t in choices[:3]:
        r,nm=local(c,t)
        loc.append(r)
        moves+=nm
    tour1=min(loc,key=lambda x:(_cost(c,x),x))
    times["local"]=time.perf_counter_ns()-ts
    ts=time.perf_counter_ns()
    tour,nodes,capped=improve(c,tour1)
    U=priced(c,tour)
    times["bnb"]=time.perf_counter_ns()-ts
    ts=time.perf_counter_ns()
    for e in E:
        if e in proof:
            continue
        if L0[e]>U:
            issue(e,"rerun-lp","L",(1,rows,pi,mu,L0[e],tour))
        elif T0[e]>U:
            issue(e,"rerun-tree","T",(p,T0[e],tour))
    times["reprice"]=time.perf_counter_ns()-ts
    I=root=None
    for e in E:
        if e in proof:
            continue
        ts=time.perf_counter_ns()
        if I is None:
            I,root=root_solution(c)
        M=root.fork(e)
        ok=M.B.solve(384)
        if ok:
            M.require_opt()
        r,a,y,z,L=M.values()
        G=L
        status["G_cap"]=status.get("G_cap",0)+(not ok)
        if L>U:
            issue(e,"G","L",(0,r,a,y,L,tour))
        times["G"]=times.get("G",0)+time.perf_counter_ns()-ts
        if e in proof:
            continue
        ts=time.perf_counter_ns()
        for r0 in seed_cuts(I,stored):
            M.add(r0)
        st,*_=close(M,False,384,28,0)
        r,a,y,z,L=M.values()
        S=L
        status["S_cap"]=status.get("S_cap",0)+(st!="optimal")
        times["S"]=times.get("S",0)+time.perf_counter_ns()-ts
        if st=="optimal":
            ts=time.perf_counter_ns()
            hp=optimal_tree_penalties(n,r,a,y)
            assert audit_tree(c,e,hp,L,tour)==(L,U)
            status["H_equal"]=status.get("H_equal",0)+1
            if L>U:
                issue(e,"S/H-opt","T",(hp,L,tour))
            times["H_extract_check"]=times.get("H_extract_check",0)+time.perf_counter_ns()-ts
        elif L>U:
            issue(e,"S-bound","L",(1,r,a,y,L,tour))
        if e in proof:
            continue
        ts=time.perf_counter_ns()
        st,*_=close(M,True,384,28,16)
        r,a,y,z,L=M.values()
        status["P_cap"]=status.get("P_cap",0)+(st!="optimal")
        if L>U:
            issue(e,"P","L",(2,r,a,y,L,tour))
        times["P"]=times.get("P",0)+time.perf_counter_ns()-ts
        if e not in proof:
            status[e]=(str(G),str(S),str(L),st)
    ts=time.perf_counter_ns()
    for e in E:
        if e in proof:
            continue
        X=propose_exclusion(c,e)
        if X:
            issue(e,"0012","X",X)
            continue
        B=block_candidate(c,e)[0]
        if B:
            issue(e,"0013-block","B",B)
            continue
        D=path_candidate(c,e)[0]
        if not D:
            D=reach_candidate(c,e)[0]
        if D:
            issue(e,"0013-path","Q",D)
            continue
        b=propose_b(c,e,plans)[0]
        if b:
            issue(e,"0014-B","RB",b)
            continue
        d=propose_d(c,e,plans)[0]
        if d:
            issue(e,"0014-D","RD",d)
    times["exchange"]=time.perf_counter_ns()-ts
    for stage,z in proof.values():
        counts[stage]=counts.get(stage,0)+1
    diag=tuple((e,*status[e]) for e in E if e not in proof)
    stats={k:v for k,v in status.items() if type(k) is str}
    ring_prices=tuple(str(priced(c,t)) for t in (tour0,tour1,tour))
    return digest,(tour0,tour1,tour),ring_prices,counts,times,(moves,nodes,capped),tuple(proof.values()),diag,stats


def timing_control(c,stored,tour):
    e=(0,1)
    s=time.perf_counter_ns()
    state,val,p,rows,piv=cold_hk(c,e)
    assert audit_tree(c,e,p,val,tour)[0]==val
    cold=time.perf_counter_ns()-s
    s=time.perf_counter_ns()
    I,root=root_solution(c)
    M=root.fork(e)
    for r in seed_cuts(I,stored):
        M.add(r)
    st,it,a,b=close(M,False,384,28,0)
    r,pi,mu,z,L=M.values()
    s_ns=time.perf_counter_ns()-s
    x=time.perf_counter_ns()
    opt=optimal_tree_penalties(len(c),r,pi,mu)
    assert audit_tree(c,e,opt,L,tour)[0]==L
    extract=time.perf_counter_ns()-x
    if state=="optimal" and st=="optimal":
        assert val==L
    return state,str(val),cold,rows,piv,st,str(L),s_ns,extract
