"""The census of boundaried graphs.

census(k, n_max): every simple graph on n vertices for n = k..n_max whose vertices 0..k-1 are
the boundary (labels 1..k), one per isomorphism class fixing the boundary labels. Produced by
running over every edge subset of K_n for each n and keeping the canonical form
(canon.canon_bgraph); the list is sorted by (n, number of edges, edge list). Graphs with
isolated interior vertices are included; graphs with different n are different objects.

burnside_count(k, n_max): the same number computed independently, by Burnside's lemma over
the permutations of the interior vertices acting on the vertex pairs. Used as the coverage
cross-check recorded on the census claim.
"""
from itertools import combinations, permutations

from .canon import canon_bgraph
from .util import sha256_of_obj

GENERATOR = ("all simple graphs on n vertices, n = k..n_max; vertices 0..k-1 are boundary with "
             "labels 1..k; one per isomorphism class fixing the boundary labels; canonical form "
             "= lexicographically least sorted edge list over permutations of the interior "
             "vertices; sorted by (n, edge count, edge list)")


def enumerate_census(k, n_max):
    """k = 0 (card B1-build) gives plain graphs: no boundary, isomorphism over all vertices. It visits each
    class once by marking orbits (_classes_by_orbit), since running canon_bgraph on every edge subset would
    cost n! permutations per subset; the canonical forms are canon_bgraph's, so the result is the same set."""
    if k < 0 or n_max < k:
        raise ValueError("need 0 <= k <= n_max")
    if k == 0:
        found = set()
        for n in range(0, n_max + 1):
            found.update(_classes_by_orbit(0, n))
        return sorted(found, key=lambda g: (g.n, len(g.edges), g.edges))
    found = set()
    for n in range(k, n_max + 1):
        pairs = list(combinations(range(n), 2))
        for mask in range(1 << len(pairs)):
            edges = tuple(pairs[i] for i in range(len(pairs)) if mask >> i & 1)
            found.add(canon_bgraph(k, n, edges))
    return sorted(found, key=lambda g: (g.n, len(g.edges), g.edges))


def _classes_by_orbit(k, n):
    """One canonical form (canon_bgraph) per isomorphism class of graphs on exactly n vertices whose vertices
    0..k-1 are fixed: edge subsets (bitmasks over the pairs of K_n) are visited in increasing order; one not yet
    marked starts a new class, and its whole orbit under the permutations of the interior vertices is marked."""
    pairs = list(combinations(range(n), 2))
    index = {p: i for i, p in enumerate(pairs)}
    maps = []
    for perm in permutations(range(k, n)):
        img = list(range(k)) + list(perm)
        maps.append([index[(img[a], img[b]) if img[a] < img[b] else (img[b], img[a])] for a, b in pairs])
    seen = bytearray(1 << len(pairs))
    out = []
    for mask in range(1 << len(pairs)):
        if seen[mask]:
            continue
        bits = [i for i in range(len(pairs)) if mask >> i & 1]
        for pm in maps:
            im = 0
            for i in bits:
                im |= 1 << pm[i]
            seen[im] = 1
        out.append(canon_bgraph(k, n, tuple(pairs[i] for i in bits)))
    return out


def burnside_count(k, n_max):
    total = 0
    for n in range(k, n_max + 1):
        pairs = list(combinations(range(n), 2))
        index = {p: i for i, p in enumerate(pairs)}
        orbit_sum = 0
        group_order = 0
        for perm in permutations(range(k, n)):
            group_order += 1
            img = list(range(k)) + list(perm)
            seen = [False] * len(pairs)
            cycles = 0
            for i, (u, v) in enumerate(pairs):
                if seen[i]:
                    continue
                cycles += 1
                j = i
                while not seen[j]:
                    seen[j] = True
                    a, b = pairs[j]
                    a, b = img[a], img[b]
                    j = index[(a, b) if a < b else (b, a)]
            orbit_sum += 1 << cycles
        if group_order == 0:
            group_order = 1
        q, r = divmod(orbit_sum, group_order)
        if r:
            raise ArithmeticError("Burnside sum not divisible; bug")
        total += q
    return total


def census_record(k, n_max, graphs):
    body = {
        "generator": GENERATOR,
        "k": k,
        "n_max": n_max,
        "graphs": [[g.n, [list(e) for e in g.edges]] for g in graphs],
    }
    rec = dict(body)
    rec["count"] = len(graphs)
    rec["sha256"] = sha256_of_obj(body)
    return rec


def census_id(rec):
    return "census:k=" + str(rec["k"]) + ",n<=" + str(rec["n_max"]) + ":" + rec["sha256"]


FRESH_RULE = ("pieces with exactly n vertices (k boundary, n - k interior), n one more than the "
              "census allows, in which every connected component of the interior (the graph induced on "
              "the interior vertices) has an edge to the boundary; the edge subsets (bitmasks over the "
              "pairs of K_n in lexicographic order) are visited in order of SHA-256 of canonical JSON "
              "[k, n, mask], each is put in canonical form, and the first m distinct classes that "
              "qualify are kept, in that order")


def interior_components(g):
    """Components of the interior of g, each as (vertex list, meets the boundary)."""
    k, n = g.k, g.n
    adj = {v: set() for v in range(k, n)}
    touches = set()
    for a, b in g.edges:
        if a >= k and b >= k:
            adj[a].add(b)
            adj[b].add(a)
        elif a >= k:
            touches.add(a)
        elif b >= k:
            touches.add(b)
    seen, out = set(), []
    for s in range(k, n):
        if s in seen:
            continue
        comp, stack = [], [s]
        seen.add(s)
        while stack:
            x = stack.pop()
            comp.append(x)
            for y in adj[x]:
                if y not in seen:
                    seen.add(y)
                    stack.append(y)
        out.append((sorted(comp), any(x in touches for x in comp)))
    return out


def piece_class(g):
    """"floating" (an interior component misses the boundary), "one" (one interior component,
    attached) or "several" (several attached interior components: a product of smaller pieces)."""
    comps = interior_components(g)
    if not all(t for _, t in comps):
        return "floating"
    return "one" if len(comps) == 1 else "several"


def fresh_pieces(k, n, m):
    """The first m distinct boundaried graphs on exactly n vertices under FRESH_RULE.

    Called only by holdout.HeldOut.fresh(...).look(): no value on these pieces may be computed
    before the look."""
    pairs = list(combinations(range(n), 2))
    masks = sorted(range(1 << len(pairs)), key=lambda x: sha256_of_obj([k, n, x]))
    out, seen = [], set()
    for mask in masks:
        g = canon_bgraph(k, n, tuple(pairs[i] for i in range(len(pairs)) if mask >> i & 1))
        if g not in seen and piece_class(g) != "floating":
            seen.add(g)
            out.append(g)
            if len(out) == m:
                break
    return out
