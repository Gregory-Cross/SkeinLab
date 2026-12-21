"""The trusted checker of the TSP problem kind. It reads the instance's own matrix and a finite certificate and
accepts a claim only if the lemma named below proves it. It imports no proposer and no solver: only the exact
checkers skeinlab/tspcheck.py already holds (check_tour, check_subtour_cert, ceil_q) and the core's records.

Notation. An instance is symmetric with integer costs c on the cities V = {0..n-1}, n >= 4 (tspinst.Instance).
A tour is a Hamiltonian cycle; an atom is an edge {u, v}, named "u-v" with u < v. For the marked edge e = ab a
marked tour is a tour through e. Every claim below about one edge is context-free unless it says otherwise.

Certificates, by claim form and certificate kind:

- upper(u), kind "tour" {"tour"}: the tour is checked and its cost recomputed (tspcheck.check_tour); the
  claim's atoms must be the tour's edges.
- excluded(e), kind "jv" {"r"}: the third-city 2-opt rule with witness r not in e. For every x outside {a, b, r}:
  c_ab + c_rx > max(c_ar + c_bx, c_ax + c_br). Proof (the lab's, 0068): a tour through ab uses an edge rx with x
  outside {a, b, r} (n >= 4); removing ab and rx leaves two paths, exactly one of the pairs {ar, bx}, {ax, br}
  rejoins them, and both pairs are strictly cheaper, so no tour through ab is optimal.
- excluded(e), kind "max3" {"r"}: the exact three-star test with witness r. W = V minus {a, b, r}; the hidden part
  of a tour is its set of edges inside W. Removing a, b, r from a marked tour leaves one or two paths covering W
  (a single city is a path whose two ends coincide), each in a gap of the cyclic order a, b, r, at most one per
  gap, and the gap (a, b) empty. A path with ends x, y in gap (i, j) attaches at cost min(c_ix + c_yj, c_iy +
  c_xj); an empty gap costs its edge. The test holds iff for every end-pair pattern the least visible cost over
  placements that occupy gap (a, b) (tours without e, same hidden part) is strictly below the least over
  placements that leave it empty. Proof (the lab's, 0068): an optimal marked tour would be beaten by a tour with
  the same hidden part and a smaller visible cost. This is the pattern form; the pair form of the triage's
  Proposition M and the implication to X3 (Theorem X) are author evidence only and are not used here.
- excluded(e), kind "xk" {"k", "moves"}, k = 2 or 3: strict k-exchange local optimality fails on every marked
  tour. moves lists, for the marked tours in the order of marked_tours, a tour T' with 1 <= |T minus T'| <= k and
  c(T') < c(T). Proof: an optimal marked tour has no strictly cheaper tour at all. The checker enumerates the
  (n-2)! marked tours itself; the certificate only names the improving tour of each. Trust level T1 in the
  design's terms: the check is an enumeration, exponential in n.
- through(e, l), kind "one-tree" {"root", "p"}: l <= ceil(L), L = the least weight of a 1-tree rooted at root
  that contains e under w_f = c_f - p_u - p_v, plus 2 sum p. Proof: a tour through e is such a 1-tree and has
  w-weight c(T) - 2 sum p; tour costs are integers (lemma L3a of handoffs/B1-LEMMAS.md), hence the ceiling.
- through(e, l), kind "subtour" {"pi", "cuts", "mu", "combs", "fixed"}: l <= ceil(L). With r_f = c_f - pi_u - pi_v
  - (sum of mu_S over cuts S that f crosses) - (sum over combs C of nu_C times the number of sets among the handle
  and the three teeth that f crosses), mu, nu >= 0:
      L = 2 sum pi + 2 sum mu + 10 sum nu + r_e + sum over f not in {e} and not fixed of min(0, r_f).
  Proof: a tour T crosses every cut at least twice and satisfies every comb inequality x(d(H)) + sum_i x(d(T_i))
  >= 10 (three pairwise disjoint teeth, each meeting H and its complement: Chvatal 1973, Groetschel-Padberg
  1979; checked here against every tour for n <= 7 by tests/test_ctl_tsp.py), so c(T) >= 2 sum pi + 2 sum mu +
  10 sum nu + sum of r over T; a tour through e that uses no fixed edge has sum of r over T >= r_e + the sum of
  the negative r_f on the other free edges. Computed as tspcheck.check_subtour_cert (lemma L2) with each comb
  entered as four cuts of multiplier nu, plus 2 nu per comb, minus min(0, r_f) for fixed f, plus max(0, r_e)
  (lemma L3c). "fixed" names edges left out; each must be the atom of an excluded claim in the claim's context,
  and the bound then speaks only of the tours that avoid them (level label: rule T). With no fixed edge the
  context is empty and the bound is a number.
- through(e, l), kind "enumeration" {}: l <= the least cost of a marked tour, by enumerating the (n-2)! marked
  tours. Trust level T1. With the tour that attains it (an upper claim) this decides the edge once OPT is known.
- lower(b), kind "subtour" (no fixed, no forced edge): b <= ceil(2 sum pi + 2 sum mu + 10 sum nu + sum_f
  min(0, r_f)).
- lower(b), kind "restricted" {"fixed"}: b <= the least cost of a tour that uses no fixed edge, found by
  enumerating the Hamiltonian cycles of the graph of the other edges. The fixed edges must be exactly the edges
  the claim's context excludes, so the claim is of level label: it bounds OPT (every optimal tour avoids every
  excluded edge) and is no bound on other tours. This is the residual of the restriction "the optimal tours lie
  in the edges not yet excluded" (FITTING.md section 4, part 2). Trust level T1: the check is the enumeration.
"""
from fractions import Fraction
from itertools import combinations, permutations

