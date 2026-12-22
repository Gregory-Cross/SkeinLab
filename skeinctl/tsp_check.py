"""The trusted checker of the TSP problem kind, as a record kind (SPEC 10.1, 10.2): decode and scope (K0), the atoms,
and the eight tests TOUR, ONETREE, SUBTOUR, ENUM, RESTRICTED, JV, MAX3, XK. It reads the instance's own matrix and a
finite certificate and accepts a statement only if the lemma named below proves it. It imports no proposer and no
solver: only the exact checkers skeinlab/tspcheck.py already holds (check_tour, check_subtour_cert, ceil_q) and the
core. Its mathematics is that of this file at the commit from which the move starts; only the dispatch is new.

Notation. An instance is n >= 4 and a symmetric integer matrix c with zero diagonal on the cities V = {0..n-1}; its
value is {"c", "n", "symmetric": 1} and its scope "tsp:" + SHA-256 of {"c", "n", "symmetric": true} written as the
lab's canonical JSON, which is skeinlab.tspinst.instance_id (tests/test_ctl_tsp.py checks it), so instance ids stay.
A tour is a Hamiltonian cycle (a solution); its value is its cost; an atom is an edge {u, v}, named "u-v" with u < v.
e+ is the context with the one edge e in, X- the context with the edges X out, root the empty context.

Tests. None takes parameters or inputs or quotes a theorem. A bound test gives the interval [0, 0] for Cnt, TOUR
gives [1, None]; the core accepts iff the interval meets the statement. A refusal is test:NAME.reason, reason one of
the short words in brackets. "malformed" is any certificate the test cannot read.

- TOUR {"tour"}: Cnt[Gamma ; hi = h] >= 1. The tour is a sequence of the n cities starting at city 0 [tour]
  (tspcheck.check_tour, which recomputes the cost), its edges satisfy Gamma [ctx], its cost is <= h [cost].
  The predicate is exactly {hi} [pred].
- JV {"r"}: Cnt[e+ ; opt = 0] <= 0 by the third-city 2-opt rule with witness r not in e [witness]. For every x
  outside {a, b, r}: c_ab + c_rx > max(c_ar + c_bx, c_ax + c_br) [gain]. Proof (the lab's, 0068): a tour through
  ab uses an edge rx with x outside {a, b, r} (n >= 4); removing ab and rx leaves two paths, exactly one of the pairs
  {ar, bx}, {ax, br} rejoins them, and both pairs are strictly cheaper, so no tour through ab is optimal.
- MAX3 {"r"}: Cnt[e+ ; opt = 0] <= 0 by the exact three-star test with witness r [witness, margin]. W = V minus
  {a, b, r}; the hidden part of a tour is its set of edges inside W. Removing a, b, r from a marked tour leaves one
  or two paths covering W (a single city is a path whose two ends coincide), each in a gap of the cyclic order a, b,
  r, at most one per gap, and the gap (a, b) empty. A path with ends x, y in gap (i, j) attaches at cost
  min(c_ix + c_yj, c_iy + c_xj); an empty gap costs its edge. The test holds iff for every end-pair pattern the
  least visible cost over placements that occupy gap (a, b) (tours without e, same hidden part) is strictly below the
  least over placements that leave it empty. Proof (the lab's, 0068): an optimal marked tour would be beaten by a tour
  with the same hidden part and a smaller visible cost. The pair form of the triage's Proposition M and the
  implication to X3 (Theorem X) are author evidence only and are not used here.
- XK {"k", "moves"}, k = 2 or 3: Cnt[e+ ; opt = 0] <= 0. moves lists, for the marked tours in the order of
  marked_tours, a tour T' [moves, tour] with 1 <= |T minus T'| <= k [k] and c(T') < c(T) [cost]. Proof: an optimal
  marked tour has no strictly cheaper tour at all. The test enumerates the (n-2)! marked tours itself; the
  certificate only names the improving tour of each. Trust level T1: the check is an enumeration.
  A k other than 2 or 3 is refused as [moves].
  JV, MAX3 and XK take exactly the predicate {opt = 0} [pred] and the context e+ [ctx].
- ONETREE {"root", "p"}: Cnt[e+ ; hi = h] <= 0 with h <= ceil(L) - 1 [bound], L = the least weight of a 1-tree
  rooted at root that contains e under w_f = c_f - p_u - p_v, plus 2 sum p [cert: root a city, p n rationals].
  Proof: a tour through e is such a 1-tree and has w-weight c(T) - 2 sum p; tour costs are integers (lemma L3a of
  handoffs/B1-LEMMAS.md), hence the ceiling.
  The context is exactly e+ [ctx].
- SUBTOUR {"pi", "cuts", "mu", "combs"}: Cnt[Gamma ; hi = h] <= 0, Gamma with at most one edge e in and any set X of
  edges out [ctx], h <= ceil(L) - 1 [bound]. A cut is a set S of cities with 1 <= |S| <= n - 1 [cut]; mu >= 0 [mu];
  a comb {"handle", "teeth", "nu"} has three pairwise disjoint teeth, each meeting the handle and its complement
  [comb]. With r_f = c_f - pi_u - pi_v - (sum of mu_S over cuts S that f crosses) - (sum over combs C of nu_C times
  the number of sets among the handle and the three teeth that f crosses):
      L = 2 sum pi + 2 sum mu + 10 sum nu + (r_e if e is given) + sum over f not e, f not in X of min(0, r_f).
  Proof: a tour T has degree 2 at each city, crosses each cut at least twice, and crosses the four sets of a comb at
  least 10 times in all (SPEC Lemma C3; Chvatal 1973, Groetschel-Padberg 1979), so c(T) >= 2 sum pi + 2 sum mu +
  10 sum nu + sum of r over T; a tour through e that avoids X has sum of r over T >= r_e + the sum of the negative
  r_f on the other edges outside X. Computed by subtour_bound: tspcheck.check_subtour_cert (lemma L2) with each comb
  entered as four cuts of multiplier nu, plus 2 nu per comb, minus min(0, r_f) for f in X, plus max(0, r_e) (lemma
  L3c). The statement speaks of the tours that avoid X and needs no record about X: those enter only when X is
  removed again (step R, skeinctl.facts).
  A comb's nu is >= 0 [mu]; pi has n entries and mu one per cut [count]; check_subtour_cert's refusal for an
  instance that is not symmetric, which K0 rules out, is [cert].
- ENUM {}: Cnt[e+ ; hi = h] <= 0: every tour through e is listed (the (n-2)! marked tours) and costs more than h
  [bound]. Trust level T1.
  The context is exactly e+ [ctx].
- RESTRICTED {}: Cnt[X- ; hi = h] <= 0: every tour that avoids X is listed (by enumerating the Hamiltonian cycles of
  the graph of the other edges) and costs more than h [bound]; if there is none, it refuses [none], as the checker
  before the move did. Trust level T1.
  The context has no edge in [ctx].
  ONETREE, SUBTOUR, ENUM and RESTRICTED take exactly the predicate {hi} [pred].

Rationals in certificates are integers or strings "p" or "p/q" (core.rational); anything else is malformed. Each test
charges the unit "check" as the checker before the move did, so check charges are unchanged.
"""
from collections import namedtuple
from fractions import Fraction
from itertools import combinations, permutations

