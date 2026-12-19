"""Independent checker for rank certificates. Does not import skeinlab.linalg.

check_certificate(T, cert, field) -> (ok, reason): field is the field asked for (None for Q, the prime p for GF(p)); a
certificate over another field is refused (card D8-2, outside review M5: [[2]] has rank 1 over Q and 0 over GF(2)).

(a) Lower bound: the r x r minor T[minor_rows][minor_cols] must be nonzero.
    Over Q: det(minor) mod CHECK_PRIME by Bareiss in GF(CHECK_PRIME); a nonzero residue proves
    det(minor) != 0, since the entries are integers and det(A mod p) = det(A) mod p. Only if
    that residue is 0 does the checker fall back to fraction-free Bareiss over the integers
    (exact determinant). CHECK_PRIME = 2^31 - 1 is the checker's own choice, distinct from the
    proposer's 2^61 - 1 (owner-accepted method, card A02).
    Over GF(p): Bareiss elimination carried out in GF(p) (each exact Bareiss quotient taken as
    multiplication by a modular inverse; pivots chosen nonzero mod p), which gives
    det(minor) mod p.
(b) Upper bound: every row of T not in basis_rows must equal the stated combination of the
    basis rows, checked entry by entry: over Q by clearing denominators and comparing
    integers, over GF(p) by comparing residues. Basis rows are trivially combinations of
    themselves. A rank-r claim passes only if (a) and (b) both hold with the same r.
Indices must be distinct and in range; Q coefficients must be strings of the form a or a/b.
"""
import re
from fractions import Fraction
from itertools import repeat
from operator import add, mul, sub

_QRE = re.compile(r"^-?[0-9]+(/[0-9]+)?$")
CHECK_PRIME = 2147483647  # 2^31 - 1


def _combine(coefs, rows, ncols):
    """sum_j coefs[j] * rows[j], elementwise, over the integers."""
    acc = [0] * ncols
    for a, row in zip(coefs, rows):
        if a:
            acc = list(map(add, acc, map(mul, repeat(a), row)))
    return acc


def det_nonzero_q(A):
    """(nonzero?, how) for an integer matrix: residue mod CHECK_PRIME, else exact Bareiss."""
    if bareiss_det_mod(A, CHECK_PRIME) != 0:
        return True, "det mod 2^31-1 nonzero"
    return bareiss_det_int(A) != 0, "exact integer Bareiss"


def bareiss_det_int(A):
    """Exact integer determinant by Bareiss's fraction-free elimination (with row swaps)."""
    n = len(A)
    if n == 0:
        return 1
    A = [list(row) for row in A]
    sign = 1
    prev = 1
    for k in range(n - 1):
        if A[k][k] == 0:
            swap = next((r for r in range(k + 1, n) if A[r][k] != 0), None)
            if swap is None:
                return 0
            A[k], A[swap] = A[swap], A[k]
            sign = -sign
        akk = A[k][k]
        rowk = A[k]
        for i in range(k + 1, n):
            rowi = A[i]
            aik = rowi[k]
            for j in range(k + 1, n):
                num = rowi[j] * akk - aik * rowk[j]
                q, rem = divmod(num, prev)
                if rem:
                    raise ArithmeticError("Bareiss quotient not exact; bug")
                rowi[j] = q
            rowi[k] = 0
        prev = akk
    return sign * A[n - 1][n - 1]


def bareiss_det_mod(A, p):
    """det(A) mod p by Bareiss elimination in GF(p)."""
    n = len(A)
    if n == 0:
        return 1 % p
    A = [[x % p for x in row] for row in A]
    sign = 1
    prev_inv = 1
    for k in range(n - 1):
        if A[k][k] == 0:
            swap = next((r for r in range(k + 1, n) if A[r][k] != 0), None)
            if swap is None:
                return 0
            A[k], A[swap] = A[swap], A[k]
            sign = -sign
        akk = A[k][k]
        tail_k = A[k][k + 1:]
        for i in range(k + 1, n):
            rowi = A[i]
            aik = rowi[k]
            rowi[k + 1:] = [((x * akk - aik * y) * prev_inv) % p for x, y in zip(rowi[k + 1:], tail_k)]
            rowi[k] = 0
        prev_inv = pow(akk, p - 2, p)
    return (sign * A[n - 1][n - 1]) % p


def _parse_field(cert):
    field = cert.get("field")
    if field == "Q":
        if cert.get("p") is not None:
            return None, "field Q with a prime"
        return None, None
    p = cert.get("p")
    if not isinstance(p, int) or isinstance(p, bool) or field != "GF(" + str(p) + ")" or p < 2:
        return None, "bad field/prime"
    if not is_prime_u64(p):
        return None, "p is not a prime below 2^64"
    return p, None


