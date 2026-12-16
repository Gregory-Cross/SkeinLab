"""Track B proposers (B1-DESIGN.md sections 5 and 6): Lagrangian certificates from exact LPs, the 1-tree bound
with integer potentials, and tours. Nothing here is trusted: run_all claims only what skeinlab/tspcheck.py
accepts.

Words used here, in mathematical terms:
- subtour LP (symmetric): minimise sum c_e x_e over x >= 0 with x(delta(v)) = 2 at every city and
  x(delta(S)) >= 2 for the cuts S found so far (a cut row is x(delta(S)) - s_S = 2 with a surplus s_S >= 0).
  Separation adds, while the LP point violates some cut, each component of its support when the support is
  disconnected, otherwise a global minimum cut of value below 2 (Stoer-Wagner). With no cuts: the degree LP.
- asymmetric subtour LP: out- and in-degree 1 at every city and x(delta+(S)) >= 1 for the cuts found; separation
  by maximum flows from city 0 to each city and back. With no cuts: the assignment LP.
- a cut is stored as the sorted list of its cities, normalised (symmetric) to the side without city 0.
- 1-tree: a spanning tree on the cities other than 0, plus the two cheapest edges at 0.
- work: counts of named operations (pivots, rounds, cuts, minimum-cut phases, maximum flows, 1-tree
  evaluations, moves tried); no wall time.
"""
from fractions import Fraction
from itertools import combinations

from .lp import max_flow, solve, stoer_wagner
from .tspexact import canonical_tour, tour_cost


def _qs(q):
    return str(Fraction(q))


def _bits(q):
    q = Fraction(q)
    return max(abs(q.numerator).bit_length(), q.denominator.bit_length())


def subtour_lp(inst, cuts_on=True, budget=None, max_rounds=60):
    """The symmetric subtour LP (or, cuts_on False, the degree LP). Returns a dict: status ("optimal" when the
    last solve was optimal and no cut is violated, "budget" when the pivot budget ran out, "rounds" when
    max_rounds ran out), cert {"pi", "cuts", "mu"} (strings; mu clamped at 0), x (nonzero entries, status
    optimal only), value (the last solve's value, a Fraction, or None), work."""
    n, c = inst.n, inst.c
    E = list(combinations(range(n), 2))
    cuts = []
    work = {"pivots": 0, "rounds": 0, "mincut_phases": 0, "largest_bits": 0}
    status, res = None, None
    while True:
        work["rounds"] += 1
        rows, rhs = [], []
        for v in range(n):
            rows.append({j: 1 for j, e in enumerate(E) if v in e})
            rhs.append(2)
        for k, S in enumerate(cuts):
            s = set(S)
            row = {j: 1 for j, e in enumerate(E) if (e[0] in s) != (e[1] in s)}
            row[len(E) + k] = -1
            rows.append(row)
            rhs.append(2)
        cost = [c[u][v] for u, v in E] + [0] * len(cuts)
        left = None if budget is None else budget - work["pivots"]
        res = solve(rows, rhs, cost, budget=left)
        work["pivots"] += res.pivots
        if res.status != "optimal":
            status = res.status
            break
        x = res.x[:len(E)]
        work["largest_bits"] = max([work["largest_bits"]] + [_bits(v) for v in x + res.y])
        if not cuts_on:
            status = "optimal"
            break
        new = _violated_cuts(n, E, x, work)
        new = [S for S in new if S not in cuts]
        if not new:
            status = "optimal"
            break
        if work["rounds"] >= max_rounds:
            status = "rounds"
            break
        cuts.extend(new)
    work["cuts"] = len(cuts)
    y = res.y if res.y is not None else [Fraction(0)] * (n + len(cuts))
    cert = {"pi": [_qs(v) for v in y[:n]], "cuts": [list(S) for S in cuts],
            "mu": [_qs(max(Fraction(0), v)) for v in y[n:n + len(cuts)]]}
    out = {"status": status, "cert": cert, "work": work,
           "value": res.value if res.status == "optimal" else None, "x": None}
    if status == "optimal":
        out["x"] = [[[u, v], _qs(val)] for (u, v), val in zip(E, res.x[:len(E)]) if val != 0]
    return out


