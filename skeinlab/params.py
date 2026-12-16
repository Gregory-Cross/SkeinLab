"""The ten graph parameters of PLAN.md section 3, as exact integer counts on loopless multigraphs.

Multigraph convention (one for all ten): parallel edges are distinct edges and are never
merged; loops never arise (see graphs.glue). What that means for each parameter:

- proper q-colourings (q = 2, 3, 4): maps V -> {1..q} with the two ends of every edge
  coloured differently. Parallel edges do not change the count.
- independent sets: vertex subsets (the empty set included) spanning no edge. Parallel edges
  do not change the count.
- matchings: sets of pairwise vertex-disjoint edges, the empty set included. Parallel edges
  are distinct, so a pair joined by m parallel edges offers m different edges.
- perfect matchings: matchings covering every vertex (0 when n is odd). Parallel edges
  distinct.
- spanning trees: edge subsets forming a tree on all n vertices; parallel edges distinct;
  0 for a disconnected graph; 1 for n = 1 (the empty tree).
- acyclic orientations: an orientation of every edge (each parallel edge separately) with no
  directed cycle. Two parallel edges oriented oppositely form a directed 2-cycle, so parallel
  edges must agree and the count equals that of the underlying simple graph.
- Hamiltonian cycles: edge sets of size n in which every vertex has degree 2 and which are
  connected (counted as edge sets, so not per starting vertex or direction). Parallel edges
  distinct. n = 1: 0 (no loops). n = 2: C(m, 2) where m is the number of parallel edges
  between the two vertices (two distinct parallel edges form a 2-cycle). n >= 3: the usual
  cycles through all vertices.
- random control: int(SHA-256(canonical JSON of canon_mgraph(G)), base 16) mod 1000, a fixed
  pseudo-random value per isomorphism class; independent of the Python version.

Each count is exact and exhaustive: every object counted is enumerated, grouped by a memo or a
frontier state where that is faster. The frontier algorithms (colourings, acyclic
orientations), the subset DP (Hamiltonian cycles) and the Kirchhoff determinant (spanning
trees) are cross-checked against literal one-by-one enumeration in tests/test_params.py.
"""
from .canon import canon_mgraph
from .graphs import adjacency_masks, components, mult_matrix
from .util import canonical_json, sha256_hex

PARALLEL_EDGE_CONVENTION = "parallel edges distinct, never merged; no loops arise"


def _frontier_order(n, adj):
    """Greedy vertex order keeping the frontier small; deterministic."""
    done = 0
    order = []
    for _ in range(n):
        best = None
        for v in range(n):
            if done >> v & 1:
                continue
            nd = done | 1 << v
            front = 0
            for w in range(n):
                if nd >> w & 1 and adj[w] & ~nd:
                    front += 1
            key = (front, -bin(adj[v] & done).count("1"), v)
            if best is None or key < best:
                best = key
        v = best[2]
        order.append(v)
        done |= 1 << v
    return order


def _last_needed(n, adj, order):
    pos = [0] * n
    for t, v in enumerate(order):
        pos[v] = t
    last = [pos[v] for v in range(n)]
    for v in range(n):
        for w in range(n):
            if adj[v] >> w & 1 and pos[w] > last[v]:
                last[v] = pos[w]
    return pos, last


def proper_colourings(g, q):
    """Number of proper q-colourings. Frontier DP over set partitions of the frontier."""
    n = g.n
    adj = adjacency_masks(g)
    order = _frontier_order(n, adj)
    pos, last = _last_needed(n, adj, order)
    dp = {(): 1}
    for t, v in enumerate(order):
        nb = adj[v]
        new = {}
        for state, cnt in dp.items():
            outs = []
            for bi, block in enumerate(state):
                if any(nb >> u & 1 for u in block):
                    continue
                outs.append((state[:bi] + (block + (v,),) + state[bi + 1:], 1))
            free = q - len(state)
            if free > 0:
                outs.append((state + ((v,),), free))
            for st, mul in outs:
                kept = []
                for block in st:
                    b = tuple(sorted(u for u in block if last[u] > t))
                    if b:
                        kept.append(b)
                key = tuple(sorted(kept))
                new[key] = new.get(key, 0) + cnt * mul
        dp = new
    return sum(dp.values())


def independent_sets(g):
    adj = adjacency_masks(g)
    memo = {0: 1}

    def f(mask):
        if mask in memo:
            return memo[mask]
        low = mask & -mask
        v = low.bit_length() - 1
        val = f(mask & ~low) + f(mask & ~(adj[v] | low))
        memo[mask] = val
        return val

    return f((1 << g.n) - 1)


def _matchings(g, perfect):
    adj = adjacency_masks(g)
    M = mult_matrix(g)
    memo = {0: 1}

    def f(mask):
        if mask in memo:
            return memo[mask]
        low = mask & -mask
        v = low.bit_length() - 1
        rest = mask & ~low
        total = 0 if perfect else f(rest)
        x = rest & adj[v]
        while x:
            lb = x & -x
            u = lb.bit_length() - 1
            total += M[v][u] * f(rest & ~lb)
            x ^= lb
        memo[mask] = total
        return total

    return f((1 << g.n) - 1)


