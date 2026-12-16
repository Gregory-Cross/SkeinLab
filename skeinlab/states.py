"""Milestone A6 (card A06): state matrices that make connection ranks exact.

Words used here, in mathematical terms:
- piece: a k-boundaried simple graph G (graphs.BGraph); the gluing G1 o G2 identifies boundary
  vertex i of G1 with boundary vertex i of G2 and keeps every edge of both (graphs.glue), so an
  edge between two boundary vertices present in both pieces becomes two parallel edges.
- state space S_k: a finite set of boundary states; a(G) in Z^S_k counts the partial structures
  of G with each state (avector); W_k is a 0/1 matrix on S_k x S_k.
- factorisation: f(G1 o G2) = a(G1)^t W_k a(G2) for all pieces G1, G2. Then the connection
  matrix of f is A W A^t (rows of A: the a-vectors of all pieces), so its rank is at most
  rank W_k, and it equals rank(W_k restricted to V), V the span of all a-vectors: if the
  vectors a(G_1), ..., a(G_d) form a basis of V, the rank is that of the d x d gluing table of
  G_1, ..., G_d.

Targets (each derivation is written out in handoffs/A6.md, labelled INFERENCE):
- hamiltonian-cycles. A Hamiltonian cycle C of G1 o G2 splits into C1 = C n E(G1) and
  C2 = C n E(G2). States of G: "E" (C_G empty; possible only if G has no interior vertex), "C"
  (C_G is one cycle through every vertex of G), and ("P", d, M): d in {0,1,2}^k the boundary
  degrees in C_G, every interior vertex of degree 2, C_G a union of vertex-disjoint paths whose
  ends are the boundary vertices of degree 1, paired as in the perfect matching M of those
  vertices (no cycle). W[E][C] = W[C][E] = 1; W[(d1, M1)][(d2, M2)] = 1 iff d1 + d2 = 2 at every
  boundary vertex and M1 + M2 is one cycle through the degree-1 vertices (a 2-cycle when there
  are two: the two paths close up; this matches the convention that two parallel edges form a
  Hamiltonian cycle on 2 vertices).
- maximal-independent-sets (underlying simple graph). States in {I, D, N}^k: boundary vertex in
  S; out of S with a neighbour in S inside G; out with none inside G. Interior vertices out of S
  must be dominated inside G. W = W_1 tensored k times, W_1 = [[1,0,0],[0,1,1],[0,1,0]] (rows
  and columns I, D, N): equal membership, and an out vertex dominated on at least one side.
- perfect-codes (underlying simple graph). States (P, sigma): P = S n boundary; for each
  boundary vertex v outside P, sigma(v) is "0" (no element of S in N(v) inside G), "int" (exactly
  one, an interior vertex) or u in P (exactly one, the boundary vertex u, joined to v inside G).
  Every interior vertex has exactly one element of S in its closed neighbourhood, and no vertex
  of P has a neighbour in S, inside G. W[(P, s1)][(P', s2)] = 1 iff P = P' and for every v outside
  P the pair (s1(v), s2(v)) is (0, int), (int, 0), (0, u), (u, 0) or (u, u): N[v] meets S in
  exactly one vertex in the union (a boundary neighbour joined on both sides counts once,
  because neighbourhoods are taken in the underlying simple graph).
"""
from itertools import combinations, product

from .graphs import BGraph
from .tsp import perfect_matchings

TARGETS = ("hamiltonian-cycles", "maximal-independent-sets", "perfect-codes")


# ----------------------------------------------------------------------------------------------
# helpers

def _one_cycle_on(points, m1, m2):
    """True iff the perfect matchings m1, m2 of `points` form one cycle through all of them."""
    p1, p2 = {}, {}
    for a, b in m1:
        p1[a], p1[b] = b, a
    for a, b in m2:
        p2[a], p2[b] = b, a
    start = points[0]
    seen, x = 0, start
    while True:
        y = p1[x]
        seen += 2
        x = p2[y]
        if x == start:
            break
    return seen == len(points)


def _matchings_of(points):
    pts = list(points)
    return [tuple(sorted((pts[a], pts[b]) for a, b in m)) for m in perfect_matchings(len(pts))]


# ----------------------------------------------------------------------------------------------
# Hamiltonian cycles