from skeinlab import tspcheck as TC

from .core import Refusal, Refused, canon, rational, refused, sha256

qval = rational                                         # the name subtour_bound reads rationals by

NAME = "tsp"
Instance = namedtuple("Instance", "n c symmetric")      # the fields skeinlab.tspcheck reads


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


def _factorial(m):
    out = 1
    for i in range(2, m + 1):
        out *= i
    return out


# ---------------------------------------------------------------------------------------------------------
# The record kind: instances (K0) and the tests

def decode(value):
    """The instance a value denotes; Refusal("K0") unless it has exactly the keys c, n, symmetric, with symmetric
    = 1, n >= 4 and c an n by n symmetric integer matrix with zero diagonal."""
    if type(value) is not dict or set(value) != {"c", "n", "symmetric"} or value["symmetric"] != 1:
        raise Refusal("K0")
    n, c = value["n"], value["c"]
    if type(n) is not int or n < 4 or type(c) is not list or len(c) != n:
        raise Refusal("K0")
    for u, row in enumerate(c):
        if type(row) is not list or len(row) != n or any(type(x) is not int for x in row) or row[u] != 0:
            raise Refusal("K0")
    if any(c[u][v] != c[v][u] for u in range(n) for v in range(u + 1, n)):
        raise Refusal("K0")
    return Instance(n, tuple(tuple(row) for row in c), True)