from skeinlab import tspcheck as TC

from .core import Refused, qval, refused


def edge_name(u, v):
    return str(min(u, v)) + "-" + str(max(u, v))


def parse_edge(name, n):
    """The edge (u, v), u < v, that a well-formed name denotes, or None."""
    if not isinstance(name, str):
        return None
    parts = name.split("-")
    if len(parts) != 2 or not all(p.isdigit() and str(int(p)) == p for p in parts):
        return None
    u, v = int(parts[0]), int(parts[1])
    return (u, v) if u < v < n else None


def tour_edges(t):
    n = len(t)
    return frozenset((min(t[i], t[(i + 1) % n]), max(t[i], t[(i + 1) % n])) for i in range(n))


def tour_cost(c, t):
    n = len(t)
    return sum(c[t[i]][t[(i + 1) % n]] for i in range(n))


def marked_tours(n, a, b):
    """Every tour through ab once, as the sequence a, b, then the other cities in each order (lexicographic)."""
    others = [v for v in range(n) if v != a and v != b]
    for p in permutations(others):
        yield (a, b) + p


# ---------------------------------------------------------------------------------------------------------
# JV and MAX3

def jv_gain(c, a, b, r):
    """G(r) = min over x outside {a, b, r} of c_ab + c_rx - max(c_ar + c_bx, c_ax + c_br)."""
    return min(c[a][b] + c[r][x] - max(c[a][r] + c[b][x], c[a][x] + c[b][r])
               for x in range(len(c)) if x != a and x != b and x != r)


def max3_patterns(W):
    """The end-pair patterns on the hidden cities W: one or two components, each (x, y), x == y for one city."""
    w = len(W)
    if w == 1:
        yield ((W[0], W[0]),)
    for x, y in combinations(W, 2):
        yield ((x, y),)
    if w == 2:
        yield ((W[0], W[0]), (W[1], W[1]))
    if w >= 3:
        for x in W:
            for y, z in combinations([v for v in W if v != x], 2):
                yield ((x, x), (y, z))
    if w >= 4:
        for p, q, s, t in combinations(W, 4):
            yield ((p, q), (s, t))
            yield ((p, s), (q, t))
            yield ((p, t), (q, s))


