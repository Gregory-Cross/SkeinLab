"""Track A identity search over local edits (PLAN.md section 3, milestone A3).

Words used here, in mathematical terms:
- instance: a simple graph G on vertices 0..n-1 with the marked ordered pair (u, v) = (0, 1),
  taken up to isomorphism fixing u and v pointwise. It is exactly a boundaried graph with k = 2
  (census.enumerate_census(2, n)); it is an edge instance if uv is an edge, else a non-edge
  instance. Fixing u and v pointwise (not as a set) makes "delete u" and "delete v" two
  well-defined columns; an isomorphism swapping u and v maps an instance to another instance
  with those two columns swapped.
- edit: one of the seven multigraphs in EDITS, built from an instance.
- identity: integer coefficients c_1..c_7, one per edit, with sum_j c_j f(edit_j(G)) = 0 for
  every instance G of one class. The identities on a finite set of instances are the rational
  nullspace of the matrix A (rows: instances; columns: the seven edit values of f).
- circuit: an identity whose support (set of nonzero coefficients) is minimal: no nonzero
  identity has a strictly smaller support. Up to scale there is one identity per circuit
  support, and the circuits span the nullspace. They are the sparsest identities.

The search is exhaustive over all 127 nonempty column supports (a 7-column matrix), so the
budget is the whole space, not a sample: every circuit is found. Nothing here names any known
identity; the search sees only the value matrix.
"""
from itertools import combinations, permutations

from .census import enumerate_census
from .graphs import BGraph, MGraph, make_mgraph
from .linalg_check import bareiss_det_int

EDIT_NAMES = {
    "edge": ("G", "G-e", "G/e kept", "G/e merged", "G-u-v", "G-u", "G-v"),
    "non-edge": ("G", "G+e", "G/e kept", "G/e merged", "G-u-v", "G-u", "G-v"),
}
EDIT_CONVENTIONS = (
    "e = uv with (u, v) = (0, 1). G-e: delete the edge (edge instances). G+e: add the edge (non-edge "
    "instances). G/e kept: identify u and v (for an edge instance, after deleting e), keeping every other "
    "edge, so edges from u and v to a common neighbour become two parallel edges; no loops arise. "
    "G/e merged: the same, with parallel edges merged into one (a simple graph). G-u-v, G-u, G-v: delete "
    "those vertices with their edges. Every edit is evaluated as a loopless multigraph with the "
    "parameter's stated multigraph convention.")
INSTANCE_RULE = ("every simple graph on n vertices, 3 <= n <= n_max, with the ordered marked pair (u, v) = (0, 1), "
                 "one per isomorphism class fixing u and v (census.enumerate_census(2, n_max) without n = 2, so "
                 "every edit has at least one vertex)")
HELDOUT_RULE = ("every instance on exactly n vertices, one per isomorphism class fixing (u, v) = (0, 1): each "
                "instance on n - 1 vertices (census.enumerate_census) is extended by one new interior vertex "
                "joined to every subset of the old vertices, and the results are deduplicated by the canonical "
                "form identities.canon_fixed2; every instance on n vertices arises this way (delete its last "
                "interior vertex), and the count is checked against Burnside's lemma. Sorted by (edge count, "
                "edges). With m given (a sample, used by the tests), the first m in that order")


def instance_class(g):
    return "edge" if (0, 1) in g.edges else "non-edge"


def instance_census(n_max):
    return [g for g in enumerate_census(2, n_max) if g.n >= 3]


def canon_fixed2(n, edges):
    """Canonical form of a simple graph on 0..n-1 under isomorphisms fixing 0 and 1 pointwise.

    Interior vertices are first sorted by an isomorphism invariant (adjacent to 0, adjacent to 1,
    degree, sorted neighbour degrees); the form is the lexicographically least sorted edge list
    over all orderings of the interior that respect that sorting. The set of orderings is
    determined by the isomorphism class, so the least edge list is a canonical form."""
    adj = [set() for _ in range(n)]
    for a, b in edges:
        adj[a].add(b)
        adj[b].add(a)
    key = {x: (0 in adj[x], 1 in adj[x], len(adj[x]), tuple(sorted(len(adj[y]) for y in adj[x])))
           for x in range(2, n)}
    cells = {}
    for x in range(2, n):
        cells.setdefault(key[x], []).append(x)
    groups = [cells[c] for c in sorted(cells)]
    best = None

    def orders(i):
        if i == len(groups):
            yield []
            return
        for p in permutations(groups[i]):
            for rest in orders(i + 1):
                yield list(p) + rest

    for order in orders(0):
        lab = {0: 0, 1: 1}
        for t, x in enumerate(order):
            lab[x] = t + 2
        form = tuple(sorted((min(lab[a], lab[b]), max(lab[a], lab[b])) for a, b in edges))
        if best is None or form < best:
            best = form
    return BGraph(2, n, best)


def fresh_instances(n, m=None):
    """The held-out instances under HELDOUT_RULE: every instance on exactly n vertices (or the
    first m). Called only by holdout.HeldOut.instances(...) inside look(): no value on them may be
    computed before the look."""
    base = [g for g in enumerate_census(2, n - 1) if g.n == n - 1]
    seen = set()
    for g in base:
        for mask in range(1 << (n - 1)):
            edges = list(g.edges) + [(x, n - 1) for x in range(n - 1) if mask >> x & 1]
            seen.add(canon_fixed2(n, edges))
    out = sorted(seen, key=lambda g: (len(g.edges), g.edges))
    return out if m is None else out[:m]


