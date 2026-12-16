"""Track B exact solvers (B1-DESIGN.md section 4): brute force, the Held-Karp dynamic program, the optimal tours
read off a potential (lemma L6), and the exact edge labels. These are proposers: every value they give is
claimed only after skeinlab/tspcheck.py checks it.

Words used here, in mathematical terms:
- tour: a cyclic order of the cities, written as a tuple starting at city 0. For a symmetric instance a tuple
  and its reverse are one tour; the canonical tuple has t[1] < t[-1].
- potential from start s: integers g(S, j) for every j in S, S a nonempty subset of V' = V minus {s}, stored
  flat: S is a bitmask over the list others = [v for v in V if v != s] and g(S, j) sits at index S * m + j,
  m = n - 1. An entry for j outside S is unused and holds INF.
- Held-Karp table: the potential with g(S, j) = least cost of a path s -> ... -> others[j] visiting exactly the
  cities of S (computed here as f(S, j) = min over i in S - {j} of f(S - {j}, i) + c(i, j)).
- labels: for an edge (or, asymmetric, an arc) e, a_e = least cost of a tour that uses e, b_e = least cost of a
  tour that avoids e.
"""
from array import array
from itertools import permutations
from operator import add

INF = 1 << 60


def canonical_tour(t, symmetric):
    t = tuple(t)
    k = t.index(0)
    t = t[k:] + t[:k]
    if symmetric and len(t) > 2 and t[1] > t[-1]:
        t = (0,) + tuple(reversed(t[1:]))
    return t


def tour_edges(t, symmetric):
    n = len(t)
    if symmetric:
        return [(t[i], t[(i + 1) % n]) if t[i] < t[(i + 1) % n] else (t[(i + 1) % n], t[i]) for i in range(n)]
    return [(t[i], t[(i + 1) % n]) for i in range(n)]


def tour_cost(c, t):
    n = len(t)
    return sum(c[t[i]][t[(i + 1) % n]] for i in range(n))


def brute_force(inst):
    """Every tour once (symmetric: v1 < v_{n-1}). Returns (OPT, sorted list of every optimal tour, count)."""
    c, n = inst.c, inst.n
    c0 = c[0]
    best, arg, count = None, [], 0
    for p in permutations(range(1, n)):
        if inst.symmetric and p[0] > p[-1]:
            continue
        count += 1
        w = c0[p[0]] + c[p[-1]][0]
        prev = p[0]
        for x in p[1:]:
            w += c[prev][x]
            prev = x
        if best is None or w < best:
            best, arg = w, [(0,) + p]
        elif w == best:
            arg.append((0,) + p)
    return best, sorted(arg), count


def labels_by_enumeration(inst, opt, one_optimal):
    """Exact labels by a second pass over every tour. With E* the edges of one optimal tour T*: for e not in E*,
    b_e = OPT (T* avoids e) and only a_e needs the pass; for e in E*, a_e = OPT and only b_e needs it.
    Returns {e: (a_e, b_e)} over every edge (arcs when asymmetric) and the number of tours visited."""
    c, n, sym = inst.c, inst.n, inst.symmetric
    star = set(tour_edges(one_optimal, sym))
    a, b = {}, {}
    count = 0
    for p in permutations(range(1, n)):
        if sym and p[0] > p[-1]:
            continue
        count += 1
        t = (0,) + p
        w = tour_cost(c, t)
        es = tour_edges(t, sym)
        for e in es:
            if e not in star and (e not in a or w < a[e]):
                a[e] = w
        es = set(es)
        for e in star:
            if e not in es and (e not in b or w < b[e]):
                b[e] = w
    out = {}
    for u in range(n):
        for v in range(n):
            if u == v or (sym and u > v):
                continue
            e = (u, v)
            out[e] = (opt, b.get(e)) if e in star else (a.get(e), opt)
    return out, count


