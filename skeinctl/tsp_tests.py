"""The TSP tests: proposers. Each is a separate procedure with its precondition; nothing it returns is trusted,
and a record it proposes counts only after the core admits it by its test of tsp_check (card 0003 of Claude
SkeinB2: records of SPEC 10.3 in place of claims). No test reads the incumbent: a bound test proposes a bound that
holds whatever the incumbent is, and the run layer turns bounds into labels (facts.FactBase.close). No test uses a
relation between tests; in particular X3 never consults MAX3 and MAX3 never consults X3.

A test takes (inst, scope, target, facts, meter) and returns {"outcome", "stop", "records", "evidence"}:
target is an edge (u, v), u < v, or None; facts is a facts.FactView (texts only); meter counts the test's units and
raises core.BudgetHit at a cap, which the kind turns into outcome unknown. Evidence carries no authority.

Tests, the records they propose (e+ the context with e in, X- with the edges X out; h = the bound minus 1, the
bound rounded up) and their units (the definitions and proofs are in tsp_check's docstring):
- JV       per edge; Cnt[e+ ; opt = 0] <= 0 by JV. Units: cmp (inequalities). No = no third city is a witness.
- MAX3     per edge; the same by MAX3, pattern form. Units: cmp (patterns). No = no third city is a witness.
- X2, X3   per edge; the same by XK. Units: tour (tours scored). No = some marked tour is a strict local optimum
           (the witness). The certificate names an improving tour for each of the (n-2)! marked tours.
- TREE0    per edge; Cnt[e+ ; hi = h] <= 0 by ONETREE: the forced 1-tree rooted at city 0 with no penalties.
           Units: edge.
- SEC      per edge; Cnt[e+ ; hi = h] <= 0 by SUBTOUR: the subtour LP with x_e = 1 (exact, skeinlab.lp.solve; cuts
           by components and by skeinlab.lp.stoer_wagner). Units: pivot, round, mincut.
- SECF     as SEC with every edge the records already exclude left out: Cnt[e+ X- ; hi = h] <= 0, X those edges.
           It speaks only of the tours that avoid X (level label).
- COMB     as SEC, then three-tooth comb rows until none is violated; n <= COMB_MAX_N. Units: pivot, round,
           mincut, row (comb rows scanned).
- ROOT     instance; Cnt[root ; hi = h] <= 0 by SUBTOUR: the subtour LP (skeinlab.tspbounds.subtour_lp). Units:
           pivot, round, mincut.
- NN       instance; Cnt[T+ ; hi = c(T)] >= 1 by TOUR: nearest neighbour from city 0
           (skeinlab.tspbounds.nearest_neighbour). Units: cmp.
- TWOOPT   instance; the same for the first-improvement 2-exchange from the best tour of the records.
           Precondition: the records hold a TOUR record. Units: move.
- THRU     atom; the cheapest tour T through e by TOUR, and Cnt[e+ ; hi = c(T) - 1] <= 0 by ENUM, by enumerating
           the (n-2)! marked tours. It decides e as soon as OPT is known. Units: tour.
- REST     instance; the cheapest tour T among the edges the records do not exclude, by TOUR, and
           Cnt[X- ; hi = c(T) - 1] <= 0 by RESTRICTED, X the excluded edges, by enumeration (level label when X is
           not empty: it bounds OPT, since every optimal tour avoids X). Units: tour (path extensions).

Not here, on purpose: the reduced-cost screen and the 1-tree pool with LP duals as penalties (sound for every
dual, but which optimal dual is used is an open decision), PROP, and a per-instance batch form of X2 and X3.
"""
from fractions import Fraction
from itertools import combinations

from skeinlab import tspbounds as TB
from skeinlab import tspcheck as TC
from skeinlab.lp import solve, stoer_wagner

from . import tsp_check as K
from .core import BudgetHit, context, make_record, qstr, statement

COMB_MAX_N = 7          # comb rows are enumerated outright; beyond this the test's precondition fails
COMB_ROWS_PER_ROUND = 16
_COMB_ROWS = {}


def yes(records, evidence):
    return {"outcome": "yes", "stop": None, "records": records, "evidence": evidence}


