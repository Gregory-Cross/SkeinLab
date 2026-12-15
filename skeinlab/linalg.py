"""Exact rank of an integer table over Q and over GF(p), with certificates.

Proposer only: its output is trusted for nothing until skeinlab.linalg_check accepts it.

certify_rank(T, field) returns a certificate (a JSON-ready dict) for rank r:
  (a) lower bound: minor_rows, minor_cols (r each) whose r x r minor is nonzero in the field;
  (b) upper bound: basis_rows (r row indices) and, for every other row i, exact coefficients
      c_i with T[i] = sum_j c_i[j] * T[basis_rows[j]] in the field.
Together (a) and (b) say rank(T) = r over that field.

Method. Over GF(p): one pass of row reduction, keeping each row that is independent of the
earlier kept rows (its index joins basis_rows, its pivot column joins minor_cols); the kept
rows' minor is triangular up to unit row operations, so it is nonsingular. Coefficients come
from the inverse of that minor. Over Q: the same pass is run mod the prime 2^61 - 1 to propose
rows and columns. The minor is then nonzero over Q (it is nonzero mod p). Rational
coefficients are computed from the exact rational inverse of the minor; if some row fails to
recombine exactly (possible only when the rank over Q exceeds the rank mod p), the rank is
recomputed by exact rational elimination.

Field names: "Q", or "GF(p)" for a prime p.
"""
from fractions import Fraction

P_LARGE = 2305843009213693951  # 2^61 - 1, a Mersenne prime


def field_name(p):
    return "Q" if p is None else "GF(" + str(p) + ")"


def _profile_mod(T, p):
    basis = []  # list of (pivot col, normalised reduced row)
    rows, cols = [], []
    ncols = len(T[0]) if T else 0
    for i, row in enumerate(T):
        v = [x % p for x in row]
        for c, b in basis:
            f = v[c]
            if f:
                v = [(a - f * bb) % p for a, bb in zip(v, b)]
        piv = next((c for c in range(ncols) if v[c]), None)
        if piv is None:
            continue
        inv = pow(v[piv], p - 2, p)
        v = [(a * inv) % p for a in v]
        basis.append((piv, v))
        rows.append(i)
        cols.append(piv)
    return rows, cols


def _inverse_mod(A, p):
    n = len(A)
    M = [[x % p for x in row] + [1 if i == j else 0 for j in range(n)] for i, row in enumerate(A)]
    for c in range(n):
        piv = next(r for r in range(c, n) if M[r][c])
        M[c], M[piv] = M[piv], M[c]
        inv = pow(M[c][c], p - 2, p)
        M[c] = [(x * inv) % p for x in M[c]]
        for r in range(n):
            if r != c and M[r][c]:
                f = M[r][c]
                M[r] = [(a - f * b) % p for a, b in zip(M[r], M[c])]
    return [row[n:] for row in M]


def _recip(x):
    x = Fraction(x)
    return Fraction(x.denominator, x.numerator)


def _inverse_q(A):
    n = len(A)
    M = [[Fraction(x) for x in row] + [Fraction(1 if i == j else 0) for j in range(n)]
         for i, row in enumerate(A)]
    for c in range(n):
        piv = next(r for r in range(c, n) if M[r][c] != 0)
        M[c], M[piv] = M[piv], M[c]
        inv = _recip(M[c][c])
        M[c] = [x * inv for x in M[c]]
        for r in range(n):
            if r != c and M[r][c] != 0:
                f = M[r][c]
                M[r] = [a - f * b for a, b in zip(M[r], M[c])]
    return [row[n:] for row in M]


def _profile_q(T):
    basis = []
    rows, cols = [], []
    ncols = len(T[0]) if T else 0
    for i, row in enumerate(T):
        v = [Fraction(x) for x in row]
        for c, b in basis:
            f = v[c]
            if f != 0:
                v = [a - f * bb for a, bb in zip(v, b)]
        piv = next((c for c in range(ncols) if v[c] != 0), None)
        if piv is None:
            continue
        inv = _recip(v[piv])
        v = [a * inv for a in v]
        basis.append((piv, v))
        rows.append(i)
        cols.append(piv)
    return rows, cols


def _coefficients_q(T, rows, cols):
    """Rational coefficients for every non-basis row, or None if some row does not recombine."""
    in_basis = set(rows)
    others = [i for i in range(len(T)) if i not in in_basis]
    if not others:
        return []
    minor = [[T[r][c] for c in cols] for r in rows]
    inv = _inverse_q(minor)
    r = len(rows)
    out = []
    for i in others:
        rhs = [T[i][c] for c in cols]
        coef = [sum((rhs[t] * inv[t][j] for t in range(r)), Fraction(0)) for j in range(r)]
        den = 1
        for x in coef:
            den = den * x.denominator // _gcd(den, x.denominator)
        ints = [x.numerator * (den // x.denominator) for x in coef]
        for col in range(len(T[i])):
            if sum(a * T[b][col] for a, b in zip(ints, rows)) != den * T[i][col]:
                return None
        out.append([i, [str(x) for x in coef]])
    return out


def _gcd(a, b):
    while b:
        a, b = b, a % b
    return abs(a)


def certify_rank(T, p=None):
    """Certificate of the rank of integer matrix T over Q (p None) or GF(p)."""
    if p is None:
        rows, cols = _profile_mod(T, P_LARGE)
        coeffs = _coefficients_q(T, rows, cols)
        method = "rows/cols proposed mod 2^61-1"
        if coeffs is None:
            rows, cols = _profile_q(T)
            coeffs = _coefficients_q(T, rows, cols)
            method = "rows/cols by exact rational elimination (mod-p proposal fell short)"
            if coeffs is None:
                raise ArithmeticError("rational recombination failed after exact elimination")
    else:
        rows, cols = _profile_mod(T, p)
        in_basis = set(rows)
        others = [i for i in range(len(T)) if i not in in_basis]
        coeffs = []
        if others:
            inv = _inverse_mod([[T[r][c] for c in cols] for r in rows], p)
            r = len(rows)
            for i in others:
                rhs = [T[i][c] % p for c in cols]
                coef = [sum(rhs[t] * inv[t][j] for t in range(r)) % p for j in range(r)]
                coeffs.append([i, coef])
        method = "row reduction mod p"
    return {
        "field": field_name(p),
        "p": p,
        "rank": len(rows),
        "minor_rows": list(rows),
        "minor_cols": list(cols),
        "basis_rows": list(rows),
        "coefficients": coeffs,
        "method": method,
    }