def is_prime_u64(n):
    """Deterministic Miller-Rabin; exact for n < 3.3 * 10^24 with these bases."""
    if n < 2:
        return False
    bases = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41)
    for b in bases:
        if n % b == 0:
            return n == b
    if n >= 1 << 64:
        return False
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for b in bases:
        x = pow(b, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def _valid_index_list(xs, bound, r):
    if not isinstance(xs, list) or len(xs) != r:
        return False
    if any((not isinstance(x, int)) or isinstance(x, bool) or x < 0 or x >= bound for x in xs):
        return False
    return len(set(xs)) == r


def is_int_matrix(T):
    """True iff T is a list of lists, all of one length, of Python ints (bool excluded)."""
    if not isinstance(T, list) or not all(isinstance(row, list) for row in T):
        return False
    ncols = len(T[0]) if T else 0
    return all(len(row) == ncols and all(type(x) is int for x in row) for row in T)


def check_integer_inverse(M, d, B):
    """(ok, reason): M B == d I exactly with d > 0, so M^-1 = B / d. Independent of linalg."""
    r = len(M)
    if type(d) is not int or d <= 0:
        return False, "inverse denominator must be a positive int"
    if not is_int_matrix(M) or not is_int_matrix(B) or len(B) != r or any(len(row) != r for row in M + B):
        return False, "inverse has the wrong shape or non-int entries"
    cols = [[B[t][j] for t in range(r)] for j in range(r)]
    for i in range(r):
        for j in range(r):
            if sum(map(mul, M[i], cols[j])) != (d if i == j else 0):
                return False, "M B != d I at (" + str(i) + ", " + str(j) + ")"
    return True, "M B = d I checked exactly"


def check_mod_inverse(M, B, p):
    """(ok, reason): M B == I mod p (p prime). Independent of linalg."""
    r = len(M)
    if not is_prime_u64(p):
        return False, "p is not a prime below 2^64"
    if not is_int_matrix(M) or not is_int_matrix(B) or len(B) != r or any(len(row) != r for row in M + B):
        return False, "inverse has the wrong shape or non-int entries"
    cols = [[B[t][j] for t in range(r)] for j in range(r)]
    for i in range(r):
        for j in range(r):
            if (sum(map(mul, M[i], cols[j])) - (1 if i == j else 0)) % p:
                return False, "M B != I mod p at (" + str(i) + ", " + str(j) + ")"
    return True, "M B = I mod p checked"


def check_certificate(T, cert, field):
    if not is_int_matrix(T):
        return False, "table is not a rectangular matrix of ints"
    nrows = len(T)
    ncols = len(T[0]) if T else 0
    p, err = _parse_field(cert)
    if err:
        return False, err
    if type(field) not in (int, type(None)) or p != field:
        return False, "the certificate is over " + str(cert.get("field")) + ", not the field asked for"
    r = cert.get("rank")
    if not isinstance(r, int) or isinstance(r, bool) or r < 0 or r > min(nrows, ncols):
        return False, "bad rank"
    R, C, B = cert.get("minor_rows"), cert.get("minor_cols"), cert.get("basis_rows")
    if not _valid_index_list(R, nrows, r) or not _valid_index_list(C, ncols, r):
        return False, "bad minor indices"
    if not _valid_index_list(B, nrows, r):
        return False, "bad basis indices"
    minor = [[T[i][j] for j in C] for i in R]
    if p is None:
        nonzero, how = det_nonzero_q(minor)
        if not nonzero:
            return False, "minor determinant is 0 over Q"
    else:
        how = "Bareiss in GF(p)"
        det = bareiss_det_mod(minor, p)
        if det == 0:
            return False, "minor determinant is 0 mod p"
    basis_set = set(B)
    coeffs = cert.get("coefficients")
    if not isinstance(coeffs, list):
        return False, "coefficients missing"
    seen = set()
    for entry in coeffs:
        if not isinstance(entry, list) or len(entry) != 2:
            return False, "bad coefficient entry"
        i, cs = entry
        if not isinstance(i, int) or isinstance(i, bool) or not (0 <= i < nrows) or i in basis_set or i in seen:
            return False, "bad coefficient row index"
        seen.add(i)
        if not isinstance(cs, list) or len(cs) != r:
            return False, "coefficient vector has wrong length"
        if p is None:
            if not all(isinstance(s, str) and _QRE.fullmatch(s) for s in cs):
                return False, "Q coefficient not of the form a or a/b"
            try:
                fr = [Fraction(s) for s in cs]
            except (ValueError, ZeroDivisionError) as exc:
                return False, "Q coefficient does not parse: " + type(exc).__name__
            den = 1
            for x in fr:
                a, b = den, x.denominator
                while b:
                    a, b = b, a % b
                den = den * x.denominator // a
            ints = [x.numerator * (den // x.denominator) for x in fr]
            lhs = _combine(ints, [T[b] for b in B], ncols)
            for col, (x, y) in enumerate(zip(lhs, T[i])):
                if x != den * y:
                    return False, "row " + str(i) + " does not recombine at column " + str(col)
        else:
            if not all(isinstance(x, int) and not isinstance(x, bool) and 0 <= x < p for x in cs):
                return False, "GF(p) coefficient out of range"
            lhs = _combine(cs, [T[b] for b in B], ncols)
            for col, d in enumerate(map(sub, lhs, T[i])):
                if d % p:
                    return False, "row " + str(i) + " does not recombine at column " + str(col)
    missing = [i for i in range(nrows) if i not in basis_set and i not in seen]
    if missing:
        return False, "rows without coefficients: " + str(missing[:5])
    return True, ("minor nonzero (" + how + ") and all " + str(nrows) + " rows recombine from " +
                  str(r) + " basis rows")
