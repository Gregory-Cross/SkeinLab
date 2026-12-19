"""Exact fraction-free proposer for bounded forced-edge relaxations."""
from fractions import Fraction
from itertools import combinations


def _exact(v,d):
    q,r=divmod(v,d)
    if r:
        raise ArithmeticError("nonintegral determinant update")
    return q


def _replace(row,key,val):
    if val:
        row[key]=val
    else:
        row.pop(key,None)


def _changed(row,pivot,entry,p,den,leave,enter):
    if not entry and p==den:
        return row
    if p==den and entry%den==0:
        a=row.copy()
        a.pop(enter,None)
        r=entry//den
        if r:
            for v,t in pivot.items():
                if v!=enter:
                    _replace(a,v,a.get(v,0)-r*t)
    else:
        a={}
        for v in row.keys()|pivot.keys():
            if v!=enter:
                x=_exact(p*row.get(v,0)-entry*pivot.get(v,0),den)
                if x:
                    a[v]=x
    _replace(a,leave,-entry)
    return a


class Basis:
    """Feasible dual dictionary with common positive integer denominator."""
    def __init__(self,rows,b,basic,cols):
        self.rows=rows
        self.b=b
        self.basic=basic
        self.cols=cols
        self.den=1
        self.obj={}
        self.value=0
        self.work=0

    def fork(self):
        q=Basis(self.rows[:],self.b[:],self.basic[:],set(self.cols))
        q.den=self.den
        q.obj=self.obj
        q.value=self.value
        return q

    def reprice(self,cost):
        d=self.den
        rr={j:d*cost.get(j,0) for j in self.cols if cost.get(j,0)}
        self.value=0
        for i,z in enumerate(self.basic):
            v=cost.get(z,0)
            if v:
                self.value+=v*self.b[i]
                for j,k in self.rows[i].items():
                    _replace(rr,j,rr.get(j,0)-v*k)
        self.obj=rr

    def append(self,new,coeffs,weight):
        pos={v:i for i,v in enumerate(self.basic)}
        cols=[(v,k) for v,k in coeffs if v not in pos]
        d=self.den
        rr=[sum(k*r.get(v,0) for v,k in cols) for r in self.rows]
        for v,k in coeffs:
            if v in pos:
                rr[pos[v]]+=d*k
        for i,v in enumerate(rr):
            if v:
                q=self.rows[i].copy()
                q[new]=v
                self.rows[i]=q
        self.obj=self.obj.copy()
        _replace(self.obj,new,d*weight+sum(k*self.obj.get(v,0) for v,k in cols))
        self.cols.add(new)

    def solve(self,cap):
        while True:
            enter=min((j for j,v in self.obj.items() if v>0),default=None)
            if enter is None:
                return True
            if self.work>=cap:
                return False
            best=None
            for i,r in enumerate(self.rows):
                k=r.get(enter,0)
                if k<=0:
                    continue
                if best is None:
                    best=i
                else:
                    h=self.rows[best][enter]
                    a,b=self.b[i]*h,self.b[best]*k
                    if a<b or (a==b and self.basic[i]<self.basic[best]):
                        best=i
            if best is None:
                raise ArithmeticError("unbounded dual")
            self.pivot(best,enter)

    def pivot(self,i,j):
        oldd=self.den
        row=self.rows[i]
        b=self.b[i]
        p=row[j]
        leave=self.basic[i]
        old=self.obj.get(j,0)
        self.obj=_changed(self.obj,row,old,p,oldd,leave,j)
        self.value=_exact(p*self.value+old*b,oldd)
        for k,r in enumerate(self.rows):
            if k==i:
                continue
            a=r.get(j,0)
            self.rows[k]=_changed(r,row,a,p,oldd,leave,j)
            if a or p!=oldd:
                self.b[k]=_exact(p*self.b[k]-a*b,oldd)
        rr=row.copy()
        rr.pop(j)
        rr[leave]=oldd
        self.rows[i]=rr
        self.den=p
        self.basic[i]=j
        self.cols.remove(j)
        self.cols.add(leave)
        self.work+=1

    def numerator(self,j):
        return self.b[self.basic.index(j)] if j in self.basic else 0


