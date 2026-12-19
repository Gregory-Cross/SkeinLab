"""Exact obstruction receipt for a pair of marked symmetric TSP inputs.

This checker imports the normative feature evaluator, never a search/proposer.
All arithmetic in the decision path is exact (int or Fraction).
"""

from fractions import Fraction

from .vocab20 import features


class ObstructionRefused(ValueError):
    """A named refusal; never exclusion authority."""


def _exact(x):
    return type(x) is int or type(x) is Fraction


def _matrix(c):
    if type(c) is not tuple or not 4 <= len(c) <= 16:
        raise ObstructionRefused("MATRIX")
    n = len(c)
    if any(type(r) is not tuple or len(r) != n for r in c):
        raise ObstructionRefused("ROWS")
    for i in range(n):
        for j in range(n):
            z = c[i][j]
            if not _exact(z) or z < 0:
                raise ObstructionRefused("EXACT_COST")
            if i == j and z != 0:
                raise ObstructionRefused("DIAGONAL")
            if j < i and z != c[j][i]:
                raise ObstructionRefused("ASYMMETRY")
    return n


def _edge(e, n):
    if (type(e) is not tuple or len(e) != 2
            or any(type(a) is not int for a in e)
            or not 0 <= e[0] < e[1] < n):
        raise ObstructionRefused("EDGE")


def _matrix_key(c):
    return "obstruction-costs-v1\n" + "\n".join(
        ",".join(str(Fraction(s)) for s in row) for row in c)


def matrix_key(c):
    """Canonical value-level binding: 1 and Fraction(1,1) are the same cost."""
    _matrix(c)
    return _matrix_key(c)


def verified_tour_price(c, t):
    """Optional auxiliary evidence check; an arbitrary cheap walk isn't a tour."""
    n = _matrix(c)
    if (type(t) is not tuple or len(t) != n
            or any(type(i) is not int for i in t)):
        raise ObstructionRefused("TOUR_SHAPE")
    if tuple(sorted(t)) != tuple(range(n)):
        raise ObstructionRefused("TOUR_PERMUTATION")
    return sum(c[t[i]][t[(i + 1) % n]] for i in range(n))


def conditional_minima(c, e):
    """Return (with_e, without_e) for the original complete symmetric matrix.

    A tour containing e=(u,v) can be oriented so v->u closes it, with
    first step from u not to v. An avoiding tour has neither first nor
    final neighbour v. One path DP, forbidding v only as a first step,
    therefore computes both minima. No LP prices or labels enter this DP.
    """
    n = _matrix(c)
    _edge(e, n)
    start, mark = e
    city = tuple(i for i in range(n) if i != start)
    p = len(city)
    stop = 1 << p
    tab = [None] * (stop * p)
    for j, v in enumerate(city):
        if v != mark:
            tab[(1 << j) * p + j] = c[start][v]
    for mask in range(1, stop):
        need = mask
        while need:
            bit = need & -need
            need ^= bit
            j = bit.bit_length() - 1
            prev = mask ^ bit
            if not prev:
                continue
            best = None
            left = prev
            while left:
                low = left & -left
                left ^= low
                k = low.bit_length() - 1
                prior = tab[prev * p + k]
                if prior is None:
                    continue
                d = prior + c[city[k]][city[j]]
                if best is None or d < best:
                    best = d
            tab[mask * p + j] = best
    both = [tab[(stop - 1) * p + j] + c[v][start]
            for j, v in enumerate(city)]
    return (both[city.index(mark)],
            min(both[j] for j, v in enumerate(city) if v != mark))


def label_of(minima):
    """Strict comparisons; tie represents existence of both event sides."""
    with_, without = minima
    if with_ > without:
        return "excluded"
    if with_ < without:
        return "required"
    return "optional"