def _attach(c, i, j, comp):
    x, y = comp
    return min(c[i][x] + c[y][j], c[i][y] + c[x][j])


def max3_margin(c, a, b, r):
    """The least, over end-pair patterns, of (least visible cost with gap (a, b) empty) - (least visible cost
    with gap (a, b) occupied). MAX3 holds for ab with witness r iff it is positive. Returns (margin, patterns)."""
    W = [v for v in range(len(c)) if v != a and v != b and v != r]
    ab, br, ra = c[a][b], c[b][r], c[r][a]
    best, count = None, 0
    for pat in max3_patterns(W):
        count += 1
        if len(pat) == 1:
            p = pat[0]
            m1 = ab + min(_attach(c, b, r, p) + ra, br + _attach(c, r, a, p))
            m0 = _attach(c, a, b, p) + br + ra
        else:
            p, q = pat
            m1 = ab + min(_attach(c, b, r, p) + _attach(c, r, a, q), _attach(c, b, r, q) + _attach(c, r, a, p))
            m0 = min(_attach(c, a, b, x) + min(_attach(c, b, r, y) + ra, br + _attach(c, r, a, y))
                     for x, y in ((p, q), (q, p)))
        if best is None or m1 - m0 < best:
            best = m1 - m0
    return best, count


# ---------------------------------------------------------------------------------------------------------
# Bounds

def forced_one_tree(c, e, root, p):
    """The least weight of a 1-tree rooted at root (a spanning tree of the other cities plus two edges at root)
    that contains e, under w_f = c_f - p_u - p_v, plus 2 sum p. p: a list of n rationals."""
    n = len(c)
    w = {(u, v): c[u][v] - p[u] - p[v] for u, v in combinations(range(n), 2)}

    def wt(u, v):
        return w[(u, v) if u < v else (v, u)]
    if root in e:
        other = e[0] if e[1] == root else e[1]
        rad = wt(root, other) + min(wt(root, v) for v in range(n) if v != root and v != other)
        first = []
    else:
        two = sorted(wt(root, v) for v in range(n) if v != root)[:2]
        rad = two[0] + two[1]
        first = [e]
    parent = list(range(n))

    def find(x):
        while parent[x] != x:
            x = parent[x]
        return x
    tree, used = Fraction(0), 0
    rest = sorted((f for f in w if root not in f and f not in first), key=lambda f: (w[f], f))
    for f in first + rest:
        ru, rv = find(f[0]), find(f[1])
        if ru != rv:
            parent[ru] = rv
            tree += w[f]
            used += 1
    if used != n - 2:
        raise ValueError("no spanning tree")
    return rad + tree + 2 * sum(p, Fraction(0))


def subtour_bound(inst, cert, forced=None, fixed=()):
    """The Lagrangian bound L of the module docstring (rational, before the ceiling), or a refusal. forced: the
    edge every tour counted must use, or None (then no r_e term: a bound on every tour that avoids `fixed`).
    fixed: edges the tours counted do not use."""
    n = inst.n
    cuts, mu = list(cert["cuts"]), list(cert["mu"])
    extra = Fraction(0)
    for comb in cert.get("combs", ()):
        handle, teeth, nu = comb["handle"], comb["teeth"], comb["nu"]
        if not isinstance(teeth, list) or len(teeth) != 3:
            return Refused("a comb has three teeth")
        sets = [handle] + teeth
        if any(not isinstance(s, list) or any(type(v) is not int or not 0 <= v < n for v in s) or
               len(set(s)) != len(s) for s in sets):
            return Refused("a comb's sets are lists of distinct cities")
        hs = set(handle)
        for i, t in enumerate(teeth):
            ts = set(t)
            if not ts & hs or not ts - hs:
                return Refused("a tooth must meet the handle and its complement")
            if any(ts & set(teeth[j]) for j in range(i)):
                return Refused("the teeth must be pairwise disjoint")
        cuts += sets
        mu += [nu] * 4
        extra += 2 * qval(nu)
    res = TC.check_subtour_cert(inst, {"pi": cert["pi"], "cuts": cuts, "mu": mu})
    if TC.refused(res):
        return Refused(res.reason)
    bound, r = res["bound"] + extra, res["r"]
    fixed = list(fixed)
    if len(set(fixed)) != len(fixed) or any(f not in r for f in fixed) or forced in fixed:
        return Refused("the fixed edges must be distinct edges other than the forced one")
    for f in fixed:
        if r[f] < 0:
            bound -= r[f]
    if forced is not None:
        if forced not in r:
            return Refused("the forced edge is not an edge")
        if r[forced] > 0:
            bound += r[forced]
    return bound