def matchings(g):
    return _matchings(g, perfect=False)


def perfect_matchings(g):
    return _matchings(g, perfect=True)


def _det_bareiss_params(A):
    """Integer determinant by fraction-free elimination (params' own copy)."""
    A = [row[:] for row in A]
    n = len(A)
    sign = 1
    prev = 1
    for i in range(n):
        if A[i][i] == 0:
            swap = None
            for r in range(i + 1, n):
                if A[r][i] != 0:
                    swap = r
                    break
            if swap is None:
                return 0
            A[i], A[swap] = A[swap], A[i]
            sign = -sign
        for r in range(i + 1, n):
            for c in range(i + 1, n):
                A[r][c] = (A[r][c] * A[i][i] - A[r][i] * A[i][c]) // prev
        prev = A[i][i]
    return sign * A[n - 1][n - 1] if n else 1


def spanning_trees(g):
    """Kirchhoff: any cofactor of the multigraph Laplacian (parallel edges distinct)."""
    n = g.n
    if n == 1:
        return 1
    M = mult_matrix(g)
    L = [[(sum(M[i]) if i == j else -M[i][j]) for j in range(n)] for i in range(n)]
    minor = [row[:n - 1] for row in L[:n - 1]]
    return _det_bareiss_params(minor)


def acyclic_orientations(g):
    """Frontier DP; state = reachability among frontier vertices through processed ones."""
    n = g.n
    adj = adjacency_masks(g)
    order = _frontier_order(n, adj)
    pos, last = _last_needed(n, adj, order)
    dp = {frozenset(): 1}
    frontier = []
    for t, v in enumerate(order):
        P = [u for u in frontier if adj[v] >> u & 1]
        new = {}
        for R, cnt in dp.items():
            for bits in range(1 << len(P)):
                out_set = [P[i] for i in range(len(P)) if bits >> i & 1]
                in_set = [P[i] for i in range(len(P)) if not bits >> i & 1]
                bad = False
                for a in out_set:
                    for b in in_set:
                        if (a, b) in R:
                            bad = True
                            break
                    if bad:
                        break
                if bad:
                    continue
                to_v = set(in_set)
                to_v |= {x for (x, y) in R if y in in_set}
                from_v = set(out_set)
                from_v |= {y for (x, y) in R if x in out_set}
                R2 = set(R)
                for x in to_v:
                    R2.add((x, v))
                    for y in from_v:
                        R2.add((x, y))
                for y in from_v:
                    R2.add((v, y))
                keep = [w for w in frontier + [v] if last[w] > t]
                kset = set(keep)
                key = frozenset((x, y) for (x, y) in R2 if x in kset and y in kset)
                new[key] = new.get(key, 0) + cnt
        dp = new
        frontier = [w for w in frontier + [v] if last[w] > t]
    return sum(dp.values())


def hamiltonian_cycles(g):
    n = g.n
    M = mult_matrix(g)
    if n == 1:
        return 0
    if n == 2:
        m = M[0][1]
        return m * (m - 1) // 2
    adj = adjacency_masks(g)
    for v in range(n):
        if bin(adj[v]).count("1") < 2:
            return 0
    if len(components(n, adj)) > 1:
        return 0
    # a cut vertex rules out a Hamiltonian cycle (n >= 3): removing one vertex of a
    # Hamiltonian cycle leaves a Hamiltonian path, which is connected
    for v in range(n):
        rest = [w for w in range(n) if w != v]
        idx = {w: t for t, w in enumerate(rest)}
        sub_adj = [0] * (n - 1)
        for w in rest:
            x = adj[w] & ~(1 << v)
            m = 0
            while x:
                lb = x & -x
                m |= 1 << idx[lb.bit_length() - 1]
                x ^= lb
            sub_adj[idx[w]] = m
        if len(components(n - 1, sub_adj)) > 1:
            return 0
    full = (1 << n) - 1
    dp = [[0] * n for _ in range(1 << n)]
    dp[1][0] = 1
    for mask in range(1, 1 << n):
        if not mask & 1:
            continue
        row = dp[mask]
        for v in range(n):
            c = row[v]
            if not c:
                continue
            x = adj[v] & ~mask
            while x:
                lb = x & -x
                u = lb.bit_length() - 1
                dp[mask | lb][u] += c * M[v][u]
                x ^= lb
    total = 0
    for v in range(1, n):
        total += dp[full][v] * M[v][0]
    half, rem = divmod(total, 2)
    if rem:
        raise ArithmeticError("odd directed Hamiltonian count; bug")
    return half


def random_control(g):
    c = canon_mgraph(g)
    ser = canonical_json({"n": c.n, "edges": [list(e) for e in c.edges]})
    return int(sha256_hex(ser), 16) % 1000


