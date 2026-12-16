"""Track B instances: integer matrices on n cities, the census families, and relabelling (B1-DESIGN.md section 3).

Words used here, in mathematical terms:
- instance: a pair (n, c), cities V = {0, ..., n-1} with n >= 3 and an integer matrix c on V x V with c(v, v) = 0;
  symmetric when c(u, v) = c(v, u); metric when symmetric and c(u, w) <= c(u, v) + c(v, w). Its id is
  "tsp:" + SHA-256 of the canonical JSON of {"n", "c", "symmetric"}. Generator data are provenance only.
- hash rule: an integer drawn from the SHA-256 of the canonical JSON of a list naming the generator, its
  parameters and the index (no random module); hv(mod, ...) is that integer modulo mod.
- relabelling: for a permutation p of V, the instance c'(i, j) = c(p(i), p(j)).
- isomorphic: one instance is a relabelling of the other.

Every family returns its matrix with its city labels shuffled by the hash rule, so that no family shows its
structure through the order of labels, except the four-city control (its figures name the cities).
"""
from collections import namedtuple
from itertools import combinations

from .census import burnside_count, enumerate_census
from .util import canonical_json, sha256_hex, sha256_of_obj

Instance = namedtuple("Instance", "n c symmetric")
GENERATOR_VERSION = "b1-generators-1"


def make_instance(c, symmetric):
    n = len(c)
    if n < 3 or any(len(row) != n for row in c):
        raise ValueError("an instance needs a square matrix on at least 3 cities")
    if any(c[v][v] != 0 for v in range(n)):
        raise ValueError("c(v, v) must be 0")
    if any(type(x) is not int for row in c for x in row):
        raise ValueError("costs must be integers")
    if symmetric and not is_symmetric(c):
        raise ValueError("matrix declared symmetric is not")
    return Instance(n, tuple(tuple(row) for row in c), bool(symmetric))


def instance_body(inst):
    return {"n": inst.n, "c": [list(r) for r in inst.c], "symmetric": inst.symmetric}


def instance_id(inst):
    return "tsp:" + sha256_of_obj(instance_body(inst))


def hv(mod, *parts):
    return int(sha256_hex(canonical_json(list(parts))), 16) % mod


