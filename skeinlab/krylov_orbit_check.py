"""Exact row-value orbit certificate for matchings connectivity, t = 2..20."""


class OrbitRefused(ValueError):
    """The offered orbit certificate was not checked."""


def _partitions(n, minimum=1):
    if not n:
        yield ()
    for first in range(minimum, n + 1):
        for tail in _partitions(n - first, first):
            yield (first,) + tail


def _product(items):
    result = 1
    for item in items:
        result *= item
    return result


def _factorial(k):
    return _product(range(1, k + 1))


def _multiplicities(parts):
    counts = {}
    for part in parts:
        counts[part] = counts.get(part, 0) + 1
    return counts


def _degree(n):
    return (1 << (n - 1)) * _factorial(n - 1)


def _path_necklace(seq):
    forward = tuple(seq)
    backward = forward[::-1]
    return min(s[i:] + s[:i] for s in (forward, backward)
               for i in range(len(s)))


def _path_record(counts, path, rings, closed, memo):
    for tail, count in _path_extend(path, tuple(sorted(rings)), memo):
        parts = tuple(sorted(tail + closed))
        counts[parts] = counts.get(parts, 0) + count


def _path_extend(open_path, untouched, memo):
    key = open_path, untouched
    if key in memo:
        return memo[key]
    if not untouched and len(open_path) == 1:
        return (((open_path[0],), 1),)
    counts = {}

    # Choose an orientation of an unused R edge on the open alternating
    # path; one of the choices can split off a closed part.
    last = open_path[-1]
    for i in range(len(open_path) - 1):
        _path_record(counts, open_path[:i] + (open_path[i] + last,) +
                     open_path[i + 1:-1][::-1], untouched, (), memo)
        if i == len(open_path) - 2:
            _path_record(counts, open_path[:i + 1], untouched, (last,), memo)
        else:
            ring = (open_path[i + 1] + last,) + open_path[i + 2:-1]
            _path_record(counts, open_path[:i + 1],
                         untouched + (_path_necklace(ring),), (), memo)

    # Or enter one of the unused rings at a chosen port, incorporating
    # its entire residual path into the rooted open path.
    for j, ring in enumerate(untouched):
        rest = untouched[:j] + untouched[j + 1:]
        for i, value in enumerate(ring):
            for direction in (1, -1):
                tail = tuple(ring[(i + direction * s) % len(ring)]
                             for s in range(1, len(ring)))
                _path_record(counts, open_path[:-1] + (last + value,) + tail,
                             rest, (), memo)
    memo[key] = tuple(sorted(counts.items()))
    return memo[key]


