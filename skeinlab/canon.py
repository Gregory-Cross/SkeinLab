"""Canonical forms.

canon_bgraph: canonical form of a boundaried simple graph under isomorphisms that fix every
boundary vertex. Brute force: the lexicographically least sorted edge list over all
permutations of the interior vertices. Exact; used for the census (at most 4 interior
vertices here, so at most 24 permutations).

canon_mgraph: canonical form of a loopless multigraph with no labels (used for the
random-control parameter, whose value must depend only on the isomorphism class of the glued
graph). Method: split into connected components; for each component, an
individualisation-refinement search over all leaves (no automorphism pruning except twin
pruning, below); take the least adjacency code; then sort the component codes. Exact because:
(1) refinement and target-cell choice depend only on the ordered partition and the
multiplicity matrix, so the leaf set is isomorphism-equivariant; (2) twin pruning skips only
subtrees that are images of a kept subtree under a transposition (u v) that is an automorphism
fixing every individualised vertex, so the skipped leaves have the same codes. Cross-checked
against brute force (brute_canon_mgraph) in tests/test_canon_census.py.
"""
from itertools import permutations

from .graphs import BGraph, MGraph, adjacency_masks, components, mult_matrix


def canon_bgraph(k, n, edges):
    best = None
    interior = list(range(k, n))
    for perm in permutations(interior):
        relabel = list(range(k)) + list(perm)
        cand = []
        for u, v in edges:
            a, b = relabel[u], relabel[v]
            cand.append((a, b) if a < b else (b, a))
        cand = tuple(sorted(cand))
        if best is None or cand < best:
            best = cand
    if best is None:
        best = tuple(sorted(edges))
    return BGraph(k, n, best)


def _refine(cells, M):
    while True:
        new_cells = []
        for cell in cells:
            if len(cell) == 1:
                new_cells.append(cell)
                continue
            groups = {}
            for v in cell:
                sig = tuple(sum(M[v][w] for w in c) for c in cells)
                groups.setdefault(sig, []).append(v)
            for sig in sorted(groups):
                new_cells.append(groups[sig])
        if len(new_cells) == len(cells):
            return new_cells
        cells = new_cells


def _are_twins(M, u, v):
    for w in range(len(M)):
        if w != u and w != v and M[u][w] != M[v][w]:
            return False
    return True


def _canon_connected(M):
    s = len(M)
    best = [None]

    def rec(cells):
        cells = _refine(cells, M)
        target = None
        for i, cell in enumerate(cells):
            if len(cell) > 1:
                target = i
                break
        if target is None:
            order = [c[0] for c in cells]
            code = tuple(M[order[a]][order[b]] for a in range(s) for b in range(a + 1, s))
            if best[0] is None or code < best[0]:
                best[0] = code
            return
        cell = cells[target]
        reps = []
        for v in cell:
            if not any(_are_twins(M, v, r) for r in reps):
                reps.append(v)
        for v in reps:
            rest = [w for w in cell if w != v]
            rec(cells[:target] + [[v], rest] + cells[target + 1:])

    rec([list(range(s))])
    return best[0]


def canon_mgraph(g):
    """Canonical MGraph isomorphic to g (vertex labels forgotten)."""
    M = mult_matrix(g)
    adj = adjacency_masks(g)
    parts = []
    for comp in components(g.n, adj):
        sub = [[M[a][b] for b in comp] for a in comp]
        parts.append((len(comp), _canon_connected(sub)))
    parts.sort()
    edges = []
    off = 0
    for s, code in parts:
        idx = 0
        for a in range(s):
            for b in range(a + 1, s):
                edges.extend([(off + a, off + b)] * code[idx])
                idx += 1
        off += s
    return MGraph(g.n, tuple(sorted(edges)))


def brute_canon_mgraph(g):
    """Reference canonical code by brute force over all n! relabellings (small n only)."""
    M = mult_matrix(g)
    n = g.n
    best = None
    for perm in permutations(range(n)):
        code = tuple(M[perm[a]][perm[b]] for a in range(n) for b in range(a + 1, n))
        if best is None or code < best:
            best = code
    return (n, best)