def no(evidence):
    return {"outcome": "no", "stop": None, "records": [], "evidence": evidence}


def unknown(stop, evidence=None):
    return {"outcome": "unknown", "stop": stop, "records": [], "evidence": evidence or {}}


def record(scope, ins, outs, pred, op, N, test, cert):
    """The record of a TSP test: Cnt[ins in, outs out ; pred] op N, by test:`test` with the certificate."""
    return make_record(statement(K.NAME, scope, context(ins, outs), pred, op, N), "test:" + test, cert=cert)


def _excluded(scope, e, test, cert):
    return record(scope, [K.edge_name(*e)], [], {"opt": 0}, "<=", 0, test, cert)


# ---------------------------------------------------------------------------------------------------------
# JV, MAX3

def test_jv(inst, scope, e, facts, meter):
    a, b = e
    best = None
    for r in range(inst.n):
        if r == a or r == b:
            continue
        meter.add("cmp", inst.n - 3)
        g = K.jv_gain(inst.c, a, b, r)
        if g > 0:
            return yes([_excluded(scope, e, "JV", {"r": r})], {"witness": r, "gain": qstr(g)})
        best = g if best is None or g > best else best
    return no({"best_gain": qstr(best)})


def max3_pattern_count(n):
    w = n - 3
    count = 1 if w == 1 else w * (w - 1) // 2
    if w == 2:
        count += 1
    if w >= 3:
        count += w * (w - 1) * (w - 2) // 2
    if w >= 4:
        count += w * (w - 1) * (w - 2) * (w - 3) // 8
    return count


def test_max3(inst, scope, e, facts, meter):
    a, b = e
    best = None
    for r in range(inst.n):
        if r == a or r == b:
            continue
        meter.add("cmp", max3_pattern_count(inst.n))
        m, _ = K.max3_margin(inst.c, a, b, r)
        if m > 0:
            return yes([_excluded(scope, e, "MAX3", {"r": r})], {"witness": r, "margin": qstr(m)})
        best = m if best is None or m > best else best
    return no({"best_margin": qstr(best)})


# ---------------------------------------------------------------------------------------------------------
# X2, X3

def exchange_candidates(t, k):
    """Tours obtained from the tour t (a tuple) by removing at most k of its edges, k = 2 or 3, with repeats and
    possibly t itself: every 2-exchange (reverse a segment), then for k = 3 every way to cut t into three
    segments A, B, C and rejoin A with B and C in either order and direction. Every tour T' with
    |t minus T'| <= k occurs (removing at most three edges of a cycle leaves at most three paths)."""
    n = len(t)
    for i in range(n - 1):
        for j in range(i + 2, n):
            if i == 0 and j == n - 1:
                continue
            yield t[:i + 1] + t[i + 1:j + 1][::-1] + t[j + 1:]
    if k >= 3:
        for i, j, m in combinations(range(n), 3):
            A, B, C = t[m + 1:] + t[:i + 1], t[i + 1:j + 1], t[j + 1:m + 1]
            Br, Cr = B[::-1], C[::-1]
            yield A + B + Cr
            yield A + Br + C
            yield A + Br + Cr
            yield A + C + B
            yield A + C + Br
            yield A + Cr + B
            yield A + Cr + Br


def neighbourhood(t, k):
    """N_k(t) as a set of edge sets: the tours T' other than t with |t minus T'| <= k."""
    own = K.tour_edges(t)
    return {es for es in (K.tour_edges(s) for s in exchange_candidates(tuple(t), k)) if es != own}


def _xk(k):
    def test(inst, scope, e, facts, meter):
        a, b = e
        c = inst.c
        tours = list(K.marked_tours(inst.n, a, b))
        meter.add("tour", len(tours))
        costs = [K.tour_cost(c, t) for t in tours]
        moves = [None] * len(tours)
        for i in sorted(range(len(tours)), key=lambda i: (costs[i], i)):     # cheapest first: a failure shows early
            better = None
            for s in exchange_candidates(tours[i], k):
                meter.add("tour")
                if K.tour_cost(c, s) < costs[i]:
                    better = s
                    break
            if better is None:
                return no({"witness": list(tours[i]), "cost": costs[i]})
            moves[i] = list(better)
        return yes([_excluded(scope, e, "XK", {"k": k, "moves": moves})], {"marked_tours": len(tours)})
    return test