def scope(value):
    return "tsp:" + sha256('{"c":' + canon(value["c"]) + ',"n":' + canon(value["n"]) + ',"symmetric":true}')


def atoms(inst):
    return [edge_name(u, v) for u, v in combinations(range(inst.n), 2)]


def value_of(n, c):
    return {"c": [list(row) for row in c], "n": n, "symmetric": 1}


def _ok(lo, hi):
    return ["ok", lo, hi]


def _no(reason):
    return ["no", reason]


def _count(meter, k):
    if meter is not None:
        meter.add("check", k)


def _one_edge(st, n):
    """The edge e of a context e+, or None."""
    ctx = st["ctx"]
    if len(ctx["in"]) != 1 or ctx["out"]:
        return None
    return parse_edge(ctx["in"][0], n)


def _hi(st):
    """h of a predicate that is exactly {hi = h}, or None."""
    return st["pred"]["hi"] if set(st["pred"]) == {"hi"} else None


def _opt0(st):
    return set(st["pred"]) == {"opt"} and st["pred"]["opt"] == 0


def test_tour(inst, st, params, cert, inputs, meter):
    n = inst.n
    h = _hi(st)
    if h is None:
        return _no("pred")
    _count(meter, n)
    tour = cert["tour"]
    cost = TC.check_tour(inst, tour)
    if TC.refused(cost):
        return _no("tour")
    edges = {edge_name(u, v) for u, v in tour_edges(tour)}
    if not set(st["ctx"]["in"]) <= edges or set(st["ctx"]["out"]) & edges:
        return _no("ctx")
    return _ok(1, None) if cost <= h else _no("cost")


def _exclusion(kind):
    def test(inst, st, params, cert, inputs, meter):
        n, c = inst.n, inst.c
        e = _one_edge(st, n)
        if e is None:
            return _no("ctx")
        if not _opt0(st):
            return _no("pred")
        a, b = e
        if kind == "XK":
            return _check_xk(c, n, a, b, cert, meter)
        r = cert["r"]
        if type(r) is not int or not 0 <= r < n or r == a or r == b:
            return _no("witness")
        if kind == "JV":
            _count(meter, n - 3)
            return _ok(0, 0) if jv_gain(c, a, b, r) > 0 else _no("gain")
        margin, count = max3_margin(c, a, b, r)
        _count(meter, count)
        return _ok(0, 0) if margin > 0 else _no("margin")
    return test


def _check_xk(c, n, a, b, cert, meter):
    k, moves = cert["k"], cert["moves"]
    if k not in (2, 3) or type(moves) is not list or len(moves) != _factorial(n - 2):
        return _no("moves")
    cities = list(range(n))
    for t, t2 in zip(marked_tours(n, a, b), moves):
        _count(meter, 1)
        if type(t2) is not list or any(type(v) is not int for v in t2) or sorted(t2) != cities:
            return _no("tour")
        removed = len(tour_edges(t) - tour_edges(t2))
        if not 1 <= removed <= k:
            return _no("k")
        if not tour_cost(c, t2) < tour_cost(c, t):
            return _no("cost")
    return _ok(0, 0)


def test_onetree(inst, st, params, cert, inputs, meter):
    n, c = inst.n, inst.c
    e = _one_edge(st, n)
    if e is None:
        return _no("ctx")
    h = _hi(st)
    if h is None:
        return _no("pred")
    root = cert["root"]
    if type(root) is not int or not 0 <= root < n or type(cert["p"]) is not list or len(cert["p"]) != n:
        return _no("cert")
    p = [rational(x) for x in cert["p"]]
    _count(meter, n * n)
    bound = forced_one_tree(c, e, root, p)
    return _ok(0, 0) if h <= TC.ceil_q(bound) - 1 else _no("bound")