def held_karp(c, start=0):
    """The Held-Karp table from start as a flat array (see the module words), and the least tour cost.
    Returns (opt, table, others, work) with work = {"dp_entries", "dp_arcs"}."""
    n = len(c)
    others = [v for v in range(n) if v != start]
    m = n - 1
    size = 1 << m
    f = array("q", [INF]) * (size * m)
    cols = [[c[others[a]][others[b]] for a in range(m)] for b in range(m)]
    for b in range(m):
        f[(1 << b) * m + b] = c[start][others[b]]
    entries = 0
    for S in range(3, size):
        if not S & (S - 1):
            continue
        base = S * m
        for b in range(m):
            if S >> b & 1:
                prev = S ^ (1 << b)
                v = min(map(add, f[prev * m:prev * m + m], cols[b]))
                f[base + b] = v if v < INF else INF
                entries += 1
    full = (size - 1) * m
    opt = min(f[full + a] + c[others[a]][start] for a in range(m))
    work = {"dp_entries": entries, "dp_arcs": m * (m - 1) * (1 << (m - 2)) if m >= 2 else 0}
    return opt, f, others, work


def walk_back(c, g, others, start, bound, cap, symmetric):
    """Lemma L6: the tours start, v1, ..., v_{n-1} whose every step is tight in the potential g and whose closing
    step attains bound: g(V', v_{n-1}) + c(v_{n-1}, start) = bound, g(S, j) = g(S - {j}, i) + c(i, j) along the
    path, and g({v1}, v1) = c(start, v1). Returns (sorted canonical tours, complete); complete is False when the
    walk stopped at cap distinct tours."""
    m = len(others)
    full = (1 << m) - 1
    found = set()
    stack = [(full, a, (a,)) for a in range(m - 1, -1, -1) if g[full * m + a] + c[others[a]][start] == bound]
    while stack:
        S, j, suf = stack.pop()
        if S == 1 << j:
            if g[S * m + j] == c[start][others[j]]:
                t = (start,) + tuple(others[x] for x in reversed(suf))
                found.add(canonical_tour(t, symmetric))
                if len(found) >= cap:
                    return sorted(found), False
            continue
        prev = S ^ (1 << j)
        target = g[S * m + j]
        cj = others[j]
        for i in range(m - 1, -1, -1):
            if prev >> i & 1 and g[prev * m + i] + c[others[i]][cj] == target:
                stack.append((prev, i, suf + (i,)))
    return sorted(found), True


def path_from_table(c, g, others, start, end_index):
    """One path start -> ... -> others[end_index] through every city, each step tight in g (the first tight
    predecessor by index); None if no tight step exists somewhere."""
    m = len(others)
    S, j = (1 << m) - 1, end_index
    rev = [others[j]]
    while S != 1 << j:
        prev = S ^ (1 << j)
        target = g[S * m + j]
        nxt = next((i for i in range(m) if prev >> i & 1 and g[prev * m + i] + c[others[i]][others[j]] == target),
                   None)
        if nxt is None:
            return None
        S, j = prev, nxt
        rev.append(others[j])
    if g[S * m + j] != c[start][others[j]]:
        return None
    return [start] + list(reversed(rev))


def label_tables(inst, opt_tour):
    """The proposals behind the exact labels (lemmas L1 and L4b; checked in run_all with tspcheck):
    - for a_e: one Held-Karp table per start s; every tour using the edge {s, v} (symmetric) or the arc v -> s
      (asymmetric) is a path s -> ... -> v closed by c(v, s), so a(e) is proposed as g_s(V', v) + c(v, s);
    - for b_e, needed only for the n edges e of one optimal tour T* (every other edge is avoided by T*): the
      table of the matrix c + M * 1_e, M = 1 + (sum of row maxima) - (sum of row minima off the diagonal), whose
      every tour that uses e costs more than every tour that avoids it.
    Returns (a_tables, b_tables): a_tables[s] = (table, others); b_tables[e] = (matrix, table, others)."""
    c, n, sym = inst.c, inst.n, inst.symmetric
    starts = range(n - 1) if sym else range(n)
    a_tables = {}
    for s in starts:
        _, g, others, _ = held_karp(c, start=s)
        a_tables[s] = (g, others)
    hi = sum(max(row) for row in c)
    lo = sum(min(c[v][u] for u in range(n) if u != v) for v in range(n))
    M = 1 + hi - lo
    b_tables = {}
    for e in tour_edges(opt_tour, sym):
        u, v = e
        cm = [list(r) for r in c]
        cm[u][v] += M
        if sym:
            cm[v][u] += M
        _, g, others, _ = held_karp(cm, start=0)
        b_tables[e] = (cm, g, others)
    return a_tables, b_tables