def edits(g):
    """The seven edits of instance g, as multigraphs, in the order of EDIT_NAMES[instance_class(g)]."""
    E = list(g.edges)
    has = (0, 1) in E
    other = [e for e in E if e != (0, 1)]
    G = MGraph(g.n, tuple(E))
    toggled = MGraph(g.n, tuple(other)) if has else make_mgraph(g.n, E + [(0, 1)])

    def cmap(x):
        return 0 if x in (0, 1) else x - 1

    kept = make_mgraph(g.n - 1, [(cmap(a), cmap(b)) for a, b in other])
    merged = MGraph(kept.n, tuple(sorted(set(kept.edges))))

    def delete(vs):
        keep = [x for x in range(g.n) if x not in vs]
        idx = {x: t for t, x in enumerate(keep)}
        return make_mgraph(len(keep), [(idx[a], idx[b]) for a, b in E if a in idx and b in idx])

    return [G, toggled, kept, merged, delete({0, 1}), delete({0}), delete({1})]


def matchings_up_to(mg, t):
    """Number of matchings with at most t edges (parallel edges distinct). Planted control only."""
    edges = list(mg.edges)

    def rec(i, used, left):
        if i == len(edges) or left == 0:
            return 1
        total = rec(i + 1, used, left)
        a, b = edges[i]
        if not (used >> a & 1) and not (used >> b & 1):
            total += rec(i + 1, used | (1 << a) | (1 << b), left - 1)
        return total

    return rec(0, 0, t)


def _gcd(a, b):
    a, b = abs(a), abs(b)
    while b:
        a, b = b, a % b
    return a


def _primitive(v):
    g = 0
    for x in v:
        g = _gcd(g, x)
    if g > 1:
        v = [x // g for x in v]
    first = next((x for x in v if x), 0)
    return [-x for x in v] if first < 0 else v


def row_basis(rows):
    """An integer echelon basis of the row space (fraction-free elimination, rows kept primitive)."""
    basis = []
    ncols = len(rows[0]) if rows else 0
    for r in rows:
        r = list(r)
        for p, b in basis:
            if r[p]:
                a, c = b[p], r[p]
                r = _primitive([a * x - c * y for x, y in zip(r, b)])
        piv = next((j for j, x in enumerate(r) if x), None)
        if piv is not None:
            basis.append((piv, _primitive(r)))
            if len(basis) == ncols:
                break
    return [b for _, b in basis]


def _null_vector(B, S):
    """For B restricted to columns S of rank |S| - 1: the primitive null vector on S (cofactors)."""
    M = row_basis([[b[j] for j in S] for b in B])
    s = len(S)
    if len(M) != s - 1:
        return None
    v = []
    for j in range(s):
        minor = [[row[t] for t in range(s) if t != j] for row in M]
        d = bareiss_det_int(minor) if minor else 1
        v.append(d if j % 2 == 0 else -d)
    return _primitive(v)


def search(rows):
    """All circuits of the integer matrix `rows` (instances x 7 edit values).

    Returns (rank, circuits, basis) where circuits is a list of (support tuple, coefficient list
    on the support), ordered by (support size, support), and basis is the list of indices into
    circuits of a greedy basis of the nullspace (sparsest first)."""
    ncols = len(rows[0])
    B = row_basis(rows)
    rank = len(B)
    circuits = []
    for size in range(1, ncols + 1):
        for S in combinations(range(ncols), size):
            v = _null_vector(B, S) if B else ([1] if size == 1 else None)
            if v is None or not all(v):
                continue
            # minimal support: v has full support on S and the null space on S is one-dimensional
            circuits.append((S, v))
    chosen, span = [], []
    for idx, (S, v) in enumerate(circuits):
        full = [0] * ncols
        for j, c in zip(S, v):
            full[j] = c
        if len(row_basis(span + [full])) > len(row_basis(span)) if span else True:
            span.append(full)
            chosen.append(idx)
        if len(span) == ncols - rank:
            break
    return rank, circuits, chosen


def full_vector(S, coeffs, ncols):
    v = [0] * ncols
    for j, c in zip(S, coeffs):
        v[j] = c
    return v


def failures_of(rows, vector):
    """Indices of rows where sum_j vector[j] * row[j] != 0 (direct exact check)."""
    return [i for i, r in enumerate(rows) if sum(c * x for c, x in zip(vector, r)) != 0]


def in_span(vectors, v):
    if not vectors:
        return not any(v)
    return len(row_basis(vectors + [v])) == len(row_basis(vectors))


def identity_text(symbol, names, vector):
    """Readable form, e.g. "f(G) - f(G-e) + f(G/e kept) = 0"."""
    terms = []
    for c, name in zip(vector, names):
        if not c:
            continue
        mag = "" if abs(c) == 1 else str(abs(c)) + " "
        sign = "-" if c < 0 else "+"
        terms.append((sign, mag + symbol + "(" + name + ")"))
    if not terms:
        return "0 = 0"
    first_sign, first = terms[0]
    out = ("-" if first_sign == "-" else "") + first
    for sign, t in terms[1:]:
        out += " " + sign + " " + t
    return out + " = 0"
