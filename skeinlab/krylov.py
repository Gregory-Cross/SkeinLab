"""Proposer for the rank over Q of the matchings connectivity matrix H_t (card A6-R4). Untrusted:
skeinlab.krylov_check checks everything it returns, and imports nothing from here.

Words. t is even and n = t/2. A matching is a perfect matching of the points 0..t-1, written as its partner tuple p
(p[a] is the point matched with a). H_t has one row and one column per matching, and H_t[p][q] = 1 exactly when the
union p + q is one cycle through all t points (card A4's definition), else 0. N = (t-1)!! is the number of matchings.
A Krylov vector is w_j = H^j e_0, e_0 the unit vector of the first matching.

propose(t) returns
- the matchings, in the order matchings(t) lists them;
- the rows of H_t in sparse form (starts, adj): row i lists, in adj[starts[i]:starts[i + 1]], the indices of the
  matchings q with p + q one cycle, built directly rather than by testing all N matchings;
- a polynomial q (integer coefficients, q[0] != 0) proposed so that H q(H) e_0 = 0. It is found from the Krylov
  vectors, solving for the first dependence on one representative per coset type only (the union's cycle lengths
  relative to the first matching): cheap and unproved, which is why the checker tests H q(H) e_0 = 0 on every entry.
"""
import hashlib
from array import array
from fractions import Fraction
from itertools import permutations, product


def matchings(t):
    """All perfect matchings of 0..t-1 as partner tuples, in lexicographic order of their sorted pair lists."""
    out = []

    def rec(p, free):
        if not free:
            out.append(tuple(p))
            return
        a = free[0]
        for i in range(1, len(free)):
            b = free[i]
            p[a], p[b] = b, a
            rec(p, free[1:i] + free[i + 1:])
        p[a] = p[free[0]] = -1

    rec([-1] * t, list(range(t)))
    return out


def cycle_partners(p):
    """Every matching q with p + q one cycle through all points, each once: the pairs of p in a cyclic order, the
    first pair fixed and oriented, the others permuted and oriented; q joins the end of each pair to the start of
    the next. There are 2^(n-1) (n-1)! of them."""
    t = len(p)
    pairs = sorted({(a, p[a]) for a in range(t) if a < p[a]})
    first, rest = pairs[0], pairs[1:]
    out = []
    for order in permutations(rest):
        for flips in product((0, 1), repeat=len(rest)):
            seq = [first] + [(b, a) if f else (a, b) for (a, b), f in zip(order, flips)]
            q = [0] * t
            for i in range(len(seq)):
                u, v = seq[i][1], seq[(i + 1) % len(seq)][0]
                q[u], q[v] = v, u
            out.append(tuple(q))
    return out


def adjacency(t, ms):
    """H_t in sparse form: (starts, adj), arrays of unsigned ints."""
    index = {m: i for i, m in enumerate(ms)}
    adj, starts = array("I"), array("I", [0])
    for m in ms:
        adj.extend(index[q] for q in cycle_partners(m))
        starts.append(len(adj))
    return starts, adj


def coset_type(p, q):
    """The half-lengths of the cycles of p + q, sorted descending."""
    t, seen, out = len(p), [False] * len(p), []
    for s in range(t):
        if seen[s]:
            continue
        n, a = 0, s
        while True:
            seen[a] = True
            b = p[a]
            seen[b] = True
            n += 1
            a = q[b]
            if a == s:
                break
        out.append(n)
    return tuple(sorted(out, reverse=True))


def _dependence(vecs, target):
    """Fractions c with sum_j c_j vecs[j] = target, or None (exact Gauss-Jordan elimination on short vectors)."""
    m, n = len(vecs[0]), len(vecs)
    rows = [[Fraction(vecs[j][i]) for j in range(n)] + [Fraction(target[i])] for i in range(m)]
    piv, r = [], 0
    for c in range(n):
        k = next((i for i in range(r, m) if rows[i][c] != 0), None)
        if k is None:
            continue
        rows[r], rows[k] = rows[k], rows[r]
        inv = Fraction(rows[r][c].denominator, rows[r][c].numerator)
        rows[r] = [x * inv for x in rows[r]]
        for i in range(m):
            if i != r and rows[i][c] != 0:
                f = rows[i][c]
                rows[i] = [x - f * y for x, y in zip(rows[i], rows[r])]
        piv.append(c)
        r += 1
    if any(rows[i][n] != 0 for i in range(r, m)):
        return None
    c = [Fraction(0)] * n
    for i, col in enumerate(piv):
        c[col] = rows[i][n]
    return c


def _gcd(a, b):
    while b:
        a, b = b, a % b
    return abs(a)


def annihilator(ms, starts, adj):
    """A polynomial m(x) = sum_j a_j x^j (integers, a_d > 0, coprime) with m(H) e_0 = 0 on the coset-type
    representatives, d least; then q = m if a_0 != 0, else q = m / x. Returns (q, d, number of types)."""
    N = len(ms)
    types = [coset_type(ms[0], m) for m in ms]
    keys = sorted(set(types), reverse=True)
    reps = [types.index(k) for k in keys]
    short = [[1 if r == 0 else 0 for r in reps]]
    w = [0] * N
    w[0] = 1
    while True:
        w = [sum([w[j] for j in adj[starts[i]:starts[i + 1]]]) for i in range(N)]
        target = [w[r] for r in reps]
        c = _dependence(short, target)
        if c is not None:
            break
        short.append(target)
    d = len(short)
    den = 1
    for x in c:
        den = den * x.denominator // _gcd(den, x.denominator)
    a = [-int(x * den) for x in c] + [den]
    g = 0
    for x in a:
        g = _gcd(g, x)
    a = [x // g for x in a]
    q = a if a[0] != 0 else a[1:]
    return q, d, len(keys)


def adjacency_sha256(starts, adj):
    """SHA-256 of the sparse rows as text: for each row, its indices joined by commas, one row per line."""
    h = hashlib.sha256()
    for i in range(len(starts) - 1):
        h.update((",".join(map(str, adj[starts[i]:starts[i + 1]])) + "\n").encode("ascii"))
    return h.hexdigest()


def propose(t):
    """The proposal for H_t: a dict with t, the matchings, starts, adj, q, the degree d of the annihilator, the number
    of coset types used, and the SHA-256 of the rows (adjacency_sha256)."""
    ms = matchings(t)
    starts, adj = adjacency(t, ms)
    q, d, ntypes = annihilator(ms, starts, adj)
    return {"t": t, "matchings": ms, "starts": starts, "adj": adj, "q": q, "degree": d, "types": ntypes,
            "rows_sha256": adjacency_sha256(starts, adj)}