test_x2 = _xk(2)
test_x3 = _xk(3)


# ---------------------------------------------------------------------------------------------------------
# Bounds

def _through(scope, e, bound, test, cert, fixed=()):
    """Cnt[e+ X- ; hi = ceil(bound) - 1] <= 0, X the fixed edges."""
    return record(scope, [K.edge_name(*e)], [K.edge_name(*f) for f in fixed], {"hi": TC.ceil_q(bound) - 1}, "<=", 0,
                  test, cert)


def test_tree0(inst, scope, e, facts, meter):
    n = inst.n
    meter.add("edge", n * (n - 1) // 2)
    p = [Fraction(0)] * n
    bound = K.forced_one_tree(inst.c, e, 0, p)
    cert = {"root": 0, "p": [qstr(x) for x in p]}
    return yes([_through(scope, e, bound, "ONETREE", cert)], {"value": qstr(bound)})


def comb_rows(n):
    """Every three-tooth comb row of K_n once: (coefficients over combinations(range(n), 2), handle, teeth). The
    coefficient of an edge is the number of sets among the handle and the teeth that it crosses. Rows with equal
    coefficients are kept once (the first in the enumeration). Enumerated outright: n <= COMB_MAX_N."""
    if n > COMB_MAX_N:
        raise ValueError("comb rows are enumerated only for n <= " + str(COMB_MAX_N))
    if n not in _COMB_ROWS:
        E = list(combinations(range(n), 2))
        seen, rows = set(), []

        def assignments(v, t, used):
            # t[v] in 0..3: the tooth of city v (0: none), teeth numbered in order of first appearance
            if v == n:
                if used == 3:
                    yield tuple(t)
                return
            for lab in range(0, min(used + 1, 3) + 1):
                t.append(lab)
                yield from assignments(v + 1, t, max(used, lab))
                t.pop()
        for t in assignments(0, [], 0):
            teeth = [tuple(v for v in range(n) if t[v] == i) for i in (1, 2, 3)]
            tooth_part = [0 if t[u] == t[v] else (1 if t[u] else 0) + (1 if t[v] else 0) for u, v in E]
            for mask in range(1 << n):
                if any(all(mask >> v & 1 for v in tt) or not any(mask >> v & 1 for v in tt) for tt in teeth):
                    continue
                coef = tuple(tp + ((mask >> u & 1) != (mask >> v & 1)) for tp, (u, v) in zip(tooth_part, E))
                if coef not in seen:
                    seen.add(coef)
                    rows.append((coef, tuple(v for v in range(n) if mask >> v & 1), tuple(teeth)))
        _COMB_ROWS[n] = rows
    return _COMB_ROWS[n]


def _violated_cuts(n, X, meter):
    """Subtour cuts the point X (an n by n matrix of rationals) violates: the components of its support when
    that is disconnected, else one side of a global minimum cut of value below 2. Each as the sorted tuple of
    the side without city 0."""
    parent = list(range(n))

    def find(a):
        while parent[a] != a:
            a = parent[a]
        return a
    for u, v in combinations(range(n), 2):
        if X[u][v] > 0:
            parent[find(u)] = find(v)
    comps = {}
    for v in range(n):
        comps.setdefault(find(v), []).append(v)

    def norm(S):
        s = set(S)
        return tuple(sorted(set(range(n)) - s if 0 in s else s))
    if len(comps) > 1:
        return [norm(S) for S in sorted(comps.values())]
    val, side, phases = stoer_wagner(n, X)
    meter.add("mincut", phases)
    return [norm(side)] if val < 2 else []


def forced_lp(inst, e, fixed, with_combs, meter):
    """The exact LP: minimise c.x over x >= 0 on the edges outside `fixed`, with x(d(v)) = 2 at every city, x_e = 1
    when e is given, x(d(S)) >= 2 for the cuts found and, with_combs, the comb rows found. Rows are added until
    the point violates none (x <= 1 follows from the two-city cuts). Returns ("optimal", certificate, value) or
    ("infeasible", None, None); a cap on pivot or round raises BudgetHit."""
    n, c = inst.n, inst.c
    allE = list(combinations(range(n), 2))
    E = [f for f in allE if f not in fixed]
    col = {f: j for j, f in enumerate(E)}
    cuts, combs = [], []
    while True:
        meter.add("round")
        rows, rhs = [], []
        for v in range(n):
            rows.append({j: 1 for j, f in enumerate(E) if v in f})
            rhs.append(2)
        if e is not None:
            rows.append({col[e]: 1})
            rhs.append(1)
        ncols = len(E)
        for S in cuts:
            s = set(S)
            row = {j: 1 for j, f in enumerate(E) if (f[0] in s) != (f[1] in s)}
            row[ncols] = -1
            ncols += 1
            rows.append(row)
            rhs.append(2)
        for coef, _, _ in combs:
            row = {col[f]: k for k, f in zip(coef, allE) if k and f in col}
            row[ncols] = -1
            ncols += 1
            rows.append(row)
            rhs.append(10)
        cost = [c[u][v] for u, v in E] + [0] * (ncols - len(E))
        res = solve(rows, rhs, cost, budget=meter.left("pivot"))
        meter.add("pivot", res.pivots)
        if res.status == "budget":
            raise BudgetHit("pivot")
        if res.status == "infeasible":
            return "infeasible", None, None
        if res.status != "optimal":
            raise ValueError("the LP is bounded: status " + res.status)
        X = [[Fraction(0)] * n for _ in range(n)]
        for (u, v), val in zip(E, res.x):
            X[u][v] = X[v][u] = val
        new = [S for S in _violated_cuts(n, X, meter) if S not in cuts]
        if new:
            cuts.extend(new)
            continue
        if with_combs:
            table = comb_rows(n)
            meter.add("row", len(table))
            support = [(i, X[u][v]) for i, (u, v) in enumerate(allE) if X[u][v] != 0]
            have = {row[0] for row in combs}
            bad = []
            for idx, row in enumerate(table):
                lhs = sum((row[0][i] * val for i, val in support if row[0][i]), Fraction(0))
                if lhs < 10 and row[0] not in have:
                    bad.append((lhs, idx))
            if bad:
                combs.extend(table[idx] for _, idx in sorted(bad)[:COMB_ROWS_PER_ROUND])
                continue
        break
    y = res.y
    at = n + (1 if e is not None else 0)
    mu = [max(Fraction(0), v) for v in y[at:at + len(cuts)]]
    nu = [max(Fraction(0), v) for v in y[at + len(cuts):at + len(cuts) + len(combs)]]
    cert = {"pi": [qstr(v) for v in y[:n]],
            "cuts": [list(S) for S, m in zip(cuts, mu) if m != 0], "mu": [qstr(m) for m in mu if m != 0],
            "combs": [{"handle": list(h), "teeth": [list(t) for t in teeth], "nu": qstr(m)}
                      for (_, h, teeth), m in zip(combs, nu) if m != 0]}
    return "optimal", cert, res.value


def _lp_test(with_combs, use_fixings):
    def test(inst, scope, e, facts, meter):
        if with_combs and inst.n > COMB_MAX_N:
            return unknown("precondition: comb rows are enumerated only for n <= " + str(COMB_MAX_N))
        fixed = excluded_edges(inst, facts, skip=e) if use_fixings else []
        status, cert, value = forced_lp(inst, e, fixed, with_combs, meter)
        if status != "optimal":
            return unknown("the LP is infeasible; no certificate of that is built here")
        bound = K.subtour_bound(inst, cert, forced=e, fixed=fixed)
        if K.refused(bound):
            return unknown("the proposer's own certificate was refused: " + bound.reason)
        evidence = {"value": qstr(bound), "lp_value": qstr(value), "cuts": len(cert["cuts"]),
                    "combs": len(cert["combs"]), "fixed": len(fixed)}
        return yes([_through(scope, e, bound, "SUBTOUR", cert, fixed)], evidence)
    return test


test_sec = _lp_test(False, False)
test_secf = _lp_test(False, True)
test_comb = _lp_test(True, False)


def test_root(inst, scope, target, facts, meter):
    out = TB.subtour_lp(inst, budget=meter.left("pivot"), max_rounds=max(1, meter.left("round")))
    work = out["work"]
    meter.add("pivot", work["pivots"])
    meter.add("round", work["rounds"])
    meter.add("mincut", work["mincut_phases"])
    if out["status"] in ("budget", "rounds"):               # lp.solve's pivot budget; subtour_lp's round bound
        return unknown("budget: " + ("pivot" if out["status"] == "budget" else "round"))
    if out["status"] != "optimal":
        return unknown("the subtour LP stopped: " + str(out["status"]))
    cert = {"pi": out["cert"]["pi"], "cuts": out["cert"]["cuts"], "mu": out["cert"]["mu"], "combs": []}
    bound = K.subtour_bound(inst, cert)
    if K.refused(bound):
        return unknown("the proposer's own certificate was refused: " + bound.reason)
    low = record(scope, [], [], {"hi": TC.ceil_q(bound) - 1}, "<=", 0, "SUBTOUR", cert)
    return yes([low], {"value": qstr(bound), "lp_value": qstr(out["value"]), "cuts": work["cuts"]})


# ---------------------------------------------------------------------------------------------------------
# Tours

def _upper(inst, scope, tour):
    """(the TOUR record Cnt[T+ ; hi = c(T)] >= 1, the cost)."""
    tour = list(tour)
    tour = tour[tour.index(0):] + tour[:tour.index(0)]          # tspcheck.check_tour takes a tour from city 0
    cost = TC.check_tour(inst, tour)
    edges = [K.edge_name(u, v) for u, v in K.tour_edges(tour)]
    return record(scope, edges, [], {"hi": cost}, ">=", 1, "TOUR", {"tour": list(tour)}), cost


def test_nn(inst, scope, target, facts, meter):
    meter.add("cmp", inst.n * inst.n)
    tour = TB.nearest_neighbour(inst, 0)
    up, cost = _upper(inst, scope, tour)
    return yes([up], {"tour": list(tour), "cost": cost})


def test_thru(inst, scope, e, facts, meter):
    best = None
    for t in K.marked_tours(inst.n, e[0], e[1]):
        meter.add("tour")
        w = K.tour_cost(inst.c, t)
        if best is None or w < best[0]:
            best = (w, t)
    low = record(scope, [K.edge_name(*e)], [], {"hi": best[0] - 1}, "<=", 0, "ENUM", {})
    return yes([_upper(inst, scope, best[1])[0], low], {"tour": list(best[1]), "cost": best[0]})


def excluded_edges(inst, facts, skip=None):
    """The edges the records exclude one by one, in the order of their first exclusion, but `skip`."""
    fixed = []
    for name in facts.excluded():
        f = K.parse_edge(name, inst.n)
        if f is not None and f != skip and f not in fixed:
            fixed.append(f)
    return fixed


def test_rest(inst, scope, target, facts, meter):
    fixed = excluded_edges(inst, facts)
    least, tour = K.restricted_best(inst.c, fixed, lambda k: meter.add("tour", k))
    if least is None:
        return unknown("no tour avoids the excluded edges: the records are inconsistent")
    up, _ = _upper(inst, scope, tour)
    low = record(scope, [], [K.edge_name(*f) for f in fixed], {"hi": least - 1}, "<=", 0, "RESTRICTED", {})
    return yes([up, low], {"tour": tour, "cost": least, "fixed": len(fixed)})


def test_twoopt(inst, scope, target, facts, meter):
    best = facts.best_tour()
    if best is None:
        return unknown("precondition: no incumbent to improve")
    c, n = inst.c, inst.n
    t = list(best[1])
    moves, improved = 0, True
    while improved:
        improved = False
        for i in range(n - 1):
            for j in range(i + 2, n if i > 0 else n - 1):
                meter.add("move")
                moves += 1
                a, b, x, y = t[i], t[i + 1], t[j], t[(j + 1) % n]
                if c[a][x] + c[b][y] < c[a][b] + c[x][y]:
                    t[i + 1:j + 1] = reversed(t[i + 1:j + 1])
                    improved = True
    k = t.index(0)
    t = t[k:] + t[:k]
    up, cost = _upper(inst, scope, t)
    return yes([up], {"tour": t, "cost": cost, "moves": moves, "improved": cost < best[0]})