def ham_states(k):
    out = [("E",), ("C",)]
    for d in product((0, 1, 2), repeat=k):
        D = [i for i in range(k) if d[i] == 1]
        if not D or len(D) % 2:
            continue
        for M in _matchings_of(D):
            out.append(("P", d, M))
    return out


def ham_w(k, states):
    W = [[0] * len(states) for _ in states]
    for i, s in enumerate(states):
        for j, t in enumerate(states):
            if (s[0], t[0]) in (("E", "C"), ("C", "E")):
                W[i][j] = 1
            elif s[0] == "P" and t[0] == "P":
                if all(a + b == 2 for a, b in zip(s[1], t[1])):
                    D = [x for x in range(k) if s[1][x] == 1]
                    if _one_cycle_on(D, s[2], t[2]):
                        W[i][j] = 1
    return W


def ham_avector(g, index):
    """Counts of the partial cycle structures of piece g by state (module text), by a
    backtracking enumeration of edge subsets with interior degree 2 and boundary degree <= 2."""
    k, n = g.k, g.n
    edges = list(g.edges)
    rem = [0] * n
    for a, b in edges:
        rem[a] += 1
        rem[b] += 1
    deg = [0] * n
    chosen = []
    a = [0] * len(index)

    def leaf():
        if not chosen:
            if n == k:
                a[index[("E",)]] += 1
            return
        adj = [[] for _ in range(n)]
        for x, y in chosen:
            adj[x].append(y)
            adj[y].append(x)
        used = 0
        pairs = []
        done = set()
        for s in range(k):
            if deg[s] != 1 or s in done:
                continue
            prev, x, length = None, s, 0
            while prev is None or deg[x] != 1:
                y = next(z for z in adj[x] if z != prev)
                prev, x = x, y
                length += 1
            done.add(s)
            done.add(x)
            used += length
            pairs.append((s, x) if s < x else (x, s))
        if used == len(chosen):
            d = tuple(deg[:k])
            a[index[("P", d, tuple(sorted(pairs)))]] += 1
            return
        if pairs:
            return                                  # a cycle besides the paths
        # no paths: one cycle through every vertex of g?
        if len(chosen) == n and n >= 3 and all(deg[v] == 2 for v in range(n)):
            seen, stack = {0}, [0]
            while stack:
                x = stack.pop()
                for y in adj[x]:
                    if y not in seen:
                        seen.add(y)
                        stack.append(y)
            if len(seen) == n:
                a[index[("C",)]] += 1

    def rec(i):
        if i == len(edges):
            leaf()
            return
        x, y = edges[i]
        rem[x] -= 1
        rem[y] -= 1
        # take edge i (every degree is at most 2)
        if deg[x] < 2 and deg[y] < 2:
            deg[x] += 1
            deg[y] += 1
            chosen.append((x, y))
            if _feasible(x, y):
                rec(i + 1)
            chosen.pop()
            deg[x] -= 1
            deg[y] -= 1
        # skip edge i
        if _feasible(x, y):
            rec(i + 1)
        rem[x] += 1
        rem[y] += 1

    def _feasible(x, y):
        for v in (x, y):
            if v >= k and deg[v] + rem[v] < 2:
                return False
        return True

    for v in range(k, n):
        if rem[v] < 2:
            return a
    rec(0)
    return a


def ham_witnesses(k, states):
    """For each state a piece whose a-vector should be that state's unit vector: the intended
    edge set with an interior vertex subdividing every edge, so every edge is forced."""
    out = []
    for s in states:
        edges, nxt = [], [k]

        def sub(u, v):
            x = nxt[0]
            nxt[0] += 1
            edges.append((min(u, x), max(u, x)))
            edges.append((min(v, x), max(v, x)))

        if s[0] == "C":
            if k == 1:
                x, y = k, k + 1
                nxt[0] = k + 2
                edges += [(0, x), (0, y), (x, y)]
            else:
                for i in range(k):
                    sub(i, (i + 1) % k)
        elif s[0] == "P":
            d, M = s[1], s[2]
            inner = [i for i in range(k) if d[i] == 2]
            for j, (u, v) in enumerate(M):
                seq = [u] + (inner if j == 0 else []) + [v]
                for p, q in zip(seq, seq[1:]):
                    sub(p, q)
        out.append(BGraph(k, nxt[0], tuple(sorted(edges))))
    return out


# ----------------------------------------------------------------------------------------------
# maximal independent sets

