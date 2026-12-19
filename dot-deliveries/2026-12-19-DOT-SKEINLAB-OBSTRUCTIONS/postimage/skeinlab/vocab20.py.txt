"""Card 0020 exact finite vocabulary, with no dependence on TSP labels."""
from fractions import Fraction
from itertools import combinations


V0_NAMES = (
    "n", "edge_cost", "global_total_cost", "global_mean_cost",
    "endpoint_ones_min", "endpoint_ones_max",
    "cost_rank_strict_min", "cost_rank_strict_max",
    "cost_rank_weak_min", "cost_rank_weak_max",
    "knn1_union", "knn1_mutual", "knn2_union", "knn2_mutual",
    "knn3_union", "knn3_mutual", "knn4_union", "knn4_mutual",
    "lp_degree_price_u", "lp_degree_price_v", "lp_value", "lp_edge_reduced_cost",
    "root0_min_1tree", "root0_forced_1tree", "root0_alpha",
)
V1_EXTRA = (
    "gabriel_edge", "gabriel_degree_min", "gabriel_degree_max", "gabriel_common",
    "rng_edge", "rng_degree_min", "rng_degree_max", "rng_common",
    "lex_mst_edge", "mst_path_cost", "mst_path_hops", "mst_path_bottleneck",
    "mst_path_strict_min", "mst_path_strict_max", "mst_path_weak_min", "mst_path_weak_max",
    "ultra_strict_min", "ultra_strict_max", "ultra_weak_min", "ultra_weak_max",
    "kalmanson_fixed_order_linf", "supnick_fixed_order_linf", "demidenko_fixed_order_linf",
)
V1_NAMES = V0_NAMES + V1_EXTRA


def _validate(c):
    if type(c) is not tuple or len(c) < 4:
        raise ValueError("MATRIX")
    n = len(c)
    if any(type(row) is not tuple or len(row) != n for row in c):
        raise ValueError("MATRIX")
    for u in range(n):
        for v in range(n):
            d = c[u][v]
            if type(d) not in (int, Fraction):
                raise ValueError("COST_TYPE")
            if u == v:
                if d != 0:
                    raise ValueError("DIAGONAL")
            elif d not in (1, 2) or d != c[v][u]:
                raise ValueError("PALETTE_OR_SYMMETRY")
    return n


def _edge_valid(e, n):
    if (type(e) is not tuple or len(e) != 2 or type(e[0]) is not int
            or type(e[1]) is not int or not 0 <= e[0] < e[1] < n):
        raise ValueError("EDGE")


def _tree(c, vertices):
    head = {v: v for v in vertices}
    adj = [[] for _ in c]
    chosen = set()
    total = 0
    def leader(u):
        while head[u] != u:
            u = head[u]
        return u
    for w, u, v in sorted((c[u][v], u, v) for u, v in combinations(vertices, 2)):
        a, b = leader(u), leader(v)
        if a != b:
            head[a] = b
            adj[u].append((v, w))
            adj[v].append((u, w))
            chosen.add((u, v))
            total += w
            if len(chosen) == len(vertices)-1:
                break
    return total, adj, chosen


def _tree_paths(adj, vertices, component):
    n = len(adj)
    D = [[0] * n for _ in range(n)]
    H = [[0] * n for _ in range(n)]
    M = [[0] * n for _ in range(n)]
    for a in vertices:
        pending = [(a, a, 0, 0, 0)]
        while pending:
            v, prev, d, h, m = pending.pop()
            D[a][v], H[a][v], M[a][v] = d, h, m
            for w, z in adj[v]:
                if w != prev:
                    pending.append((w, v, d+z, h+1, max(m,z)))
        if sum(H[a][v] > 0 for v in vertices) != component-1:
            raise ValueError("TREE_DOMAIN")
    return D, H, M


def _row_ranks(d, u, v):
    t = d[u][v]
    return (sum(d[u][j] < t for j in range(len(d)) if j != u),
            sum(d[u][j] <= t for j in range(len(d)) if j != u))


def _undirected_ranks(d, a, b):
    p, q = _row_ranks(d, a, b)
    r, s = _row_ranks(d, b, a)
    return (min(p,r), max(p,r), min(q,s), max(q,s))