def _colour_fn(q):
    def f(g):
        return proper_colourings(g, q)
    return f


# Fixed order. (name, function, convention text recorded on every claim)
PARAMS = [
    ("proper-colourings-q2", _colour_fn(2),
     "proper 2-colourings; parallel edges do not change the count"),
    ("proper-colourings-q3", _colour_fn(3),
     "proper 3-colourings; parallel edges do not change the count"),
    ("proper-colourings-q4", _colour_fn(4),
     "proper 4-colourings; parallel edges do not change the count"),
    ("independent-sets", independent_sets,
     "independent vertex sets including the empty set; parallel edges do not change the count"),
    ("matchings", matchings,
     "matchings including the empty matching; parallel edges are distinct edges"),
    ("perfect-matchings", perfect_matchings,
     "perfect matchings; parallel edges are distinct edges; 0 for odd n"),
    ("spanning-trees", spanning_trees,
     "spanning trees; parallel edges are distinct edges; 0 if disconnected; 1 for n = 1"),
    ("acyclic-orientations", acyclic_orientations,
     "acyclic orientations of every edge; parallel edges oriented oppositely form a 2-cycle, "
     "so the count equals that of the underlying simple graph"),
    ("hamiltonian-cycles", hamiltonian_cycles,
     "Hamiltonian cycles as edge sets; parallel edges are distinct edges; n = 1 gives 0; "
     "n = 2 gives C(m, 2) for m parallel edges"),
    ("random-control", random_control,
     "int(SHA-256(canonical JSON of the canonical multigraph form), base 16) mod 1000; "
     "negative control"),
]

PARAM_BY_NAME = {name: (fn, conv) for name, fn, conv in PARAMS}


# ---------------------------------------------------------------------------------------------
# A6 targets (card A06), each run with the random control alongside. They are not in PARAMS, so
# milestones A1-A5 are unchanged.

def maximal_independent_sets(g):
    """Number of maximal independent sets of the underlying simple graph (parallel edges count
    once): vertex sets S with no edge inside S and every vertex outside S adjacent to a vertex of
    S. Product over connected components; within a component every independent set is
    enumerated and kept if it dominates the component."""
    adj = adjacency_masks(g)
    total = 1
    for comp in components(g.n, adj):
        cm = sum(1 << v for v in comp)
        count = 0
        stack = [(cm, 0)]
        while stack:
            free, chosen = stack.pop()
            if not free:
                dom = chosen
                x = chosen
                while x:
                    lb = x & -x
                    dom |= adj[lb.bit_length() - 1]
                    x ^= lb
                if dom & cm == cm:
                    count += 1
                continue
            lb = free & -free
            v = lb.bit_length() - 1
            stack.append((free & ~lb, chosen))
            stack.append((free & ~lb & ~adj[v], chosen | lb))
        total *= count
        if not total:
            return 0
    return total


def perfect_codes(g):
    """Number of perfect codes (efficient dominating sets) of the underlying simple graph: vertex
    sets S with exactly one element of S in every closed neighbourhood N[v]. Product over
    connected components; within a component, a depth-first search over its vertices in order,
    pruning when a closed neighbourhood holds two elements of S, or is fully decided with none."""
    adj = adjacency_masks(g)
    n = g.n
    closed = [adj[v] | 1 << v for v in range(n)]
    total = 1
    for comp in components(n, adj):
        pos = {v: i for i, v in enumerate(comp)}
        due = {}
        for v in comp:
            last = max(pos[w] for w in comp if closed[v] >> w & 1)
            due.setdefault(last, []).append(v)
        count = 0
        stack = [(0, 0)]
        while stack:
            i, chosen = stack.pop()
            if i == len(comp):
                count += 1
                continue
            v = comp[i]
            for c in (chosen, chosen | 1 << v):
                if c != chosen and any(bin(closed[w] & c).count("1") > 1 for w in comp if closed[v] >> w & 1):
                    continue
                if all(bin(closed[w] & c).count("1") == 1 for w in due.get(i, ())):
                    stack.append((i + 1, c))
        total *= count
        if not total:
            return 0
    return total


MIS_CONVENTION = ("maximal independent sets of the underlying simple graph (parallel edges count once): no edge "
                  "inside S, every vertex outside S has a neighbour in S")
PC_CONVENTION = ("perfect codes (efficient dominating sets) of the underlying simple graph (parallel edges count "
                 "once): every closed neighbourhood N[v] contains exactly one element of S")
PARAMS_A6B = [("maximal-independent-sets", maximal_independent_sets, MIS_CONVENTION), PARAMS[-1]]
PARAMS_A6C = [("perfect-codes", perfect_codes, PC_CONVENTION), PARAMS[-1]]
PARAM_BY_NAME["maximal-independent-sets"] = (maximal_independent_sets, MIS_CONVENTION)
PARAM_BY_NAME["perfect-codes"] = (perfect_codes, PC_CONVENTION)