MIS_LETTERS = ("I", "D", "N")
MIS_W1 = [[1, 0, 0], [0, 1, 1], [0, 1, 0]]


def mis_states(k):
    return [tuple(s) for s in product(MIS_LETTERS, repeat=k)]


def mis_w(k, states):
    pos = {c: i for i, c in enumerate(MIS_LETTERS)}
    W = []
    for s in states:
        row = []
        for t in states:
            v = 1
            for a, b in zip(s, t):
                v *= MIS_W1[pos[a]][pos[b]]
                if not v:
                    break
            row.append(v)
        W.append(row)
    return W


def _adj(g):
    adj = [0] * g.n
    for a, b in g.edges:
        adj[a] |= 1 << b
        adj[b] |= 1 << a
    return adj


def mis_avector(g, index):
    k, n = g.k, g.n
    adj = _adj(g)
    a = [0] * len(index)
    for S in range(1 << n):
        ok = True
        x = S
        while x:
            lb = x & -x
            if adj[lb.bit_length() - 1] & S:
                ok = False
                break
            x ^= lb
        if not ok:
            continue
        state = []
        for v in range(n):
            inS = S >> v & 1
            dom = bool(adj[v] & S)
            if v >= k:
                if not inS and not dom:
                    ok = False
                    break
            else:
                state.append("I" if inS else ("D" if dom else "N"))
        if ok:
            a[index[tuple(state)]] += 1
    return a


MIS_GADGETS = ("none", "pendant", "path")


def mis_witnesses(k):
    """Products of one gadget per boundary vertex: none (isolated), pendant (v-x), path (v-x-y)."""
    out = []
    for choice in product(MIS_GADGETS, repeat=k):
        edges, n = [], k
        for v, c in enumerate(choice):
            if c == "pendant":
                edges.append((v, n))
                n += 1
            elif c == "path":
                edges += [(v, n), (n, n + 1)]
                n += 2
        out.append(BGraph(k, n, tuple(sorted(edges))))
    return out


# ----------------------------------------------------------------------------------------------
# perfect codes

PC_IN, PC_NONE, PC_INT = -3, -1, -2


def pc_states(k):
    out = []
    for r in range(k + 1):
        for P in combinations(range(k), r):
            Pset = set(P)
            choices = [((PC_IN,) if v in Pset else (PC_NONE, PC_INT) + P) for v in range(k)]
            for s in product(*choices):
                out.append(tuple(s))
    return sorted(out)


def _pc_pair_ok(a, b):
    if a == PC_IN or b == PC_IN:
        return a == b
    if a == PC_NONE:
        return b != PC_NONE
    if a == PC_INT:
        return b == PC_NONE
    return b == PC_NONE or b == a


def pc_w(k, states):
    return [[1 if all(_pc_pair_ok(a, b) for a, b in zip(s, t)) else 0 for t in states] for s in states]


def pc_avector(g, index):
    k, n = g.k, g.n
    adj = _adj(g)
    interior = sum(1 << v for v in range(k, n))
    boundary = (1 << k) - 1
    a = [0] * len(index)
    for S in range(1 << n):
        ok = True
        state = []
        for v in range(n):
            if S >> v & 1:
                if adj[v] & S:
                    ok = False
                    break
                if v < k:
                    state.append(PC_IN)
            elif v >= k:
                if bin((adj[v] | 1 << v) & S).count("1") != 1:
                    ok = False
                    break
            else:
                ci = bin(adj[v] & S & interior).count("1")
                bn = adj[v] & S & boundary
                nb = bin(bn).count("1")
                if ci + nb > 1:
                    ok = False
                    break
                state.append(PC_INT if ci else ((bn.bit_length() - 1) if nb else PC_NONE))
        if ok:
            a[index[tuple(state)]] += 1
    return a


# one-boundary-vertex gadgets with unit a-vectors (found by search over k = 1, m <= 3; card A06-R1):
#   "S":   two pendant vertices on v              forces v in S
#   "int": v-x, v-w, x-y                           forces v out of S, dominated by exactly one interior vertex (x)
#   "0":   a 4-cycle v-a-c-b-v                     forces v out of S, no interior S-neighbour (c in S)
PC_GADGETS = {"S": ((0, 1), (0, 2)), "int": ((0, 1), (0, 3), (1, 2)), "0": ((0, 2), (0, 3), (1, 2), (1, 3))}
PC_GADGET_SIZE = {"S": 2, "int": 3, "0": 3}