def _near(c):
    n = len(c)
    G, R = [set() for _ in range(n)], [set() for _ in range(n)]
    for a,b in combinations(range(n),2):
        e = c[a][b]
        if all(c[a][j]**2 + c[b][j]**2 >= e**2
               for j in range(n) if j != a and j != b):
            G[a].add(b)
            G[b].add(a)
        if all(max(c[a][j],c[b][j]) >= e
               for j in range(n) if j != a and j != b):
            R[a].add(b)
            R[b].add(a)
    return G, R


def _prox_profile(G, a, b):
    v, w = len(G[a]), len(G[b])
    return int(b in G[a]), min(v,w), max(v,w), len(G[a]&G[b])


def _ineq(n, kind, index):
    for i,j,k,l in combinations(range(n),4):
        a = (index[i,j],index[k,l])
        b = (index[i,k],index[j,l])
        q = (index[i,l],index[j,k])
        if kind == "supnick":
            if k == j+1:
                yield a,b
                yield b,q
        else:
            yield a,b
            if kind == "kalmanson":
                yield q,b


def _opt_h(rows, rhs, width):
    """Exact feasible-origin simplex, with checked primal/dual return."""
    sl = len(rows)
    p = width + sl
    tab = [row[:] + [int(i == j) for j in range(sl)] + [rhs[i]]
           for i,row in enumerate(rows)]
    obj = [0] * (p+1)
    h = width-1
    obj[h] = -1
    bas = list(range(width,p))
    den = 1
    for _ in range(10000):
        s = next((j for j in range(p) if obj[j] < 0), None)
        if s is None:
            break
        poss = [i for i in range(sl) if tab[i][s] > 0]
        if not poss:
            raise ArithmeticError("CONE_LP_UNBOUNDED")
        r = min(poss,key=lambda j:(Fraction(tab[j][-1],tab[j][s]),bas[j]))
        row = tab[r]
        a = row[s]
        for i,t in enumerate(tab):
            if i == r:
                continue
            k = t[s]
            if k:
                tab[i] = [(a*x-k*y)//den for x,y in zip(t,row)]
            elif a != den:
                tab[i] = [a*x//den for x in t]
        k = obj[s]
        obj = [(a*x-k*y)//den for x,y in zip(obj,row)]
        bas[r] = s
        den = a
    else:
        raise ValueError("CONE_LP_PIVOT_BUDGET")
    x = [Fraction(0)] * width
    for i,j in enumerate(bas):
        if j < width:
            x[j] = Fraction(tab[i][-1],den)
    y = [Fraction(obj[width+i],den) for i in range(sl)]
    # Explicit independently checked primal and dual objectives.
    if any(u < 0 for u in x) or any(t < 0 for t in y):
        raise ArithmeticError("CONE_LP_SIGN")
    if any(sum(a*b for a,b in zip(row,x)) > b for row,b in zip(rows,rhs)):
        raise ArithmeticError("CONE_LP_PRIMAL")
    if any(sum(y[i]*rows[i][j] for i in range(sl)) < int(j==h) for j in range(width)):
        raise ArithmeticError("CONE_LP_DUAL")
    if x[h] != sum(v*r for v,r in zip(y,rhs)):
        raise ArithmeticError("CONE_LP_GAP")
    return x[h]


def _distance(cost, n, kind, index):
    constraints = []
    gap = 0
    for a,b in _ineq(n,kind,index):
        g = cost[a[0]]+cost[a[1]]-cost[b[0]]-cost[b[1]]
        if g == 2:
            # A single violated sum with four distinct coefficients
            # needs radius at least 2/4; uniform 3/2 attains it.
            return Fraction(1,2)
        gap = max(gap,g)
        constraints.append((a,b))
    if not gap:
        return Fraction(0)
    # Try the mandatory extreme shifts at radius 1/4. If a row
    # violates by one, all four terms must shift in the helpful
    # direction by the full radius to fit at that radius.
    # Work in quarters so compatible trials never use floats.
    x4 = [2*int(v)+3 for v in cost]    # 5 if cost=1; 7 if cost=2
    locks = {}
    conflict = False
    for a,b in constraints:
        if sum(cost[k] for k in a)-sum(cost[k] for k in b) == 1:
            for inds,s in ((a,-1),(b,1)):
                for k in inds:
                    wanted = 4*int(cost[k])+s
                    if locks.get(k,wanted) != wanted:
                        conflict = True
                    locks[k] = wanted
    if not conflict:
        for k,w in locks.items():
            x4[k] = w
        if all(x4[a[0]]+x4[a[1]] <= x4[b[0]]+x4[b[1]] for a,b in constraints):
            return Fraction(1,4)
    if n > 12:
        raise ValueError("CONE_LP_SIZE_UNAVAILABLE")
    sign = [2*(int(v)-1)-1 for v in cost]
    rows = []
    for a,b in constraints:
        row = [0] * (len(cost)+1)
        for k in a:
            row[k] = sign[k]
        for k in b:
            row[k] = -sign[k]
        row[-1] = sum(row)
        rows.append(row)
    rhs = [0] * len(rows)
    for k in range(len(cost)):
        row = [0] * (len(cost)+1)
        row[k],row[-1] = 1,2
        rows.append(row)
        rhs.append(1)
    return Fraction(1,2)-_opt_h(rows,rhs,len(cost)+1)


def cone_distances(c):
    """Exact fixed-labelled-order distances in the order given by V1_NAMES."""
    n = _validate(c)
    E = tuple(combinations(range(n),2))
    cost = tuple(c[a][b] for a,b in E)
    index = {e:i for i,e in enumerate(E)}
    return tuple(_distance(cost,n,k,index) for k in ("kalmanson","supnick","demidenko"))


def vectors(c, tier="V1"):
    """Return feature tuples aligned to itertools.combinations(range(n), 2)."""
    if type(tier) is not str or tier not in ("V0","V1"):
        raise ValueError("TIER")
    n = _validate(c)
    E = tuple(combinations(range(n),2))
    score = tuple(c[a][b] for a,b in E)
    total = sum(score)
    nodes = tuple(range(n))
    Htree, nonroot, _ = _tree(c, nodes[1:])
    edges0 = sorted((c[0][j],j) for j in range(1,n))
    best0 = sum(v for v,j in edges0[:2])
    one = Htree+best0
    # Necessary for this tight common dual stratum. The *caller* checks
    # existence of an all-one Hamilton cycle separately, not here.
    if one != n:
        raise ValueError("NON_TIGHT_TREE_DOMAIN")
    _, _, max_path = _tree_paths(nonroot, nodes[1:], n-1)
    ones = [sum(z == 1 for z in row) for row in c]
    if tier == "V1":
        _, adj, mst = _tree(c,nodes)
        st, hops, ul = _tree_paths(adj,nodes,n)
        G,R = _near(c)
        cones = cone_distances(c)
    out = []
    for a,b in E:
        w = c[a][b]
        if a == 0:
            z = edges0[1][0] if edges0[0][1] == b else edges0[0][0]
            q = Htree+w+z
        else:
            q = one+w-max_path[a][b]
        L,H,P,Q = _undirected_ranks(c,a,b)
        kn = tuple(x for k in (1,2,3,4) for x in (int(L<k),int(H<k)))
        f = (n, w, total, Fraction(total,len(E)),
             min(ones[a],ones[b]),max(ones[a],ones[b]),L,H,P,Q) + kn + (
                 Fraction(1,2),Fraction(1,2),n,w-1,one,q,q-one)
        if tier == "V1":
            f += _prox_profile(G,a,b)+_prox_profile(R,a,b)+(
                 int((a,b) in mst),st[a][b],hops[a][b],ul[a][b])
            f += _undirected_ranks(st,a,b)+_undirected_ranks(ul,a,b)+cones
        out.append(f)
    return tuple(out)


def features(c,e,tier="V1"):
    n = _validate(c)
    _edge_valid(e,n)
    a,b = e
    idx = a*(2*n-a-1)//2+b-a-1
    return vectors(c,tier)[idx]


def v0(c,e):
    return features(c,e,"V0")


def v1(c,e):
    return features(c,e,"V1")