def coeff(row,f):
    mask,T=row
    i,j=f
    return ((-1 if f in T else 1) if ((mask>>i)^(mask>>j))&1 else 0)


def rhs(row):
    return 1-len(row[1]) if row[1] else 2


def _gcd(a,b):
    while b:
        a,b=b,a%b
    return a


class Instance:
    def __init__(self,c):
        self.c=c
        self.n=n=len(c)
        self.E=E=tuple(combinations(range(n),2))
        self.m=len(E)
        self.base=2*n+self.m
        self.index={e:i for i,e in enumerate(E)}
        self.full=(1<<n)-1
        self.handles=tuple(sorted({self.canon(sum(1<<x for x in s)) for s in combinations(range(n),3)}))
        C=[Fraction(c[a][b]) for a,b in E]
        L=1
        for v in C:
            L=L*v.denominator//_gcd(L,v.denominator)
        self.scale=L
        ints=[int(v*L) for v in C]
        self.shift=max(0,-min(ints))
        self.costs=[v+self.shift for v in ints]

    def canon(self,s):
        return min(s,self.full^s)

    def root(self):
        n=self.n
        m=self.m
        rows=[{a:1,b:1,n+a:-1,n+b:-1,2*n+i:-1} for i,(a,b) in enumerate(self.E)]
        bs=Basis(rows,self.costs[:],list(range(self.base,self.base+m)),set(range(self.base)))
        return Model(self,bs,[],None)


class Model:
    def __init__(self,inst,basis,cuts,force):
        self.I=inst
        self.B=basis
        self.cuts=cuts
        self.force=force
        self.reprice()

    def reprice(self):
        I=self.I
        n=I.n
        e=() if self.force is None else self.force
        cost={v:2-(v in e) for v in range(n)}
        cost.update({n+v:-cost[v] for v in range(n)})
        cost.update({2*n+j:0 if f==e else -1 for j,f in enumerate(I.E)})
        for k,row in enumerate(self.cuts):
            cost[I.base+I.m+k]=rhs(row)-(coeff(row,e) if e else 0)
        self.B.reprice(cost)

    def fork(self,force):
        s=Model(self.I,self.B.fork(),self.cuts[:],force)
        return s

    def add(self,row):
        if row in self.cuts:
            raise ArithmeticError("repeated violated row")
        I=self.I
        R=[]
        for j,f in enumerate(I.E):
            a=coeff(row,f)
            if a:
                R.append((I.base+j,a))
        self.B.append(I.base+I.m+len(self.cuts),R,rhs(row)-(coeff(row,self.force) if self.force else 0))
        self.cuts.append(row)

    def primal(self):
        I=self.I
        B=self.B
        D=B.den
        x=tuple(D if e==self.force else -B.obj.get(I.base+j,0) for j,e in enumerate(I.E))
        g=[0]*I.n
        for (a,b),v in zip(I.E,x):
            if not 0<=v<=D:
                raise ArithmeticError("primal box")
            g[a]+=v
            g[b]+=v
        if any(t!=2*D for t in g):
            raise ArithmeticError("primal degrees")
        if any(sum(v*coeff(r,e) for e,v in zip(I.E,x))<rhs(r)*D for r in self.cuts):
            raise ArithmeticError("primal cut")
        return x

    def values(self):
        I=self.I
        B=self.B
        n=I.n
        d=B.den*I.scale
        pi=tuple(Fraction(B.numerator(i)-B.numerator(n+i),d)-Fraction(I.shift,2*I.scale) for i in range(n))
        y=tuple((r,Fraction(B.numerator(I.base+I.m+i),d)) for i,r in enumerate(self.cuts))
        # Omit zero rows from the serialized cut proof, but not from separation/primal tests.
        y=tuple(sorted((r,v) for r,v in y if v))
        cuts=tuple(r for r,v in y)
        mu=tuple(v for r,v in y)
        e=self.force
        c=I.c
        rem=tuple(f for f in I.E if f!=e)
        z=tuple(max(0,pi[a]+pi[b]+sum(v*coeff(r,(a,b)) for r,v in y)-c[a][b]) for a,b in rem)
        L=(c[e[0]][e[1]] if e else 0)+sum((2-(i in (e or ())))*v for i,v in enumerate(pi))-sum(z)
        L+=sum(v*(rhs(r)-(coeff(r,e) if e else 0)) for r,v in y)
        return cuts,pi,mu,z,L

    def require_opt(self):
        D=self.B.den
        I=self.I
        x=self.primal()
        v=sum(Fraction(k,D)*I.c[a][b] for (a,b),k in zip(I.E,x))
        if v!=self.values()[-1]:
            raise ArithmeticError("primal-dual unequal")
        return x