def restricted_best(c, fixed, count):
    """(the least cost of a tour that uses no edge of `fixed`, one such tour starting at city 0), or (None, None)
    when there is none; by depth-first enumeration of the paths from city 0 in the graph of the other edges.
    count(1) is called once per path extension."""
    n = len(c)
    banned = set(fixed)
    adj = [[v for v in range(n) if v != u and ((u, v) if u < v else (v, u)) not in banned] for u in range(n)]
    best = [None, None]
    path, used = [0], [False] * n
    used[0] = True

    def extend(u, cost):
        if len(path) == n:
            if 0 in adj[u] and (best[0] is None or cost + c[u][0] < best[0]):
                best[0], best[1] = cost + c[u][0], list(path)
            return
        for v in adj[u]:
            if not used[v]:
                count(1)
                used[v] = True
                path.append(v)
                extend(v, cost + c[u][v])
                path.pop()
                used[v] = False
    extend(0, 0)
    return best[0], best[1]


# ---------------------------------------------------------------------------------------------------------
# The checker

def _applicable(inst):
    return (inst.symmetric and inst.n >= 4 and len(inst.c) == inst.n
            and all(len(row) == inst.n and all(type(x) is int for x in row) for row in inst.c))


def _one_edge(claim, n):
    if len(claim["atoms"]) != 1:
        return None
    return parse_edge(claim["atoms"][0], n)


def _count(meter, k):
    if meter is not None:
        meter.add("check", k)


def _factorial(m):
    out = 1
    for i in range(2, m + 1):
        out *= i
    return out


def check(inst, claim, cert, context, meter=None):
    """None if the certificate proves the claim (given that the claims of `context` are true), else a refusal.
    A malformed certificate is refused, never raised on. meter, if given, counts the unit "check"."""
    try:
        return _check(inst, claim, cert, context, meter)
    except (KeyError, TypeError, ValueError, IndexError, ZeroDivisionError, AttributeError):
        return Refused("malformed certificate")


