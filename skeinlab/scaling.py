"""Milestone A5 (card A05): censuses by interior size, new pieces for the out-of-sample growth
check, the restricted Hamiltonian gluing table, and rank-1 factorisations.

Words used here, in mathematical terms:
- piece: a k-boundaried simple graph (graphs.BGraph); its interior size is n - k.
- layer (k, m, boundary edges allowed or not): every piece with exactly m interior vertices whose
  interior components (components of the graph induced on the interior) each have an edge to the
  boundary, one per isomorphism class fixing every boundary vertex; with or without edges among
  the boundary vertices.
- A5 census of level L: the union of the layers up to L, in layer order; each layer sorted by
  (number of edges, edge list). Every level is a prefix of the next, so each level's gluing
  table is a leading principal block of the top level's table.
- restricted piece: a piece in which every boundary vertex has degree exactly 1.
- path cover of a restricted piece G realising the perfect matching P of the boundary: an edge
  set of G in which every boundary vertex has degree 1, every interior vertex degree 2, and no
  cycle, so that it is a set of vertex-disjoint paths covering every vertex of G whose ends are
  the boundary vertices, paired as in P. A[G][P] is the number of them.

INFERENCE (stated for the report, checked entry by entry by run_all): for restricted pieces G, H
a Hamiltonian cycle of glue(G, H) meets G in a path cover of G and H in one of H, and the two
covers close into one cycle exactly when their matchings P1 + P2 form one cycle through the k
boundary points. So hamiltonian-cycles(glue(G, H)) = sum over P1, P2 of A[G][P1] H_k[P1][P2]
A[H][P2], that is T = A H_k A^t, with H_k the matchings connectivity matrix of milestone A4.
"""
from itertools import combinations, permutations

from .canon import canon_bgraph
from .census import piece_class
from .graphs import BGraph
from .util import sha256_of_obj

A5_RULE = ("layer (k, m): every simple graph with k labelled boundary vertices and exactly m interior vertices "
           "in which every connected component of the interior has an edge to the boundary, one per isomorphism "
           "class fixing every boundary vertex (canonical form canon.canon_bgraph); full layers allow any edges "
           "among the boundary vertices, the partial top layer allows none; a level is the union of the layers "
           "up to it, in layer order, each layer sorted by (edge count, edge list)")
PARTIAL_REASON = ("the partial top layer has no edges among the boundary vertices: with them it would have "
                  "2^(k(k-1)/2) times as many pieces (16,320 at k = 4, m = 2; 5,880 at k = 3, m = 3), "
                  "beyond the run-time budget. Its pieces are a subset of the full layer, so its ranks are "
                  "lower bounds on the full layer's ranks")
NEW_RULE = ("new pieces with k boundary vertices and exactly m interior vertices, any edges among the boundary "
            "vertices, every interior component meeting the boundary: for i = 0, 1, 2, ... the edge set is the "
            "bitmask int(SHA-256(canonical JSON [\"A5 new piece\", k, n, i]), base 16) mod 2^(number of pairs) over "
            "the pairs of K_n in lexicographic order; each is put in canonical form, and the first `count` distinct "
            "classes that qualify are kept, in that order, stopping after 400 * count tries")
RESTRICTED_RULE = ("every simple graph with k labelled boundary vertices and at most m interior vertices in which "
                   "every boundary vertex has degree exactly 1 and every interior component meets the boundary, one "
                   "per isomorphism class fixing every boundary vertex; sorted by (interior size, edge count, edge "
                   "list)")


def interior_size(g):
    return g.n - g.k


def _pairs(k, n, boundary_edges):
    return [p for p in combinations(range(n), 2) if boundary_edges or p[1] >= k]


def layer(k, m, boundary_edges=True):
    """(pieces of the layer, number of classes before the boundary filter)."""
    n = k + m
    pairs = _pairs(k, n, boundary_edges)
    classes = set()
    for mask in range(1 << len(pairs)):
        classes.add(canon_bgraph(k, n, tuple(pairs[i] for i in range(len(pairs)) if mask >> i & 1)))
    kept = [g for g in classes if piece_class(g) != "floating"]
    return sorted(kept, key=lambda g: (len(g.edges), g.edges)), len(classes)


def burnside_layer(k, m, boundary_edges=True):
    """Number of isomorphism classes (fixing the boundary) of all graphs on k + m vertices with
    edges only on the allowed pairs, by Burnside's lemma over the permutations of the interior."""
    n = k + m
    pairs = _pairs(k, n, boundary_edges)
    index = {p: i for i, p in enumerate(pairs)}
    total, order = 0, 0
    for perm in permutations(range(k, n)):
        order += 1
        img = list(range(k)) + list(perm)
        seen = [False] * len(pairs)
        cycles = 0
        for i in range(len(pairs)):
            if seen[i]:
                continue
            cycles += 1
            j = i
            while not seen[j]:
                seen[j] = True
                a, b = img[pairs[j][0]], img[pairs[j][1]]
                j = index[(a, b) if a < b else (b, a)]
        total += 1 << cycles
    q, r = divmod(total, order)
    if r:
        raise ArithmeticError("Burnside sum not divisible; bug")
    return q