def isqrt(m):
    """Floor of the square root of a non-negative integer (Newton's method on integers)."""
    if m < 0:
        raise ValueError("isqrt of a negative number")
    if m < 2:
        return m
    x = 1 << ((m.bit_length() + 1) >> 1)
    while True:
        y = (x + m // x) >> 1
        if y >= x:
            return x
        x = y


def ceil_sqrt(m):
    """Least integer r with r * r >= m, for m >= 0."""
    if m == 0:
        return 0
    return isqrt(m - 1) + 1


def is_symmetric(c):
    n = len(c)
    return all(c[i][j] == c[j][i] for i in range(n) for j in range(i + 1, n))


def is_metric(c):
    n = len(c)
    if not is_symmetric(c):
        return False
    return all(c[i][j] <= c[i][k] + c[k][j] for i in range(n) for j in range(n) for k in range(n))


def relabel(c, p):
    n = len(c)
    return [[c[p[i]][p[j]] for j in range(n)] for i in range(n)]


def shuffle_perm(n, *key):
    """A permutation of range(n) by the hash rule: the cities sorted by the hash of (key, city)."""
    return sorted(range(n), key=lambda i: sha256_hex(canonical_json(list(key) + ["perm", i])))


def _points_matrix(pts):
    n = len(pts)
    return [[0 if i == j else ceil_sqrt((pts[i][0] - pts[j][0]) ** 2 + (pts[i][1] - pts[j][1]) ** 2)
             for j in range(n)] for i in range(n)]


def _sym_matrix(n, f):
    c = [[0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i + 1, n):
            c[i][j] = c[j][i] = f(i, j)
    return c


def gen_euc(salt, n, idx):
    """F1: integer points in [0, 100]^2; c = ceil(Euclidean distance), exact."""
    return _points_matrix([(hv(101, salt, "F1", n, idx, i, "x"), hv(101, salt, "F1", n, idx, i, "y"))
                           for i in range(n)])


def gen_circle(salt, n, idx, R=45, J=3):
    """F2: rational points on the circle of radius R about (50, 50), x = R(q^2 - p^2)/(q^2 + p^2),
    y = +-2Rpq/(q^2 + p^2) with hash-chosen p in [0, 20], q in [1, 20] and sign; each coordinate floored to an
    integer, then moved by a jitter in [-J, J]; then as F1."""
    pts = []
    for i in range(n):
        p = hv(21, salt, "F2", n, idx, i, "p")
        q = 1 + hv(20, salt, "F2", n, idx, i, "q")
        s = 1 if hv(2, salt, "F2", n, idx, i, "s") else -1
        d = q * q + p * p
        x = (R * (q * q - p * p)) // d
        y = (s * 2 * R * p * q) // d
        pts.append((50 + x + hv(2 * J + 1, salt, "F2", n, idx, i, "jx") - J,
                    50 + y + hv(2 * J + 1, salt, "F2", n, idx, i, "jy") - J))
    return _points_matrix(pts)


def gen_clustered(salt, n, idx, r=8):
    """F3: 2 to 4 centres in [10, 90]^2; each city at a hash-chosen centre plus an offset in [-r, r]^2."""
    k = 2 + hv(3, salt, "F3", n, idx, "k")
    centres = [(10 + hv(81, salt, "F3", n, idx, "c", t, "x"), 10 + hv(81, salt, "F3", n, idx, "c", t, "y"))
               for t in range(k)]
    pts = []
    for i in range(n):
        cx, cy = centres[hv(k, salt, "F3", n, idx, i, "which")]
        pts.append((cx + hv(2 * r + 1, salt, "F3", n, idx, i, "ox") - r,
                    cy + hv(2 * r + 1, salt, "F3", n, idx, i, "oy") - r))
    return _points_matrix(pts)


def gen_uniform(salt, n, idx):
    """F4: c(u, v) uniform in [1, 100], symmetric."""
    return _sym_matrix(n, lambda i, j: 1 + hv(100, salt, "F4", n, idx, i, j))


def gen_band(salt, n, idx):
    """F5: c(u, v) in [50, 100], symmetric (metric: any two weights sum to at least 100)."""
    return _sym_matrix(n, lambda i, j: 50 + hv(51, salt, "F5", n, idx, i, j))


def gen_w12(salt, n, idx):
    """F6: c(u, v) in {1, 2}, symmetric (metric)."""
    return _sym_matrix(n, lambda i, j: 1 + hv(2, salt, "F6", n, idx, i, j))


def gen_small(salt, n, idx):
    """F7: c(u, v) in [1, 4], symmetric."""
    return _sym_matrix(n, lambda i, j: 1 + hv(4, salt, "F7", n, idx, i, j))


def gen_asym(salt, n, idx):
    """F8: c(u, v) in [1, 100] for each ordered pair."""
    return [[0 if i == j else 1 + hv(100, salt, "F8", n, idx, i, j) for j in range(n)] for i in range(n)]


# id: (name, generator, symmetric, metric by construction)
FAMILIES = {
    "F1": ("euc-ceil", gen_euc, True, True),
    "F2": ("circle", gen_circle, True, True),
    "F3": ("clustered", gen_clustered, True, True),
    "F4": ("unif-sym", gen_uniform, True, False),
    "F5": ("band", gen_band, True, True),
    "F6": ("w12", gen_w12, True, True),
    "F7": ("small-range", gen_small, True, False),
    "F8": ("asym", gen_asym, False, False),
}


def family_instance(fam, salt, n, idx):
    name, gen, sym, _ = FAMILIES[fam]
    c = gen(salt, n, idx)
    p = shuffle_perm(n, salt, fam, n, idx)
    return make_instance(relabel(c, p), sym)


def metric_closure(c):
    n = len(c)
    d = [list(row) for row in c]
    for k in range(n):
        for i in range(n):
            for j in range(n):
                if d[i][k] + d[k][j] < d[i][j]:
                    d[i][j] = d[i][k] + d[k][j]
    return d


def h1_matrix(m, tri=2):
    """H1: two triangles {a1, a2, a3}, {b1, b2, b3} of weight-tri edges, a_i joined to b_i by a path of m inner
    cities with unit edges (m = 0: a direct unit edge); c is the shortest-path closure. n = 6 + 3m. Cities:
    a_i = i, b_i = 3 + i, the inner cities of path i are 6 + i*m .. 6 + i*m + m - 1 (before shuffling)."""
    n = 6 + 3 * m
    big = 1 + n * (tri + 1)
    c = [[0 if i == j else big for j in range(n)] for i in range(n)]

    def edge(u, v, w):
        c[u][v] = c[v][u] = w
    for (u, v) in ((0, 1), (1, 2), (0, 2), (3, 4), (4, 5), (3, 5)):
        edge(u, v, tri)
    for i in range(3):
        path = [i] + [6 + i * m + t for t in range(m)] + [3 + i]
        for u, v in zip(path, path[1:]):
            edge(u, v, 1)
    return metric_closure(c)


def h1_instance(salt, m):
    c = h1_matrix(m)
    return make_instance(relabel(c, shuffle_perm(len(c), salt, "H1", m)), True)


FOUR_CITY_EDGES = ((0, 1, 4), (2, 3, 4), (0, 3, 3), (1, 2, 3), (0, 2, 5), (1, 3, 5))   # A=0 B=1 C=2 D=3
FOUR_CITY_TOURS = ((0, 1, 2, 3), (0, 2, 1, 3), (0, 1, 3, 2))   # perimeter ABCD, ACBD, ABDC


def four_city(lam, on="AB"):
    """C1 (D:2373-2383): AB 4, CD 4, AD 3, BC 3, AC 5, BD 5, and the penalty lam added to AB (or, moved, to BC).
    Labels are not shuffled: the figures name the cities."""
    c = [[0] * 4 for _ in range(4)]
    for u, v, w in FOUR_CITY_EDGES:
        c[u][v] = c[v][u] = w
    u, v = (0, 1) if on == "AB" else (1, 2)
    c[u][v] += lam
    c[v][u] += lam
    return make_instance(c, True)


def relabelled_copy(inst, salt, tag):
    p = shuffle_perm(inst.n, salt, "C2", tag)
    return make_instance(relabel(inst.c, p), inst.symmetric), p


# ---------------------------------------------------------------------------------------------------------
# Isomorphism up to relabelling (deduplication of the census)

def invariant(inst):
    rows = tuple(sorted(tuple(sorted(r)) for r in inst.c))
    if inst.symmetric:
        return (inst.n, True, rows)
    cols = tuple(sorted(tuple(sorted(inst.c[i][j] for i in range(inst.n))) for j in range(inst.n)))
    return (inst.n, False, rows, cols)


def isomorphic(a, b):
    """An exact search for a permutation p with b.c[i][j] = a.c[p(i)][p(j)] (backtracking, rows matched by
    their sorted multisets)."""
    if a.n != b.n or a.symmetric != b.symmetric or invariant(a) != invariant(b):
        return False
    n = a.n
    ka = [tuple(sorted(r)) for r in a.c]
    kb = [tuple(sorted(r)) for r in b.c]
    p = [None] * n
    used = [False] * n

    def rec(i):
        if i == n:
            return True
        for x in range(n):
            if used[x] or ka[x] != kb[i]:
                continue
            if all(a.c[x][p[j]] == b.c[i][j] and a.c[p[j]][x] == b.c[j][i] for j in range(i)):
                used[x] = True
                p[i] = x
                if rec(i + 1):
                    return True
                used[x] = False
        return False
    return rec(0)


def dedupe(items):
    """items: list of (key, inst). Returns (kept, dropped): the first of each isomorphism class is kept;
    dropped lists (key, key of the kept instance it repeats)."""
    by_inv = {}
    kept, dropped = [], []
    for key, inst in items:
        inv = invariant(inst)
        twin = next((k for k, other in by_inv.get(inv, []) if isomorphic(other, inst)), None)
        if twin is None:
            by_inv.setdefault(inv, []).append((key, inst))
            kept.append((key, inst))
        else:
            dropped.append((key, twin))
    return kept, dropped


# ---------------------------------------------------------------------------------------------------------
# The F6 census at small n: up to relabelling an F6 instance is the graph of its weight-1 edges

def f6_census(n):
    """Every graph on exactly n vertices up to isomorphism (census.enumerate_census with k = 0), each as the
    F6 instance c = 1 on its edges and 2 elsewhere; with the Burnside count of the same classes."""
    graphs = [g for g in enumerate_census(0, n) if g.n == n]
    count = burnside_count(0, n) - burnside_count(0, n - 1)
    out = []
    for g in graphs:
        es = set(g.edges)
        c = _sym_matrix(n, lambda i, j: 1 if (i, j) in es else 2)
        out.append((g, make_instance(c, True)))
    return out, count


def edges_of(n, symmetric):
    if symmetric:
        return list(combinations(range(n), 2))
    return [(u, v) for u in range(n) for v in range(n) if u != v]
