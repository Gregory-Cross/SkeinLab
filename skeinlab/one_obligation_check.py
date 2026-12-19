"""Verify bounded universal repairs on a complete symmetric original matrix."""
from fractions import Fraction
from itertools import combinations


class RepairRefused(ValueError):
    """The supplied data did not prove exclusion."""


def _edge(e,n):
    return type(e) is tuple and len(e)==2 and all(type(x) is int for x in e) and 0<=e[0]<e[1]<n


def _domain(c,e):
    if type(c) is not tuple or not 4<=len(c)<=12:
        raise RepairRefused("DOMAIN")
    n=len(c)
    if any(type(r) is not tuple or len(r)!=n for r in c):
        raise RepairRefused("SHAPE")
    if any(type(x) not in (int,Fraction) for r in c for x in r):
        raise RepairRefused("COST")
    if any(c[i][i]!=0 or any(c[i][j]!=c[j][i] for j in range(n)) for i in range(n)):
        raise RepairRefused("SYMMETRY")
    if not _edge(e,n):
        raise RepairRefused("EDGE")
    return n


def _can_pair(c,e,a,b):
    u,v=e
    return a in e or b in e or c[u][v]+c[a][b]<=max(c[u][a]+c[v][b],c[u][b]+c[v][a])


def _pairs(av):
    if not av:
        yield ()
    else:
        a=av[0]
        for i in range(1,len(av)):
            b=av[i]
            for rest in _pairs(av[1:i]+av[i+1:]):
                yield ((a,b),)+rest


def _one_cycle(A,B,m):
    g=[[] for _ in range(m)]
    for a,b in A+B:
        g[a].append(b)
        g[b].append(a)
    reached={0}
    todo=[0]
    while todo:
        for j in g[todo.pop()]:
            if j not in reached:
                reached.add(j)
                todo.append(j)
    return len(reached)==m


def _kernel(c,F):
    # F is constructed from exactly three or four distinct edges by the callers.
    city=tuple(i for uv in F for i in uv)
    n=len(city)
    if any(city.count(i)>2 for i in city):
        return True
    if len(set(city))<len(c) and all(city.count(i)==2 for i in set(city)):
        return True
    old=tuple((i,i+1) for i in range(0,n,2))
    fixed={(i,j) for i,j in combinations(range(n),2) if city[i]==city[j]}
    value=sum(c[a][b] for a,b in F)
    tables=tuple(_pairs(tuple(range(n))))
    cheap=[r for r in tables if all(city[i]!=city[j] for i,j in r)
           and sum(c[city[i]][city[j]] for i,j in r)<value]
    for outside in tables:
        if not fixed.issubset(outside) or not _one_cycle(old,outside,n):
            continue
        if not any(_one_cycle(outside,r,n) for r in cheap):
            return False
    return True


def _reveal(c,e,F,z):
    if not 0<=z<len(c) or sum(z in f for f in F)!=1:
        return False
    for t in range(len(c)):
        if t==z or not _can_pair(c,e,z,t):
            continue
        f=(min(t,z),max(t,z))
        if f not in F and not _kernel(c,tuple(sorted(F+(f,)))):
            return False
    return True


def _or_step(c,e,w,a,b,p):
    u,v=e
    if p not in (a,b) or p in e:
        return False
    q=b if p==a else a
    new=min(c[u][w]+c[v][p],c[u][p]+c[v][w])
    for t in range(len(c)):
        if t in (q,w,p) or (min(q,t),max(q,t))==e or not _can_pair(c,e,p,t):
            continue
        if new+c[q][t]>=c[u][v]+c[q][w]+c[p][t]:
            return False
    return True


def check_b(c,e,w,rows):
    """Verify full B witness; row selectors 0/1/2/3 are single/block/K/reveal."""
    n=_domain(c,e)
    u,v=e
    if n<5 or type(w) is not int or w in e or not 0<=w<n:
        raise RepairRefused("CITY")
    if type(rows) is not tuple or any(type(r) is not tuple or len(r)!=4 or any(type(x) is not int for x in r) for r in rows):
        raise RepairRefused("ROWS")
    pts=[x for x in range(n) if x!=w and _can_pair(c,e,w,x)]
    expected=tuple((a,b) for a,b in combinations(pts,2) if (a,b)!=e)
    if tuple((a,b) for a,b,_,_ in rows)!=expected:
        raise RepairRefused("COVERAGE")
    if sum(mode in (2,3) for _,_,mode,_ in rows)>2:
        raise RepairRefused("BUDGET")
    for a,b,mode,p in rows:
        if mode not in (0,1,2,3) or (mode in (0,2) and p!=-1):
            raise RepairRefused("ACTION")
        if mode==0:
            if c[a][b]+c[u][w]+c[w][v]>=c[u][v]+c[a][w]+c[w][b]:
                raise RepairRefused("SINGLE")
        elif mode==1:
            if not _or_step(c,e,w,a,b,p):
                raise RepairRefused("BLOCK")
        else:
            F=tuple(sorted((e,(min(a,w),max(a,w)),(min(b,w),max(b,w)))))
            if mode==2 and not _kernel(c,F):
                raise RepairRefused("KERNEL")
            if mode==3 and not _reveal(c,e,F,p):
                raise RepairRefused("REVEAL")
    return e


def _has_path(c,e,omit):
    W=tuple(v for v in range(len(c)) if v not in e)
    m=len(W)
    full=(1<<m)-1
    adj=[sum(1<<j for j,b in enumerate(W) if i!=j and (min(a,b),max(a,b))!=omit
             and _can_pair(c,e,a,b)) for i,a in enumerate(W)]
    end=[0]*(full+1)
    for i in range(m):
        end[1<<i]=1<<i
    for mask in range(1,full):
        live=end[mask]
        while live:
            bit=live & -live
            live-=bit
            opts=adj[bit.bit_length()-1] & (full^mask)
            while opts:
                nxt=opts & -opts
                opts-=nxt
                end[mask|nxt]|=nxt
    return bool(end[full])


def check_d(c,e,f,z,steps):
    """Verify a marked triple-leaf omission and the exact remaining graph."""
    n=_domain(c,e)
    if not _edge(f,n) or set(e)&set(f) or not _can_pair(c,e,*f):
        raise RepairRefused("MARK")
    if type(z) is not int or z not in f:
        raise RepairRefused("DIRECTION")
    if type(steps) is not tuple or any(type(r) is not tuple or len(r)!=2 or any(type(x) is not int for x in r) for r in steps):
        raise RepairRefused("D_ROWS")
    expected=tuple(x for x in range(n) if x not in f and _can_pair(c,e,z,x))
    if tuple(x for x,_ in steps)!=expected:
        raise RepairRefused("D_COVERAGE")
    for x,more in steps:
        F=tuple(sorted((e,f,(min(z,x),max(z,x)))))
        if more==-1:
            if not _kernel(c,F):
                raise RepairRefused("TRIPLES")
        elif not _reveal(c,e,F,more):
            raise RepairRefused("D_REVEAL")
    if _has_path(c,e,f):
        raise RepairRefused("PATH")
    return e