def _check(inst, claim, cert, context, meter):
    if not _applicable(inst):
        return Refused("the TSP checker takes a symmetric integer instance on at least 4 cities")
    n, c = inst.n, inst.c
    form, kind = claim["form"], cert["kind"]
    if form == "upper" and kind == "tour":
        _count(meter, n)
        cost = TC.check_tour(inst, cert["tour"])
        if TC.refused(cost):
            return Refused(cost.reason)
        if claim["context"] or qval(claim["value"]) != cost:
            return Refused("the tour's cost is not the claimed value")
        if claim["atoms"] != sorted(edge_name(u, v) for u, v in tour_edges(cert["tour"])):
            return Refused("the claim's atoms are not the tour's edges")
        return None
    if form == "excluded" and kind in ("jv", "max3", "xk"):
        e = _one_edge(claim, n)
        if e is None or claim["context"]:
            return Refused("this certificate proves a context-free claim about one edge")
        a, b = e
        if kind == "xk":
            return _check_xk(c, n, a, b, cert, meter)
        r = cert["r"]
        if type(r) is not int or not 0 <= r < n or r == a or r == b:
            return Refused("the witness must be a third city")
        if kind == "jv":
            _count(meter, n - 3)
            return None if jv_gain(c, a, b, r) > 0 else Refused("the third-city rule fails for this witness")
        margin, count = max3_margin(c, a, b, r)
        _count(meter, count)
        return None if margin > 0 else Refused("the three-star test fails for this witness")
    if form == "through" and kind == "one-tree":
        e = _one_edge(claim, n)
        if e is None or claim["context"]:
            return Refused("this certificate proves a context-free claim about one edge")
        root, p = cert["root"], [qval(x) for x in cert["p"]]
        if type(root) is not int or not 0 <= root < n or len(p) != n:
            return Refused("malformed 1-tree certificate")
        _count(meter, n * n)
        bound = forced_one_tree(c, e, root, p)
        return None if qval(claim["value"]) <= TC.ceil_q(bound) else Refused("the 1-tree bound is below the claim")
    if form == "through" and kind == "enumeration":
        e = _one_edge(claim, n)
        if e is None or claim["context"]:
            return Refused("this certificate proves a context-free claim about one edge")
        least = None
        for t in marked_tours(n, e[0], e[1]):
            _count(meter, 1)
            w = tour_cost(c, t)
            least = w if least is None or w < least else least
        return None if qval(claim["value"]) <= least else Refused("a marked tour is cheaper than the claim")
    if form in ("through", "lower") and kind in ("subtour", "restricted"):
        fixed_names = cert.get("fixed", [])
        if not isinstance(fixed_names, list) or len(set(fixed_names)) != len(fixed_names):
            return Refused("fixed must be a list of distinct edge names")
        fixed = [parse_edge(f, n) for f in fixed_names]
        if any(f is None for f in fixed):
            return Refused("a fixed edge is not an edge")
        if any(x["form"] != "excluded" or len(x["atoms"]) != 1 for x in context):
            return Refused("the context of a bound must consist of excluded claims about one edge each")
        if sorted(x["atoms"][0] for x in context) != sorted(fixed_names) or len(context) != len(claim["context"]):
            return Refused("the fixed edges are not exactly the edges the context excludes")
        if kind == "restricted":
            if form != "lower" or claim["atoms"]:
                return Refused("the restricted enumeration proves a lower claim")
            least, _ = restricted_best(c, fixed, lambda k: _count(meter, k))
            if least is None:
                return Refused("no tour avoids the fixed edges")
            return None if qval(claim["value"]) <= least else Refused("a tour avoiding the fixed edges is cheaper")
        if form == "through":
            e = _one_edge(claim, n)
            if e is None:
                return Refused("a through claim checked here is about one edge")
        else:
            e = None
            if claim["atoms"] or fixed:
                return Refused("a lower claim checked here has no atoms and no fixed edge")
        _count(meter, n * n * (1 + len(cert["cuts"]) + 4 * len(cert.get("combs", ()))))
        bound = subtour_bound(inst, cert, forced=e, fixed=fixed)
        if refused(bound):
            return bound
        return None if qval(claim["value"]) <= TC.ceil_q(bound) else Refused("the Lagrangian bound is below the claim")
    return Refused("no checker for a " + str(form) + " claim with a " + str(kind) + " certificate")


def _check_xk(c, n, a, b, cert, meter):
    k, moves = cert["k"], cert["moves"]
    if k not in (2, 3) or not isinstance(moves, list) or len(moves) != _factorial(n - 2):
        return Refused("the certificate must name one improving tour for each of the (n-2)! marked tours")
    cities = list(range(n))
    for t, t2 in zip(marked_tours(n, a, b), moves):
        _count(meter, 1)
        if not isinstance(t2, list) or any(type(v) is not int for v in t2) or sorted(t2) != cities:
            return Refused("an improving tour is not a tour")
        removed = len(tour_edges(t) - tour_edges(t2))
        if not 1 <= removed <= k:
            return Refused("an improving tour is not within " + str(k) + " removed edges")
        if not tour_cost(c, t2) < tour_cost(c, t):
            return Refused("an improving tour is not strictly cheaper")
    return None
