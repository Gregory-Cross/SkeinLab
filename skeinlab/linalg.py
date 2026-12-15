"""Exact rank of an integer table over Q and over GF(p), with certificates.

Proposer only: its output is trusted for nothing until skeinlab.linalg_check accepts it.

certify_rank(T, field) returns a certificate (a JSON-ready dict) for rank r:
  (a) lower bound: minor_rows, minor_cols (r each) whose r x r minor is nonzero in the field;
  (b) upper bound: basis_rows (r row indices) and, for every other row i, exact coefficients
      c_i with T[i] = sum_j c_i[j] * T[basis_rows[j]] in the field.
Together (a) and (b) say rank(T) = r over that field.

Method. Over GF(p): one pass of row reduction, keeping each row that is independent of the
earlier kept rows (its index joins basis_rows, its pivot column joins minor_cols); the kept
rows' minor is triangular up to unit row operations, so it is nonsingular. Each reduced row
carries the combination of original kept rows it equals, so a row that reduces to zero yields
its coefficients directly. GF(2) rows are bitsets. Over Q: the same pass is run mod the prime
2^61 - 1 to propose rows and columns; the minor is then nonzero over Q (it is nonzero mod p).
Rational coefficients come from the exact rational inverse of the minor, and every row is
verified exactly; if some row fails (possible only when the rank over Q exceeds the rank mod
p), the rank is recomputed by exact rational elimination.

Field names: "Q", or "GF(p)" for a prime p.
"""
from fractions import Fraction
from itertools import repeat
from operator import add, mul, sub

P_LARGE = 2305843009213693951  # 2^61 - 1, a Mersenne prime


def field_name(p):
    return "Q" if p is None else "GF(" + str(p) + ")"


def _axpy(acc, a, row):
    """acc + a * row, elementwise."""
    return list(map(add, acc, map(mul, repeat(a), row)))


def _profile_gf2(T):
    basis = []  # (pivot, bits, combo bits over basis positions)
    rows, cols, coeffs = [], [], []
    for i, row in enumerate(T):
        v = 0
        for c, x in enumerate(row):
            if x & 1:
                v |= 1 << c
        combo = 0
        for c, b, cb in basis:
            if v >> c & 1:
                v ^= b
                combo ^= cb
        if v:
            pos = len(rows)
            basis.append(((v & -v).bit_length() - 1, v, combo | (1 << pos)))
            rows.append(i)
            cols.append((v & -v).bit_length() - 1)
        else:
            coeffs.append((i, combo))
    r = len(rows)
    out = [[i, [combo >> j & 1 for j in range(r)]] for i, combo in coeffs]
    return rows, cols, out


def _profile_mod(T, p, want_coeffs=True):
    if p == 2:
        rows, cols, out = _profile_gf2(T)
        return rows, cols, out
    basis = []  # (pivot col, normalised reduced row, combo dict {basis pos: coeff})
    rows, cols, pending = [], [], []
    for i, row in enumerate(T):
        v = [x % p for x in row]
        combo = {}
        for c, b, cb in basis:
            f = v[c] % p
            if f:
                v = list(map(sub, v, map(mul, repeat(f), b)))
                if want_coeffs:
                    for pos, val in cb.items():
                        combo[pos] = (combo.get(pos, 0) + f * val) % p
        v = [x % p for x in v]
        piv = next((c for c, x in enumerate(v) if x), None)
        if piv is None:
            pending.append((i, combo))
            continue
        inv = pow(v[piv], p - 2, p)
        v = [(a * inv) % p for a in v]
        pos = len(rows)
        # new basis row = inv * (T[i] - sum combo)  in terms of original kept rows
        cb = {q: (-val * inv) % p for q, val in combo.items()} if want_coeffs else {}
        cb[pos] = inv
        basis.append((piv, v, cb))
        rows.append(i)
        cols.append(piv)
    r = len(rows)
    out = []
    if want_coeffs:
        for i, combo in pending:
            out.append([i, [combo.get(j, 0) % p for j in range(r)]])
    return rows, cols, out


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


def _gcd(a, b):
    while b:
        a, b = b, a % b
    return abs(a)


def integer_inverse(A):
    """(D, B) with D a positive integer and B an integer matrix, A^-1 = B / D exactly."""
    inv = _inverse_q(A)
    D = 1
    for row in inv:
        for x in row:
            D = D * x.denominator // _gcd(D, x.denominator)
    return D, [[x.numerator * (D // x.denominator) for x in row] for row in inv]


def _coefficients_q(T, rows, cols):
    """Rational coefficients for every non-basis row, or None if some row does not recombine."""
    in_basis = set(rows)
    others = [i for i in range(len(T)) if i not in in_basis]
    if not others:
        return []
    D, B = integer_inverse([[T[r][c] for c in cols] for r in rows])
    r = len(rows)
    basis_rows = [T[b] for b in rows]
    out = []
    for i in others:
        nums = [0] * r
        for t, c in enumerate(cols):
            x = T[i][c]
            if x:
                nums = _axpy(nums, x, B[t])
        acc = [0] * len(T[i])
        for a, brow in zip(nums, basis_rows):
            if a:
                acc = _axpy(acc, a, brow)
        if acc != [D * x for x in T[i]]:
            return None
        out.append([i, [str(Fraction(a, D)) for a in nums]])
    return out


def certify_rank(T, p=None):
    """Certificate of the rank of integer matrix T over Q (p None) or GF(p)."""
    if p is None:
        rows, cols, _ = _profile_mod(T, P_LARGE, want_coeffs=False)
        coeffs = _coefficients_q(T, rows, cols)
        method = "rows/cols proposed mod 2^61-1"
        if coeffs is None:
            rows, cols = _profile_q(T)
            coeffs = _coefficients_q(T, rows, cols)
            method = "rows/cols by exact rational elimination (mod-p proposal fell short)"
            if coeffs is None:
                raise ArithmeticError("rational recombination failed after exact elimination")
    else:
        rows, cols, coeffs = _profile_mod(T, p)
        method = "row reduction mod p" + (" (bitsets)" if p == 2 else "")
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
