"""Exact row-value orbit certificate for matchings connectivity, t = 2..18."""

from collections import Counter
from functools import cache, lru_cache
from math import factorial, prod


def _partitions(n, minimum=1):
    if not n:
        yield ()
    for first in range(minimum, n + 1):
        for tail in _partitions(n - first, first):
            yield (first,) + tail


def _degree(n):
    return (1 << (n - 1)) * factorial(n - 1)


def _path_rows(n):
    """Walk one oriented R-cycle; compress the unused frontier by relabelling."""

    def necklace(seq):
        forward = tuple(seq)
        backward = forward[::-1]
        return min(s[i:] + s[:i] for s in (forward, backward)
                   for i in range(len(s)))

    @lru_cache(maxsize=None)
    def extend(open_path, untouched):
        if not untouched and len(open_path) == 1:
            return (((open_path[0],), 1),)
        counts = Counter()

        def record(path, rings, closed=()):
            for tail, count in extend(path, tuple(sorted(rings))):
                counts[tuple(sorted(tail + closed))] += count

        # Choose one of the two orientations of an unused R edge on
        # the open alternating path; one can split off a closed part.
        last = open_path[-1]
        for i in range(len(open_path) - 1):
            record(open_path[:i] + (open_path[i] + last,) +
                   open_path[i + 1:-1][::-1], untouched)
            if i == len(open_path) - 2:
                record(open_path[:i + 1], untouched, (last,))
            else:
                ring = (open_path[i + 1] + last,) + open_path[i + 2:-1]
                record(open_path[:i + 1], untouched + (necklace(ring),))

        # Or enter one of the unused rings at a chosen port, incorporating
        # its entire residual path into the rooted open path.
        for j, ring in enumerate(untouched):
            rest = untouched[:j] + untouched[j + 1:]
            for i, value in enumerate(ring):
                for direction in (1, -1):
                    tail = tuple(ring[(i + direction * s) % len(ring)]
                                 for s in range(1, len(ring)))
                    record(open_path[:-1] + (last + value,) + tail, rest)
        return tuple(sorted(counts.items()))

    types = tuple(_partitions(n))
    rows = []
    sizes = []
    for p in types:
        hist = dict(extend((1,) * p[0], tuple((1,) * k for k in p[1:])))
        rows.append(tuple(hist.get(q, 0) for q in types))
        # Split labelled B edges into unordered blocks, then join each block.
        denom = prod(factorial(k) for k in p) * prod(
            factorial(m) for m in Counter(p).values())
        sizes.append(factorial(n) // denom * prod(_degree(k) for k in p))
    extend.cache_clear()
    return types, tuple(rows), tuple(sizes)


def _contraction_types(n, lower=1):
    if n == 0:
        yield ()
    for part in range(lower, n + 1):
        for tail in _contraction_types(n - part, part):
            yield (part,) + tail


def _necklace(weights):
    """Canonical cyclic sequence up to rotation and reversal."""
    forward = tuple(weights)
    backward = forward[::-1]
    return min(order[i:] + order[:i]
               for order in (forward, backward) for i in range(len(order)))


def _weighted_state(b, r, weight, unused):
    """Encode the two effective matchings as weight necklaces."""
    cycles = []
    seen = set()
    for start in unused:
        if start in seen:
            continue
        current = start
        weights = []
        while True:
            other = b[current]
            seen.add(current)
            seen.add(other)
            weights.append(weight[current])
            current = r[other]
            if current == start:
                break
        cycles.append(_necklace(weights))
    return tuple(sorted(cycles))


def _effective_matchings(state):
    """Realize weight necklaces as a labeled pair of matchings."""
    endpoints = 2 * sum(map(len, state))
    b = [0] * endpoints
    r = [0] * endpoints
    weight = [0] * endpoints
    start = 0
    for cycle in state:
        for i, w in enumerate(cycle):
            a = start + 2 * i
            next_a = start + 2 * ((i + 1) % len(cycle))
            b[a], b[a + 1] = a + 1, a
            r[a + 1], r[next_a] = next_a, a + 1
            weight[a] = weight[a + 1] = w
        start += 2 * len(cycle)
    return b, r, weight


def contraction_rows(n):
    """Return (increasing-part types, matrix rows, orbit populations).

    The first matching B determines the column type; the second matching R
    is the row representative. Each effective B edge is a path weighted by
    its count of original B edges. The effective R edges need no weights.
    """
    types = tuple(_contraction_types(n))

    @cache
    def future(state):
        b, r, weight = _effective_matchings(state)
        size = len(b)
        if size == 2:
            return (((weight[0],), 1),)
        counts = Counter()
        for v in range(1, size):
            # Closing R's alternating path now would strand the other
            # vertices, so this edge cannot lead to a one-cycle partner.
            if r[0] == v:
                continue
            r_next = r.copy()
            r_next[r[0]], r_next[r[v]] = r[v], r[0]
            if b[0] == v:
                b_next, weight_next, closed = b, weight, weight[0]
            else:
                b_next, weight_next, closed = b.copy(), weight.copy(), None
                p, q = b[0], b[v]
                b_next[p], b_next[q] = q, p
                weight_next[p] = weight_next[q] = weight[0] + weight[v]
            remaining = (i for i in range(1, size) if i != v)
            for parts, multiplicity in future(
                    _weighted_state(b_next, r_next, weight_next, remaining)):
                if closed is not None:
                    parts = tuple(sorted(parts + (closed,)))
                counts[parts] += multiplicity
        return tuple(sorted(counts.items()))

    rows, populations = [], []
    group_size = 2**n * factorial(n)
    for parts in types:
        histogram = dict(future(tuple((1,) * part for part in parts)))
        rows.append(tuple(histogram.get(kind, 0) for kind in types))
        stabilizer = 1
        for part, count in Counter(parts).items():
            stabilizer *= (2 * part)**count * factorial(count)
        populations.append(group_size // stabilizer)
    future.cache_clear()
    return types, tuple(rows), tuple(populations)


def _mv(a, x):
    return tuple(sum(ij * j for ij, j in zip(row, x)) for row in a)


def check_krylov_orbit(t, a, counts, q):
    """Return the exact rank certificate fields; refuse invalid records with ValueError.

    a, counts and q are offered as tuples of exact Python integers. Matrix
    coordinates use increasing partitions in lexicographic order. q is low degree first.
    """
    if type(t) is not int or t not in range(2, 19, 2):
        raise ValueError("T: even t from 2 to 18 required")
    n = t // 2
    p = sum(1 for _ in _partitions(n))
    if (type(a) is not tuple or len(a) != p or
            any(type(row) is not tuple or len(row) != p or
                any(type(x) is not int or x < 0 for x in row) for row in a) or
            type(counts) is not tuple or len(counts) != p or
            any(type(x) is not int or x < 1 for x in counts) or
            type(q) is not tuple or not 1 <= len(q) <= p + 1 or
            any(type(x) is not int for x in q) or
            (len(q) > 1 and not q[-1])):
        raise ValueError("S: table, counts or polynomial malformed")
    if not q[0]:
        raise ValueError("Q0: zero constant")
    direct = _path_rows(n)
    contraction = contraction_rows(n)
    if direct != contraction:
        raise ValueError("D: independent quotient constructions disagree")
    kinds, trusted_a, trusted_counts = direct
    if a != trusted_a:
        raise ValueError("A: incorrect offered matrix")
    if counts != trusted_counts:
        raise ValueError("O: incorrect offered orbit counts")
    unit = kinds.index((1,) * n)
    u = (0,) * p
    for c in reversed(q):
        u = _mv(a, u)
        u = u[:unit] + (u[unit] + c,) + u[unit + 1:]
    if any(_mv(a, u)):
        raise ValueError("K: nonzero quotient Krylov residual")
    total = prod(range(1, t, 2))
    kernel = total * u[unit] // q[0]
    # Divisibility, range, and orbit mass are theorem consequences of
    # the preceding exact checks, proved in LEMMA-KR-Q.md.
    return dict(t=t, N=total, D=_degree(n), types=p, degree=len(q),
                q0=q[0], u0=u[unit], kernel_dimension=kernel,
                rank=total - kernel)
