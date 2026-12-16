"""Track B checkers (B1-DESIGN.md sections 2 and 8). Each function reads the instance's own matrix and a finite
certificate, and returns the bound that a lemma of handoffs/B1-LEMMAS.md proves, or a refusal. This module
imports no solver or proposer (tests/test_b1.py reads its imports and refuses any), so a fault in a proposer can
only weaken a bound or get a certificate refused.

Words used here, in mathematical terms:
- refusal: the value Refused(reason); a checker never raises on a malformed certificate, it refuses it.
- potential from start s: see skeinlab/tspexact.py; here g is any sequence of 2^(n-1) * (n-1) integers.
- cut: a set S of cities with 1 <= |S| <= n - 1. An edge crosses S when exactly one end is in S; an arc leaves
  S when its tail is in S and its head is not.
Rationals in certificates are strings "p" or "p/q" read by fractions.Fraction.
"""
from fractions import Fraction
from itertools import combinations
from operator import add


class Refused:
    __slots__ = ("reason",)

    def __init__(self, reason):
        self.reason = reason

    def __repr__(self):
        return "Refused(" + repr(self.reason) + ")"


def refused(x):
    return isinstance(x, Refused)


def ceil_q(q):
    q = Fraction(q)
    return -((-q.numerator) // q.denominator)


def _rational(s):
    if type(s) is int:
        return Fraction(s)
    if not isinstance(s, str):
        raise ValueError("a rational must be written as a string")
    return Fraction(s)


def _cut(S, n):
    if not isinstance(S, (list, tuple)) or any(type(v) is not int or not 0 <= v < n for v in S):
        return None
    s = frozenset(S)
    if len(s) != len(S) or not 1 <= len(s) <= n - 1:
        return None
    return s


def check_tour(inst, tour):
    """The tour is a sequence holding each city exactly once and starting at city 0; its cost is recomputed on
    the instance's matrix (any cost a proposer reports is ignored). Returns the cost or a refusal."""
    n = inst.n
    if not isinstance(tour, (list, tuple)) or len(tour) != n or any(type(v) is not int for v in tour):
        return Refused("not a sequence of n cities")
    if sorted(tour) != list(range(n)):
        return Refused("a city is missing or repeated")
    if tour[0] != 0:
        return Refused("the tour does not start at city 0")
    c = inst.c
    return sum(c[tour[i]][tour[(i + 1) % n]] for i in range(n))


def check_potential(c, start, g):
    """Lemma L1. g is a potential from start (flat: g(S, j) at S * m + j, S a bitmask over the cities other than
    start in increasing order, m = n - 1). Checks (i) g({j}, j) <= c(start, j) and (ii) g(T, k) <= g(T - {k}, j)
    + c(j, k) for every T with |T| >= 2, k in T and j in T - {k} (an entry at a position j outside T - {k} only
    makes (ii) stricter). Returns {"path_bound": [g(V', v) for v in others], "tour_bound": min_v g(V', v) +
    c(v, start), "others": others, "inequalities": count} or a refusal."""
    n = len(c)
    others = [v for v in range(n) if v != start]
    m = n - 1
    size = 1 << m
    if len(g) != size * m or any(type(x) is not int for x in g):
        return Refused("a potential has 2^(n-1) * (n-1) integer entries")
    for j in range(m):
        if g[(1 << j) * m + j] > c[start][others[j]]:
            return Refused("(i) fails at city " + str(others[j]))
    col = [[c[others[j]][others[k]] for j in range(m)] for k in range(m)]
    for T in range(1, size):
        if not T & (T - 1):
            continue
        for k in range(m):
            if T >> k & 1:
                prev = T ^ (1 << k)
                if g[T * m + k] > min(map(add, g[prev * m:prev * m + m], col[k])):
                    return Refused("(ii) fails at T = " + str(T) + ", k = " + str(others[k]))
    full = (size - 1) * m
    pb = [g[full + j] for j in range(m)]
    return {"path_bound": pb, "tour_bound": min(pb[j] + c[others[j]][start] for j in range(m)), "others": others,
            "inequalities": m + (m * (m - 1) * (1 << (m - 2)) if m >= 2 else 0)}


def check_potential_naive(c, start, g):
    """The same check as check_potential, written as one loop over every inequality of L1 (used by the tests to
    cross-check check_potential on small n). Returns the tour bound or a refusal."""
    n = len(c)
    others = [v for v in range(n) if v != start]
    m = n - 1
    size = 1 << m
    if len(g) != size * m or any(type(x) is not int for x in g):
        return Refused("bad length")
    for j in range(m):
        if g[(1 << j) * m + j] > c[start][others[j]]:
            return Refused("(i)")
    for S in range(1, size):
        for j in range(m):
            if not S >> j & 1:
                continue
            for k in range(m):
                if S >> k & 1:
                    continue
                if g[(S | 1 << k) * m + k] > g[S * m + j] + c[others[j]][others[k]]:
                    return Refused("(ii)")
    full = (size - 1) * m
    return min(g[full + j] + c[others[j]][start] for j in range(m))


def two_neighbour(inst):
    """Lemma L5. Symmetric: (sum over v of the two cheapest edges at v) / 2. Asymmetric: the larger of the sum
    of the least outgoing arcs and the sum of the least incoming arcs. Recomputed; no certificate."""
    c, n = inst.c, inst.n
    if inst.symmetric:
        return Fraction(sum(sum(sorted(c[v][u] for u in range(n) if u != v)[:2]) for v in range(n)), 2)
    out = sum(min(c[v][u] for u in range(n) if u != v) for v in range(n))
    inn = sum(min(c[u][v] for u in range(n) if u != v) for v in range(n))
    return Fraction(max(out, inn))


def reduced_costs_sym(inst, cert):
    """The parts of an L2 certificate {"pi", "cuts", "mu"}: (pi, cuts, mu, r) with r[(u, v)] = c(u, v) - pi_u -
    pi_v - sum of mu_S over the cuts S that (u, v) crosses; or a refusal."""
    n, c = inst.n, inst.c
    try:
        pi = [_rational(x) for x in cert["pi"]]
        mu = [_rational(x) for x in cert["mu"]]
        cuts = [_cut(S, n) for S in cert["cuts"]]
    except (KeyError, TypeError, ValueError, ZeroDivisionError):
        return Refused("malformed certificate")
    if len(pi) != n or len(mu) != len(cuts):
        return Refused("wrong number of multipliers")
    if any(S is None for S in cuts):
        return Refused("a cut must be a set of distinct cities with 1 <= |S| <= n - 1")
    if any(x < 0 for x in mu):
        return Refused("a cut multiplier is negative")
    r = {}
    for u, v in combinations(range(n), 2):
        r[(u, v)] = c[u][v] - pi[u] - pi[v] - sum((mu[i] for i, S in enumerate(cuts) if (u in S) != (v in S)),
                                                  Fraction(0))
    return pi, cuts, mu, r


def check_subtour_cert(inst, cert):
    """Lemma L2 (symmetric). Every tour costs at least 2 sum pi + 2 sum mu + sum_e min(0, r_e). Returns
    {"bound", "r"} or a refusal. With no cuts this is the degree bound."""
    if not inst.symmetric:
        return Refused("L2 is for symmetric instances")
    parts = reduced_costs_sym(inst, cert)
    if refused(parts):
        return parts
    pi, cuts, mu, r = parts
    L = 2 * sum(pi, Fraction(0)) + 2 * sum(mu, Fraction(0)) + sum((x for x in r.values() if x < 0), Fraction(0))
    return {"bound": L, "r": r}


def check_asym_cert(inst, cert):
    """Lemma L2a (asymmetric). Certificate {"alpha", "beta", "cuts", "mu"}: every tour costs at least sum alpha +
    sum beta + sum mu + sum_a min(0, r_a), r_a = c_a - alpha_tail - beta_head - sum of mu_S over the cuts S that a
    leaves. With no cuts this is the assignment bound. Returns {"bound", "r"} or a refusal."""
    n, c = inst.n, inst.c
    try:
        al = [_rational(x) for x in cert["alpha"]]
        be = [_rational(x) for x in cert["beta"]]
        mu = [_rational(x) for x in cert["mu"]]
        cuts = [_cut(S, n) for S in cert["cuts"]]
    except (KeyError, TypeError, ValueError, ZeroDivisionError):
        return Refused("malformed certificate")
    if len(al) != n or len(be) != n or len(mu) != len(cuts):
        return Refused("wrong number of multipliers")
    if any(S is None for S in cuts):
        return Refused("a cut must be a set of distinct cities with 1 <= |S| <= n - 1")
    if any(x < 0 for x in mu):
        return Refused("a cut multiplier is negative")
    r = {}
    for u in range(n):
        for v in range(n):
            if u != v:
                r[(u, v)] = c[u][v] - al[u] - be[v] - sum((mu[i] for i, S in enumerate(cuts) if u in S and v not in S),
                                                          Fraction(0))
    L = sum(al, Fraction(0)) + sum(be, Fraction(0)) + sum(mu, Fraction(0)) + sum((x for x in r.values() if x < 0),
                                                                                  Fraction(0))
    return {"bound": L, "r": r}


def check_one_tree(inst, cert):
    """Lemma L3b. Certificate {"p": integers, "D": integer >= 1}. With c'(u, v) = D c(u, v) + p_u + p_v, every
    tour costs at least (least 1-tree of c' - 2 sum p) / D; the least 1-tree (a spanning tree on the cities other
    than 0 plus the two cheapest edges at 0) is recomputed with Kruskal's algorithm. Returns the bound."""
    if not inst.symmetric:
        return Refused("L3b is for symmetric instances")
    n, c = inst.n, inst.c
    p, D = cert.get("p"), cert.get("D")
    if type(D) is not int or D < 1 or not isinstance(p, list) or len(p) != n or any(type(x) is not int for x in p):
        return Refused("malformed certificate")
    w = {(u, v): D * c[u][v] + p[u] + p[v] for u, v in combinations(range(n), 2)}
    parent = list(range(n))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    total, used = 0, 0
    for e in sorted((e for e in w if e[0] != 0), key=lambda e: (w[e], e)):
        ru, rv = find(e[0]), find(e[1])
        if ru != rv:
            parent[ru] = rv
            total += w[e]
            used += 1
    if used != n - 2:
        return Refused("no spanning tree")
    total += sum(sorted(w[(0, v)] for v in range(1, n))[:2])
    return Fraction(total - 2 * sum(p), D)


def _max_flow(n, cap, s, t):
    """Maximum flow from s to t, capacities cap[u][v] (Fractions), by depth-first augmenting paths."""
    res = [list(row) for row in cap]
    flow = Fraction(0)
    while True:
        seen = [False] * n
        parent = [None] * n
        stack = [s]
        seen[s] = True
        while stack and not seen[t]:
            u = stack.pop()
            for v in range(n):
                if not seen[v] and res[u][v] > 0:
                    seen[v] = True
                    parent[v] = u
                    stack.append(v)
        if not seen[t]:
            return flow
        b, v = None, t
        while v != s:
            u = parent[v]
            b = res[u][v] if b is None or res[u][v] < b else b
            v = u
        v = t
        while v != s:
            u = parent[v]
            res[u][v] -= b
            res[v][u] += b
            v = u
        flow += b


def _x_matrix(inst, x):
    n = len(inst.c)
    X = [[Fraction(0)] * n for _ in range(n)]
    try:
        for (u, v), val in x:
            q = _rational(val)
            if type(u) is not int or type(v) is not int or not (0 <= u < n and 0 <= v < n) or u == v or q < 0:
                return None
            if X[u][v] != 0:
                return None
            X[u][v] = q
            if inst.symmetric:
                if u > v:
                    return None
                X[v][u] = q
    except (TypeError, ValueError, ZeroDivisionError):
        return None
    return X


def check_primal(inst, x, enumerate_upto=14):
    """The primal side of an LP value. x: list of [[u, v], rational] (symmetric: u < v; asymmetric: arcs); missing
    pairs are 0. Symmetric: x >= 0, x(delta(v)) = 2 at every city, and x(delta(S)) >= 2 for every cut. Asymmetric:
    out- and in-degree 1 at every city, and x leaves every cut at least once. Cuts are checked by enumerating the
    sets that contain city 0 (n <= enumerate_upto) or by maximum flows from city 0 to every other city and back.
    Returns c.x or a refusal."""
    n, c, sym = inst.n, inst.c, inst.symmetric
    X = _x_matrix(inst, x)
    if X is None:
        return Refused("malformed primal point")
    if sym:
        if any(sum(X[v], Fraction(0)) != 2 for v in range(n)):
            return Refused("a degree is not 2")
    else:
        if any(sum(X[v], Fraction(0)) != 1 for v in range(n)):
            return Refused("an out-degree is not 1")
        if any(sum((X[u][v] for u in range(n)), Fraction(0)) != 1 for v in range(n)):
            return Refused("an in-degree is not 1")
    need = 2 if sym else 1
    if n <= enumerate_upto:
        for mask in range(1 << (n - 1)):
            S = [0] + [v + 1 for v in range(n - 1) if mask >> v & 1]
            if len(S) == n:
                continue
            inS = [False] * n
            for v in S:
                inS[v] = True
            out = sum((X[u][v] for u in S for v in range(n) if not inS[v]), Fraction(0))
            if out < need:
                return Refused("a cut is crossed less than " + str(need) + " times")
            if not sym:
                into = sum((X[v][u] for u in S for v in range(n) if not inS[v]), Fraction(0))
                if into < need:
                    return Refused("a cut is entered less than once")
    else:
        for t in range(1, n):
            if _max_flow(n, X, 0, t) < need or (not sym and _max_flow(n, X, t, 0) < need):
                return Refused("a cut is crossed too little (maximum flow from 0 to " + str(t) + ")")
    if sym:
        return sum((c[u][v] * X[u][v] for u, v in combinations(range(n), 2)), Fraction(0))
    return sum((c[u][v] * X[u][v] for u in range(n) for v in range(n) if u != v), Fraction(0))


def fixings(inst, L, r, U):
    """Lemma L3c. For a checked L2 or L2a bound L with reduced costs r and a checked tour of cost U: every tour
    that uses e costs at least ceil(L + max(0, r_e)), every tour that avoids it at least ceil(L + max(0, -r_e))
    (integer costs, L3a). Returns {e: (use_bound, avoid_bound, status)}, status "excluded" when use_bound > U,
    "required" when avoid_bound > U, else None (equality fixes nothing)."""
    out = {}
    for e, re in r.items():
        lu = ceil_q(L + max(Fraction(0), re))
        la = ceil_q(L + max(Fraction(0), -re))
        out[e] = (lu, la, "excluded" if lu > U else ("required" if la > U else None))
    return out