def path_rows(n):
    """Walk one oriented R cycle; compress the unused frontier by relabelling."""
    types = tuple(_partitions(n))
    rows = []
    sizes = []
    memo = {}
    for p in types:
        hist = dict(_path_extend((1,) * p[0], tuple((1,) * k for k in p[1:]), memo))
        rows.append(tuple(hist.get(q, 0) for q in types))
        # Split labelled B edges into unordered blocks, then join each block.
        denom = _product(_factorial(k) for k in p) * _product(
            _factorial(m) for m in _multiplicities(p).values())
        sizes.append(_factorial(n) // denom * _product(_degree(k) for k in p))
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


def _contraction_future(state, memo):
    if state in memo:
        return memo[state]
    b, r, weight = _effective_matchings(state)
    size = len(b)
    if size == 2:
        return (((weight[0],), 1),)
    counts = {}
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
        next_state = _weighted_state(b_next, r_next, weight_next, remaining)
        for parts, multiplicity in _contraction_future(next_state, memo):
            if closed is not None:
                parts = tuple(sorted(parts + (closed,)))
            counts[parts] = counts.get(parts, 0) + multiplicity
    memo[state] = tuple(sorted(counts.items()))
    return memo[state]


def contraction_rows(n):
    """Return (increasing-part types, matrix rows, orbit populations).

    The first matching B determines the column type; the second matching R
    is the row representative. Each effective B edge is a path weighted by
    its count of original B edges. The effective R edges need no weights.
    """
    types = tuple(_contraction_types(n))
    rows, populations = [], []
    memo = {}
    group_size = (1 << n) * _factorial(n)
    for parts in types:
        histogram = dict(_contraction_future(tuple((1,) * part for part in parts), memo))
        rows.append(tuple(histogram.get(kind, 0) for kind in types))
        stabilizer = 1
        for part, count in _multiplicities(parts).items():
            stabilizer *= (2 * part)**count * _factorial(count)
        populations.append(group_size // stabilizer)
    return types, tuple(rows), tuple(populations)


def _mv(a, x):
    return tuple(sum(ij * j for ij, j in zip(row, x)) for row in a)


def check_krylov_orbit(t, a, counts, q):
    """Return the exact rank certificate fields, or raise OrbitRefused.

    a, counts and q are offered as tuples of exact Python integers. Matrix
    coordinates use increasing partitions in lexicographic order. q is low degree first.
    """
    if type(t) is not int:
        raise OrbitRefused("T_TYPE: t must be an exact int")
    if t not in range(2, 21, 2):
        raise OrbitRefused("T_RANGE: t must be even and in 2..20")
    n = t // 2
    p = sum(1 for _ in _partitions(n))
    if type(a) is not tuple:
        raise OrbitRefused("A_TYPE: matrix must be an exact tuple")
    if len(a) != p:
        raise OrbitRefused("A_ROWS: matrix row count disagrees with type count")
    for row in a:
        if type(row) is not tuple:
            raise OrbitRefused("ROW_TYPE: matrix rows must be exact tuples")
        if len(row) != p:
            raise OrbitRefused("ROW_SIZE: matrix rows must match type count")
        for x in row:
            if type(x) is not int:
                raise OrbitRefused("ENTRY_TYPE: matrix entries must be exact ints")
            if x < 0:
                raise OrbitRefused("ENTRY_SIGN: matrix entries must be nonnegative")
    if type(counts) is not tuple:
        raise OrbitRefused("O_TYPE: orbit counts must be an exact tuple")
    if len(counts) != p:
        raise OrbitRefused("O_SIZE: orbit count tuple must match type count")
    for x in counts:
        if type(x) is not int:
            raise OrbitRefused("COUNT_TYPE: orbit counts must be exact ints")
        if x < 1:
            raise OrbitRefused("COUNT_SIGN: orbit counts must be positive")
    if type(q) is not tuple:
        raise OrbitRefused("Q_TYPE: polynomial must be an exact tuple")
    if not 1 <= len(q) <= p + 1:
        raise OrbitRefused("Q_SIZE: polynomial coefficient count must be in 1..p+1")
    for x in q:
        if type(x) is not int:
            raise OrbitRefused("COEFF_TYPE: polynomial coefficients must be exact ints")
    if len(q) > 1 and not q[-1]:
        raise OrbitRefused("Q_LEAD: polynomial must have no trailing zero")
    if not q[0]:
        raise OrbitRefused("Q0: zero constant")

    direct = path_rows(n)
    contraction = contraction_rows(n)
    if direct != contraction:
        raise OrbitRefused("D: independent quotient constructions disagree")
    kinds, trusted_a, trusted_counts = direct
    if a != trusted_a:
        raise OrbitRefused("A: incorrect offered matrix")
    if counts != trusted_counts:
        raise OrbitRefused("O: incorrect offered orbit counts")
    unit = kinds.index((1,) * n)
    u = (0,) * p
    for c in reversed(q):
        u = _mv(a, u)
        u = u[:unit] + (u[unit] + c,) + u[unit + 1:]
    if any(_mv(a, u)):
        raise OrbitRefused("K: nonzero quotient Krylov residual")

    # These two tests guard against faults shared by both constructors; an exact
    # quotient alone would make them mathematical consequences, not optional checks.
    total = _product(range(1, t, 2))
    kernel, remainder = divmod(total * u[unit], q[0])
    if remainder:
        raise OrbitRefused("DIV: trace numerator is not divisible by q0")
    if not 0 <= kernel <= total:
        raise OrbitRefused("RANGE: kernel dimension is outside 0..N")

    degree = _degree(n)
    if sum(counts) != total:
        raise OrbitRefused("MASS: orbit populations do not sum to N")
    if any(sum(row) != degree for row in a):
        raise OrbitRefused("DEGREE: quotient row total differs from D")
    if any(counts[i] * a[i][j] != counts[j] * a[j][i]
           for i in range(p) for j in range(i)):
        raise OrbitRefused("BALANCE: quotient violates weighted reciprocity")
    return dict(t=t, N=total, D=degree, types=p, degree=len(q),
                q0=q[0], u0=u[unit], kernel_dimension=kernel,
                rank=total - kernel)
