"""Propose an integral Krylov certificate, in orbit coordinates."""

from skeinlab.krylov_orbit_check import path_rows


def _step(a, v):
    return [sum(x * y for x, y in zip(row, v)) for row in a]


def _gcd(a, b):
    a, b = abs(a), abs(b)
    while b:
        a, b = b, a % b
    return a


def _primitive(col, weights):
    common = 0
    for value in col + weights:
        common = _gcd(common, value)
    if common > 1:
        return [x // common for x in col], [x // common for x in weights]
    return col, weights


def _annihilator(a, first):
    """First Krylov dependence, by integer cross-multiplication.

    Each reduced column still equals the combination of original Krylov
    columns specified by its weights. Scaling both lists together is exact.
    """
    size = len(a)
    v = [int(i == first) for i in range(size)]
    basis = []
    for k in range(size + 1):
        col = v[:]
        weights = [0] * k + [1]
        for pivot, earlier, combination in basis:
            factor = col[pivot]
            if factor:
                scale = earlier[pivot]
                col = [scale * x - factor * y for x, y in zip(col, earlier)]
                weights = [scale * x for x in weights]
                for i, x in enumerate(combination):
                    weights[i] -= factor * x
                col, weights = _primitive(col, weights)
        pivot = next((i for i, x in enumerate(col) if x), None)
        if pivot is None:
            _, weights = _primitive(col, weights)
            return tuple(weights if weights[-1] > 0 else [-x for x in weights])
        basis.append((pivot, col, weights))
        v = _step(a, v)
    raise ArithmeticError("Krylov dependence not found")


def propose_krylov_orbit(t):
    """Return (quotient, orbit counts, q); no part is authoritative."""
    if type(t) is not int or t not in range(2, 21, 2):
        raise ValueError("even t from 2 to 20 required")
    n = t // 2
    labels, matrix, orbit_counts = path_rows(n)
    p = _annihilator(matrix, labels.index((1,) * n))
    # The minimal polynomial on this cyclic subspace is squarefree,
    # as it divides the minimal polynomial of the symmetric original H.
    q = p if p[0] else p[1:]
    if not q or not q[0]:
        raise ArithmeticError("expected at most one factor x")
    return matrix, orbit_counts, q