# the refusals of subtour_bound and of tspcheck.check_subtour_cert, as short reasons
_SUBTOUR_REASONS = {
    "a comb has three teeth": "comb", "a comb's sets are lists of distinct cities": "comb",
    "a tooth must meet the handle and its complement": "comb", "the teeth must be pairwise disjoint": "comb",
    "malformed certificate": "malformed", "wrong number of multipliers": "count",
    "a cut must be a set of distinct cities with 1 <= |S| <= n - 1": "cut", "a cut multiplier is negative": "mu",
    "the fixed edges must be distinct edges other than the forced one": "ctx", "the forced edge is not an edge": "ctx",
}


def test_subtour(inst, st, params, cert, inputs, meter):
    n = inst.n
    ins, outs = st["ctx"]["in"], st["ctx"]["out"]
    if len(ins) > 1:
        return _no("ctx")
    e = parse_edge(ins[0], n) if ins else None
    fixed = [parse_edge(x, n) for x in outs]
    h = _hi(st)
    if h is None:
        return _no("pred")
    for key in ("pi", "cuts", "mu", "combs"):
        if type(cert[key]) is not list:
            return _no("malformed")
    for x in cert["pi"] + cert["mu"]:
        rational(x)
    for comb in cert["combs"]:
        if type(comb) is not dict or set(comb) != {"handle", "teeth", "nu"}:
            return _no("comb")
        rational(comb["nu"])
    _count(meter, n * n * (1 + len(cert["cuts"]) + 4 * len(cert["combs"])))
    bound = subtour_bound(inst, cert, forced=e, fixed=fixed)
    if refused(bound):
        return _no(_SUBTOUR_REASONS.get(bound.reason, "cert"))
    return _ok(0, 0) if h <= TC.ceil_q(bound) - 1 else _no("bound")


def test_enum(inst, st, params, cert, inputs, meter):
    n, c = inst.n, inst.c
    e = _one_edge(st, n)
    if e is None:
        return _no("ctx")
    h = _hi(st)
    if h is None:
        return _no("pred")
    least = None
    for t in marked_tours(n, e[0], e[1]):
        _count(meter, 1)
        w = tour_cost(c, t)
        least = w if least is None or w < least else least
    return _ok(0, 0) if h <= least - 1 else _no("bound")


def test_restricted(inst, st, params, cert, inputs, meter):
    n, c = inst.n, inst.c
    if st["ctx"]["in"]:
        return _no("ctx")
    h = _hi(st)
    if h is None:
        return _no("pred")
    fixed = [parse_edge(x, n) for x in st["ctx"]["out"]]
    least, _ = restricted_best(c, fixed, lambda k: _count(meter, k))
    if least is None:
        return _no("none")
    return _ok(0, 0) if h <= least - 1 else _no("bound")


class Test:
    """A test of the kind: the keys of its certificate (it takes no parameters), whether it takes inputs, and its
    check(inst, statement, params, cert, inputs, meter) -> ["ok", lo, hi] or ["no", reason]."""
    __slots__ = ("cert_keys", "inputs", "_fn")

    def __init__(self, cert_keys, fn, inputs=False):
        self.cert_keys, self._fn, self.inputs = tuple(cert_keys), fn, inputs

    def check(self, inst, st, params, cert, inputs, meter):
        try:
            return self._fn(inst, st, params, cert, inputs, meter)
        except (KeyError, TypeError, ValueError, IndexError, ZeroDivisionError, AttributeError, OverflowError):
            return _no("malformed")


TESTS = {
    "TOUR": Test(("tour",), test_tour),
    "ONETREE": Test(("root", "p"), test_onetree),
    "SUBTOUR": Test(("pi", "cuts", "mu", "combs"), test_subtour),
    "ENUM": Test((), test_enum),
    "RESTRICTED": Test((), test_restricted),
    "JV": Test(("r",), _exclusion("JV")),
    "MAX3": Test(("r",), _exclusion("MAX3")),
    "XK": Test(("k", "moves"), _exclusion("XK")),
}


class RecordKind:
    """The TSP record kind, as the core reads it (core.Store)."""
    name = NAME
    dimension = 1
    tests = TESTS

    @staticmethod
    def decode(value):
        return decode(value)

    @staticmethod
    def scope(value):
        return scope(value)

    @staticmethod
    def atoms(inst):
        return atoms(inst)


KIND = RecordKind()
