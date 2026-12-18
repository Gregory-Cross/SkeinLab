"""Propose an integral rational-Krylov certificate in orbit coordinates."""

from fractions import Fraction
from math import gcd, lcm

from .krylov_orbit_check import _path_rows


def _step(a, v):
    return [sum(x * y for x, y in zip(row, v)) for row in a]


def _annihilator(a, first):
    """First dependence among e, Ae, ...; rows remember original coefficients."""
    size = len(a)
    v = [int(i == first) for i in range(size)]
    basis = []
    for k in range(size + 1):
        col = list(map(Fraction, v))
        weights = [Fraction(int(j == k)) for j in range(k + 1)]
        for pivot, earlier, combination in basis:
            factor = col[pivot]
            if factor:
                for i, x in enumerate(earlier):
                    col[i] -= factor * x
                for i, x in enumerate(combination):
                    weights[i] -= factor * x
        pivot = next((i for i, x in enumerate(col) if x), None)
        if pivot is None:
            scale = lcm(*(x.denominator for x in weights))
            coeffs = tuple(int(x * scale) for x in weights)
            common = gcd(*coeffs)
            return tuple(x // common for x in coeffs)
        divisor = col[pivot]
        basis.append((pivot, [x / divisor for x in col],
                      [x / divisor for x in weights]))
        v = _step(a, v)
    raise ArithmeticError("Krylov dependence not found")


def propose_krylov_orbit(t):
    """Return (quotient, orbit counts, q); the checker need not trust any."""
    if type(t) is not int or t not in range(2, 19, 2):
        raise ValueError("even t from 2 to 18 required")
    n = t // 2
    labels, matrix, orbit_counts = _path_rows(n)
    p = _annihilator(matrix, labels.index((1,) * n))
    # The minimal polynomial on this cyclic subspace is squarefree:
    # it divides the minimal polynomial of the symmetric original H.
    q = p if p[0] else p[1:]
    if not q or not q[0]:
        raise ArithmeticError("expected at most one factor x")
    return matrix, orbit_counts, q