def pc_gadget_piece(k, s):
    """The piece realising state s = (P, sigma) alone (INFERENCE, handoffs/A6-R1.md): the S gadget on
    every v in P, the int gadget on every v with sigma(v) = int, the 0 gadget on every other v, and
    the edge v-u for every v with sigma(v) = u. Its a-vector is the unit vector of s."""
    edges, n = [], k
    for v, x in enumerate(s):
        g = "S" if x == PC_IN else ("int" if x == PC_INT else "0")
        ren = {0: v}
        for i in range(1, PC_GADGET_SIZE[g] + 1):
            ren[i] = n + i - 1
        n += PC_GADGET_SIZE[g]
        edges += [tuple(sorted((ren[a], ren[b]))) for a, b in PC_GADGETS[g]]
        if x >= 0:
            edges.append(tuple(sorted((v, x))))
    return BGraph(k, n, tuple(sorted(edges)))


def pc_witnesses(k, states):
    return [pc_gadget_piece(k, s) for s in states]


def pc_avector_dfs(g, index):
    """The same counts as pc_avector by a depth-first search over the vertices in order, pruning
    as soon as a vertex's closed neighbourhood is fully decided (for pieces too large for 2^n)."""
    k, n = g.k, g.n
    adj = [[] for _ in range(n)]
    for a, b in g.edges:
        if a != b and b not in adj[a]:
            adj[a].append(b)
            adj[b].append(a)
    last = [max([v] + adj[v]) for v in range(n)]      # closed neighbourhood decided once this is assigned
    due = [[] for _ in range(n)]
    for v in range(n):
        due[last[v]].append(v)
    inS = [0] * n
    a = [0] * len(index)

    def ok(v):
        cnt = sum(inS[w] for w in adj[v])
        if inS[v]:
            return cnt == 0
        if v >= k:
            return cnt == 1
        return cnt <= 1

    def rec(i):
        if i == n:
            state = []
            for v in range(k):
                if inS[v]:
                    state.append(PC_IN)
                    continue
                nb = [w for w in adj[v] if inS[w]]
                state.append(PC_NONE if not nb else (PC_INT if nb[0] >= k else nb[0]))
            a[index[tuple(state)]] += 1
            return
        for b in (0, 1):
            inS[i] = b
            if all(ok(v) for v in due[i]):
                rec(i + 1)
        inS[i] = 0

    rec(0)
    return a


def pc_family(k, m):
    """Every labelled simple graph with k boundary and m interior vertices (every edge subset of
    K_{k+m}), in mask order. Isomorphic pieces have equal a-vectors, so this spans the same space
    as the census with interior size m."""
    n = k + m
    pairs = list(combinations(range(n), 2))
    for mask in range(1 << len(pairs)):
        yield BGraph(k, n, tuple(pairs[i] for i in range(len(pairs)) if mask >> i & 1))


# ----------------------------------------------------------------------------------------------

def target(name):
    """(states(k), W(k, states), avector(g, index))."""
    if name == "hamiltonian-cycles":
        return ham_states, ham_w, ham_avector
    if name == "maximal-independent-sets":
        return mis_states, mis_w, mis_avector
    if name == "perfect-codes":
        return pc_states, pc_w, pc_avector_dfs     # equal to pc_avector (tests), fast on witness pieces
    raise KeyError(name)


def blocks(W):
    """Connected components of the graph on indices with an edge where W is nonzero (W symmetric):
    W is block diagonal with these blocks."""
    n = len(W)
    seen = [False] * n
    out = []
    for s in range(n):
        if seen[s]:
            continue
        comp, stack = [], [s]
        seen[s] = True
        while stack:
            x = stack.pop()
            comp.append(x)
            for y in range(n):
                if W[x][y] and not seen[y]:
                    seen[y] = True
                    stack.append(y)
        out.append(sorted(comp))
    return out


def state_text(name, s):
    """Readable form of a state, for files and the report."""
    if name == "hamiltonian-cycles":
        if s[0] in ("E", "C"):
            return s[0]
        return "d=" + "".join(map(str, s[1])) + " M=" + ",".join(str(a) + str(b) for a, b in s[2])
    if name == "maximal-independent-sets":
        return "".join(s)
    return ",".join({PC_IN: "S", PC_NONE: "0", PC_INT: "int"}.get(x, "b" + str(x)) for x in s)