def _violated_cuts(n, E, x, work):
    parent = list(range(n))

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    for (u, v), val in zip(E, x):
        if val > 0:
            parent[find(u)] = find(v)
    comps = {}
    for v in range(n):
        comps.setdefault(find(v), []).append(v)
    if len(comps) > 1:
        return [_norm(S, n) for S in sorted(comps.values())]
    w = [[Fraction(0)] * n for _ in range(n)]
    for (u, v), val in zip(E, x):
        w[u][v] = w[v][u] = val
    val, side, phases = stoer_wagner(n, w)
    work["mincut_phases"] += phases
    if val < 2:
        return [_norm(sorted(side), n)]
    return []


def _norm(S, n):
    s = set(S)
    if 0 in s:
        s = set(range(n)) - s
    return tuple(sorted(s))


def asym_lp(inst, cuts_on=True, budget=None, max_rounds=60):
    """The asymmetric subtour LP (or, cuts_on False, the assignment LP). Same result shape as subtour_lp, with
    cert {"alpha", "beta", "cuts", "mu"}."""
    n, c = inst.n, inst.c
    A = [(u, v) for u in range(n) for v in range(n) if u != v]
    cuts = []
    work = {"pivots": 0, "rounds": 0, "max_flows": 0, "largest_bits": 0}
    status, res = None, None
    while True:
        work["rounds"] += 1
        rows, rhs = [], []
        for v in range(n):
            rows.append({j: 1 for j, a in enumerate(A) if a[0] == v})
            rhs.append(1)
        for v in range(n):
            rows.append({j: 1 for j, a in enumerate(A) if a[1] == v})
            rhs.append(1)
        for k, S in enumerate(cuts):
            s = set(S)
            row = {j: 1 for j, a in enumerate(A) if a[0] in s and a[1] not in s}
            row[len(A) + k] = -1
            rows.append(row)
            rhs.append(1)
        cost = [c[u][v] for u, v in A] + [0] * len(cuts)
        left = None if budget is None else budget - work["pivots"]
        res = solve(rows, rhs, cost, budget=left)
        work["pivots"] += res.pivots
        if res.status != "optimal":
            status = res.status
            break
        x = res.x[:len(A)]
        work["largest_bits"] = max([work["largest_bits"]] + [_bits(v) for v in x + res.y])
        if not cuts_on:
            status = "optimal"
            break
        cap = [[Fraction(0)] * n for _ in range(n)]
        for (u, v), val in zip(A, x):
            cap[u][v] = val
        best = None
        for t in range(1, n):
            for s_, t_ in ((0, t), (t, 0)):
                val, side = max_flow(n, cap, s_, t_)
                work["max_flows"] += 1
                if val < 1 and (best is None or val < best[0]):
                    best = (val, tuple(sorted(side)))
        if best is None or best[1] in cuts:
            status = "optimal"
            break
        if work["rounds"] >= max_rounds:
            status = "rounds"
            break
        cuts.append(best[1])
    work["cuts"] = len(cuts)
    y = res.y if res.y is not None else [Fraction(0)] * (2 * n + len(cuts))
    cert = {"alpha": [_qs(v) for v in y[:n]], "beta": [_qs(v) for v in y[n:2 * n]], "cuts": [list(S) for S in cuts],
            "mu": [_qs(max(Fraction(0), v)) for v in y[2 * n:2 * n + len(cuts)]]}
    out = {"status": status, "cert": cert, "work": work,
           "value": res.value if res.status == "optimal" else None, "x": None}
    if status == "optimal":
        out["x"] = [[[u, v], _qs(val)] for (u, v), val in zip(A, res.x[:len(A)]) if val != 0]
    return out


def _one_tree(cp):
    """Least 1-tree of the integer matrix cp by Prim's algorithm. Returns (cost, degrees)."""
    n = len(cp)
    deg = [0] * n
    inT = [False] * n
    key = [None] * n
    par = [None] * n
    key[1] = 0
    total = 0
    for _ in range(n - 1):
        u = min((v for v in range(1, n) if not inT[v] and key[v] is not None), key=lambda v: (key[v], v))
        inT[u] = True
        total += key[u]
        if par[u] is not None:
            deg[u] += 1
            deg[par[u]] += 1
        for v in range(1, n):
            if not inT[v] and (key[v] is None or cp[u][v] < key[v]):
                key[v], par[v] = cp[u][v], u
    for v in sorted(range(1, n), key=lambda v: (cp[0][v], v))[:2]:
        total += cp[0][v]
        deg[v] += 1
    deg[0] = 2
    return total, deg