def mincut(I,x):
    w=[[0]*I.n for _ in range(I.n)]
    for (i,j),v in zip(I.E,x):
        w[i][j]=w[j][i]=v
    live=list(range(I.n))
    groups=[1<<i for i in live]
    best=None
    while len(live)>1:
        rem=set(live)
        weights=[0]*I.n
        p=None
        while rem:
            v=max(rem,key=lambda a:(weights[a],-a))
            rem.remove(v)
            if not rem:
                pair=(weights[v],I.canon(groups[v]))
                if best is None or pair<best:
                    best=pair
                for a in live:
                    if a not in (p,v):
                        w[p][a]+=w[v][a]
                        w[a][p]=w[p][a]
                groups[p]|=groups[v]
                live.remove(v)
            else:
                for a in rem:
                    weights[a]+=w[v][a]
                p=v
    return best


def parity(I,x,D,rows):
    if all(v in (0,D) for v in x):
        return None
    handles=sorted(set(I.handles)|{m for m,T in rows if not T})
    best=None
    for m in handles:
        cross=[(v,f) for v,f in zip(x,I.E) if coeff((m,()),f)]
        score=sum(min(v,D-v) for v,f in cross)
        if score>=D:
            continue
        tooth={f for v,f in cross if 2*v>D}
        if len(tooth)%2==0:
            penalty,f=min((abs(D-2*v),f) for v,f in cross)
            score+=penalty
            tooth.symmetric_difference_update((f,))
        if score<D:
            z=(score,m,tuple(sorted(tooth)))
            if best is None or z<best:
                best=z
    return None if best is None else best[1:]


def close(model,odd,pcap,scap,ocap):
    """Return status, exact pivot counters, and added cut counts for this rung."""
    model.B.work=0
    cuts=odds=0
    while model.B.solve(pcap):
        x=model.require_opt()
        D=model.B.den
        v,S=mincut(model.I,x)
        if v<2*D:
            if cuts==scap:
                return "subtour-cap",model.B.work,cuts,odds
            model.add((S,()))
            cuts+=1
            continue
        q=parity(model.I,x,D,model.cuts) if odd else None
        if q is None:
            return "optimal",model.B.work,cuts,odds
        if odds==ocap:
            return "parity-cap",model.B.work,cuts,odds
        model.add(q)
        odds+=1
    return "pivot-cap",model.B.work,cuts,odds


def tree_bound(c,e,p):
    n=len(c)
    weights={(a,b):c[a][b]+p[a]+p[b] for a,b in combinations(range(n),2)}
    roots=[(v,(0,v)) for v in range(1,n)]
    if e[0]==0:
        L=weights[e]+min(weights[f] for v,f in roots if f!=e)
    else:
        L=sum(sorted(weights[f] for _,f in roots)[:2])
    parent=list(range(n))
    def find(x):
        while parent[x]!=x:
            x=parent[x]
        return x
    if e[0]!=0:
        parent[e[0]]=e[1]
        L+=weights[e]
    for f in sorted((f for f in weights if f[0]),key=lambda f:(weights[f],f)):
        a,b=map(find,f)
        if a!=b:
            parent[a]=b
            L+=weights[f]
    return L-2*sum(p)