def verify_obstruction(c, e, other, f, tier, receipt):
    """Recompute two feature keys and labels before returning accepted evidence.

    Receipt is (1, tier, key_c, e, key_other, f, feature_tuple, label_pair).
    The verifier's matrix/edge/tier parameters are the authority; a witness
    cannot redirect a caller to a different edge, matrix, or vocabulary.
    Type, canonical domain, and exact minima are checked anew.
    """
    n, m = _matrix(c), _matrix(other)
    _edge(e, n)
    _edge(f, m)
    if type(tier) is not str or tier not in ("V0", "V1"):
        raise ObstructionRefused("TIER")
    if type(receipt) is not tuple or len(receipt) != 8:
        raise ObstructionRefused("ENVELOPE")
    version, scope, kc, edge_c, kd, edge_d, vector, labels = receipt
    if type(version) is not int or version != 1:
        raise ObstructionRefused("VERSION")
    if type(scope) is not str or scope != tier:
        raise ObstructionRefused("BIND_TIER")
    if (type(kc) is not str or type(kd) is not str
            or kc != _matrix_key(c) or kd != _matrix_key(other)):
        raise ObstructionRefused("BIND_MATRIX")
    _edge(edge_c, n)
    _edge(edge_d, m)
    if (edge_c, edge_d) != (e, f):
        raise ObstructionRefused("BIND_EDGE")
    if type(vector) is not tuple or any(not _exact(x) for x in vector):
        raise ObstructionRefused("VECTOR_TYPE")
    if (type(labels) is not tuple or len(labels) != 2
            or any(type(y) is not str or y not in ("excluded", "optional", "required")
                   for y in labels)):
        raise ObstructionRefused("LABEL_TYPE")
    try:
        v, w = features(c, e, tier), features(other, f, tier)
    except ValueError as err:
        raise ObstructionRefused("VOCAB_DOMAIN") from err
    if (type(v) is not tuple or type(w) is not tuple
            or any(not _exact(x) for x in v+w)):
        raise ObstructionRefused("VOCAB_OUTPUT")
    if v != w:
        raise ObstructionRefused("NOT_EQUAL")
    if vector != v:
        raise ObstructionRefused("VECTOR_VALUE")
    a, b = conditional_minima(c, e), conditional_minima(other, f)
    # The 1/2 palette atlas claims the fixed dual/tree bounds are optimal
    # controls on this checked stratum, not on arbitrary graphs.
    if min(a) != n or min(b) != m:
        raise ObstructionRefused("ATLAS_STRATUM")
    y, z = label_of(a), label_of(b)
    if (y, z) != labels:
        raise ObstructionRefused("LABEL_VALUE")
    if y == z:
        raise ObstructionRefused("SAME_LABEL")
    return (tier, v, (y, z), (a, b))


def all_labels(c):
    """Exact optimum and all base labels using optimum-path union/intersection.

    A state stores best path cost and the union/intersection of *all* best
    path edge sets. For equal alternatives, union unions and intersection
    intersects; adding a common transition edge commutes with both.
    """
    n = _matrix(c)
    E = tuple((u, v) for u in range(n) for v in range(u + 1, n))
    ids = {e: 1 << j for j, e in enumerate(E)}
    bits = tuple(tuple(0 if i == j else ids[(min(i, j), max(i, j))]
                       for j in range(n)) for i in range(n))
    p = n - 1
    stop = 1 << p
    tab = [None] * (stop * p)
    for j in range(p):
        v = j + 1
        tab[(1 << j) * p + j] = (c[0][v], bits[0][v], bits[0][v])
    for mask in range(1, stop):
        need = mask
        while need:
            bit = need & -need
            need ^= bit
            j = bit.bit_length() - 1
            prev = mask ^ bit
            if not prev:
                continue
            best, any_, every = None, 0, 0
            left = prev
            while left:
                low = left & -left
                left ^= low
                k = low.bit_length() - 1
                d, a, z = tab[prev * p + k]
                d += c[k + 1][j + 1]
                q = bits[k + 1][j + 1]
                if best is None or d < best:
                    best, any_, every = d, a | q, z | q
                elif d == best:
                    any_ |= a | q
                    every &= z | q
            tab[mask * p + j] = (best, any_, every)
    best, any_, every = None, 0, 0
    for j in range(p):
        d, a, z = tab[(stop - 1) * p + j]
        d += c[0][j + 1]
        q = bits[0][j + 1]
        if best is None or d < best:
            best, any_, every = d, a | q, z | q
        elif d == best:
            any_ |= a | q
            every &= z | q
    return best, {e: ("required" if every & ids[e] else "optional"
                       if any_ & ids[e] else "excluded") for e in E}


def cohort_floor(cohort, tier):
    """Compute a sharp finite empirical F-only lower error bound.

    Each iterable item is (canonical matrix, iterable of distinct edges).
    Repeated items count as repeated instance weights; no nominal edge
    independence, bootstrap, or generalization assumption is made.
    """
    if type(tier) is not str or tier not in ("V0", "V1"):
        raise ObstructionRefused("TIER")
    by_key = {}
    labels = ("excluded", "optional", "required")
    for c, targets in cohort:
        n = _matrix(c)
        opt, labels_here = all_labels(c)
        if opt != n:
            raise ObstructionRefused("ATLAS_STRATUM")
        seen = set()
        for e in targets:
            _edge(e, n)
            if e in seen:
                raise ObstructionRefused("COHORT_DUPLICATE")
            seen.add(e)
            try:
                key = features(c, e, tier)
            except ValueError as err:
                raise ObstructionRefused("VOCAB_DOMAIN") from err
            if type(key) is not tuple or any(not _exact(x) for x in key):
                raise ObstructionRefused("VOCAB_OUTPUT")
            count = by_key.setdefault(key, [0, 0, 0])
            count[labels.index(labels_here[e])] += 1
    total = sum(sum(s) for s in by_key.values())
    errors = sum(sum(s) - max(s) for s in by_key.values())
    mixed = sum(sum(i != 0 for i in s) > 1 for s in by_key.values())
    return {"rows": total, "classes": len(by_key), "mixed": mixed,
            "unavoidable": errors,
            "fraction": Fraction(errors, total) if total else None,
            "labels": {q: sum(s[j] for s in by_key.values())
                       for j, q in enumerate(labels)}}