def one_tree_bound(inst, D=64, iters=300):
    """Integer subgradient steps on potentials p in units of 1/D: c'(u, v) = D c(u, v) + p_u + p_v, the bound
    (least 1-tree of c' - 2 sum p) / D. Returns (best bound, its certificate {"p", "D"}, trajectory of
    improvements [[step, bound string]], work)."""
    n, c = inst.n, inst.c
    p = [0] * n
    best, bestp, traj = None, None, []
    step = D * max(max(r) for r in c) // n + 1
    evals = 0
    for it in range(iters):
        cp = [[D * c[i][j] + p[i] + p[j] for j in range(n)] for i in range(n)]
        t, deg = _one_tree(cp)
        evals += 1
        L = Fraction(t - 2 * sum(p), D)
        if best is None or L > best:
            best, bestp = L, list(p)
            traj.append([evals, _qs(L)])
        if all(d == 2 for d in deg):
            break
        p = [p[v] + step * (deg[v] - 2) for v in range(n)]
        if it % 20 == 19:
            step = max(1, step // 2)
    return best, {"p": bestp, "D": D}, traj, {"one_tree_evals": evals, "subgradient_steps": evals}


def nearest_neighbour(inst, start):
    n, c = inst.n, inst.c
    t, seen = [start], {start}
    while len(t) < n:
        u = t[-1]
        v = min((w for w in range(n) if w not in seen), key=lambda w: (c[u][w], w))
        t.append(v)
        seen.add(v)
    return canonical_tour(t, inst.symmetric)


def two_opt(inst, t):
    """First-improvement 2-opt (symmetric). Returns (tour, moves tried, trajectory [[moves, cost]])."""
    c, n = inst.c, inst.n
    t = list(t)
    tried = 0
    traj = [[0, tour_cost(c, t)]]
    improved = True
    while improved:
        improved = False
        for i in range(n - 1):
            for j in range(i + 2, n if i > 0 else n - 1):
                tried += 1
                a, b, x, y = t[i], t[i + 1], t[j], t[(j + 1) % n]
                if c[a][x] + c[b][y] < c[a][b] + c[x][y]:
                    t[i + 1:j + 1] = reversed(t[i + 1:j + 1])
                    improved = True
                    traj.append([tried, tour_cost(c, t)])
    return canonical_tour(t, True), tried, traj


def move_city(inst, t):
    """First-improvement local search that removes one city and reinserts it elsewhere (asymmetric), costs
    recomputed in full. Returns (tour, moves tried, trajectory)."""
    c, n = inst.c, inst.n
    t = list(t)
    cur = tour_cost(c, t)
    tried = 0
    traj = [[0, cur]]
    improved = True
    while improved:
        improved = False
        for i in range(1, n):
            for j in range(1, n):
                if i == j:
                    continue
                tried += 1
                s = t[:i] + t[i + 1:]
                s.insert(j, t[i])
                w = tour_cost(c, s)
                if w < cur:
                    t, cur = s, w
                    improved = True
                    traj.append([tried, cur])
                    break
            if improved:
                break
    return canonical_tour(t, False), tried, traj


def local_search_tours(inst, starts=10):
    """Nearest neighbour from the first min(n, starts) cities, each improved by 2-opt (symmetric) or move_city
    (asymmetric). Returns {"nn": (best NN tour, its cost), "ls": (best improved tour, cost), "work", "trajectory"}.
    The trajectory lists [moves so far, best cost so far] each time the best improved cost falls."""
    c, n = inst.c, inst.n
    best_nn, best_ls, moves, traj = None, None, 0, []
    for s in range(min(n, starts)):
        t0 = nearest_neighbour(inst, s)
        w0 = tour_cost(c, t0)
        if best_nn is None or (w0, t0) < best_nn[::-1]:
            best_nn = (t0, w0)
        t1, tried, tr = (two_opt if inst.symmetric else move_city)(inst, t0)
        w1 = tour_cost(c, t1)
        for k, w in tr:
            if not traj or w < traj[-1][1]:
                traj.append([moves + k, w])
        moves += tried
        if best_ls is None or (w1, t1) < best_ls[::-1]:
            best_ls = (t1, w1)
    return {"nn": best_nn, "ls": best_ls, "work": {"local_search_moves": moves, "starts": min(n, starts)},
            "trajectory": traj}