def a5_levels(k, m_full, m_partial):
    """[(level name, m, boundary_edges)] for the levels of the A5 census at k."""
    out = [("m<=" + str(m), m, True) for m in range(m_full + 1)]
    if m_partial is not None:
        out.append(("m<=" + str(m_full) + "+" + str(m_partial) + "nb", m_partial, False))
    return out


def a5_census(k, m_full, m_partial):
    """(pieces of the top level, layers) with layers = [(level name, m, boundary_edges, pieces in
    the layer, classes before the filter, Burnside count)]."""
    pieces, layers = [], []
    for name, m, be in a5_levels(k, m_full, m_partial):
        got, classes = layer(k, m, be)
        layers.append((name, m, be, len(got), classes, burnside_layer(k, m, be)))
        pieces += got
    return pieces, layers


def new_pieces(k, m, count, salt="A5 new piece"):
    """(pieces, tries) under NEW_RULE (A6 passes its own salt in place of "A5 new piece"). Called
    only by holdout.HeldOut.a5_pieces(...).look(): no value on these pieces may be computed before
    the look."""
    n = k + m
    pairs = list(combinations(range(n), 2))
    out, seen = [], set()
    tries = 0
    while len(out) < count and tries < 400 * count:
        mask = int(sha256_of_obj([salt, k, n, tries]), 16) % (1 << len(pairs))
        tries += 1
        g = canon_bgraph(k, n, tuple(pairs[i] for i in range(len(pairs)) if mask >> i & 1))
        if g not in seen and piece_class(g) != "floating":
            seen.add(g)
            out.append(g)
    return out, tries


def restricted_census(k, m_max):
    """Every restricted piece with at most m_max interior vertices (RESTRICTED_RULE). Built
    directly: each boundary vertex is either paired with another boundary vertex by an edge or
    joined to one interior vertex; any graph on the interior; then canonical form and the filter."""
    found = set()
    for m in range(m_max + 1):
        n = k + m
        inner = list(combinations(range(k, n), 2))
        for partial in _partial_matchings(tuple(range(k))):
            matched = {x for p in partial for x in p}
            free = [b for b in range(k) if b not in matched]
            if free and m == 0:
                continue
            for choice in _product(range(k, n), len(free)):
                base = list(partial) + [(b, c) for b, c in zip(free, choice)]
                for mask in range(1 << len(inner)):
                    edges = tuple(sorted(base + [inner[i] for i in range(len(inner)) if mask >> i & 1]))
                    g = canon_bgraph(k, n, edges)
                    if piece_class(g) != "floating":
                        found.add(g)
    return sorted(found, key=lambda g: (interior_size(g), len(g.edges), g.edges))


def _partial_matchings(points):
    if not points:
        yield ()
        return
    a, rest = points[0], points[1:]
    for tail in _partial_matchings(rest):
        yield tail
    for i, b in enumerate(rest):
        for tail in _partial_matchings(rest[:i] + rest[i + 1:]):
            yield ((a, b),) + tail


def _product(values, r):
    if r == 0:
        yield ()
        return
    for v in values:
        for tail in _product(values, r - 1):
            yield (v,) + tail


def boundary_degrees(g):
    deg = [0] * g.k
    for a, b in g.edges:
        if a < g.k:
            deg[a] += 1
        if b < g.k:
            deg[b] += 1
    return deg


def path_covers(g, matchings):
    """A[g][P] for each perfect matching P of the boundary in `matchings` (see the module text)."""
    k, n = g.k, g.n
    forced = [e for e in g.edges if e[0] < k]          # every edge at a boundary vertex
    inner = [e for e in g.edges if e[0] >= k]
    index = {P: i for i, P in enumerate(matchings)}
    counts = [0] * len(matchings)
    for mask in range(1 << len(inner)):
        S = forced + [inner[i] for i in range(len(inner)) if mask >> i & 1]
        deg = [0] * n
        adj = [[] for _ in range(n)]
        for a, b in S:
            deg[a] += 1
            deg[b] += 1
            adj[a].append(b)
            adj[b].append(a)
        if any(deg[v] != 1 for v in range(k)) or any(deg[v] != 2 for v in range(k, n)):
            continue
        pairs, covered = [], set()
        for s in range(k):
            if s in covered:
                continue
            prev, x = None, s
            covered.add(s)
            while True:
                nxt = [y for y in adj[x] if y != prev]
                if not nxt:
                    break
                prev, x = x, nxt[0]
                covered.add(x)
                if x < k:
                    break
            pairs.append((s, x) if s < x else (x, s))
        if len(covered) != n:
            continue                                     # a cycle of interior vertices
        P = tuple(sorted(pairs))
        if P in index:
            counts[index[P]] += 1
    return counts


def as_bgraph(form, k):
    n, edges = form
    return BGraph(k, n, tuple(tuple(e) for e in edges))
