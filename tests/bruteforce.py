"""Literal one-by-one enumerations, used only as references in tests (small graphs).

Each function enumerates every candidate object and tests it directly; edges are taken from
g.edges as distinct objects (parallel edges distinct), as params.py's convention says.
"""
from itertools import combinations, product


def colourings(g, q):
    return sum(1 for col in product(range(q), repeat=g.n)
               if all(col[u] != col[v] for u, v in g.edges))


def independent_sets(g):
    count = 0
    for mask in range(1 << g.n):
        if all(not (mask >> u & 1 and mask >> v & 1) for u, v in g.edges):
            count += 1
    return count


def _edge_subsets(g, size=None):
    m = len(g.edges)
    sizes = range(m + 1) if size is None else [size]
    for s in sizes:
        for sub in combinations(range(m), s):
            yield [g.edges[i] for i in sub]


def _is_matching(es):
    seen = set()
    for u, v in es:
        if u in seen or v in seen:
            return False
        seen.add(u)
        seen.add(v)
    return True


def matchings(g):
    return sum(1 for es in _edge_subsets(g) if _is_matching(es))


def perfect_matchings(g):
    if g.n % 2:
        return 0
    return sum(1 for es in _edge_subsets(g, g.n // 2) if _is_matching(es))


def _find(parent, x):
    while parent[x] != x:
        x = parent[x]
    return x


def spanning_trees(g):
    count = 0
    for es in _edge_subsets(g, g.n - 1):
        parent = list(range(g.n))
        ok = True
        for u, v in es:
            a, b = _find(parent, u), _find(parent, v)
            if a == b:
                ok = False
                break
            parent[a] = b
        if ok:
            count += 1
    return count


def acyclic_orientations(g):
    count = 0
    m = len(g.edges)
    for bits in range(1 << m):
        out = [[] for _ in range(g.n)]
        indeg = [0] * g.n
        for i, (u, v) in enumerate(g.edges):
            a, b = (u, v) if bits >> i & 1 else (v, u)
            out[a].append(b)
            indeg[b] += 1
        stack = [v for v in range(g.n) if indeg[v] == 0]
        removed = 0
        while stack:
            v = stack.pop()
            removed += 1
            for w in out[v]:
                indeg[w] -= 1
                if indeg[w] == 0:
                    stack.append(w)
        if removed == g.n:
            count += 1
    return count


def hamiltonian_cycles(g):
    """Edge sets of size n, every vertex of degree 2, connected."""
    count = 0
    for es in _edge_subsets(g, g.n):
        deg = [0] * g.n
        for u, v in es:
            deg[u] += 1
            deg[v] += 1
        if any(d != 2 for d in deg):
            continue
        parent = list(range(g.n))
        for u, v in es:
            a, b = _find(parent, u), _find(parent, v)
            if a != b:
                parent[a] = b
        if len({_find(parent, v) for v in range(g.n)}) == 1:
            count += 1
    return count
