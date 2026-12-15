"""A2: discovery/held-out split, basis and vectors, held-out prediction, the gluing algebra,
and refutation pairs.

Definitions (T is a symmetric gluing table over a census C, f a parameter):
- split: piece G is held out iff int(SHA-256(canonical JSON [n, edges]), 16) mod 4 == 0.
- basis: R, the basis rows of the exact rank certificate over Q of the discovery block
  T[D][D]. M = T[R][R]. M is nonsingular: if the rows R span the row space of a symmetric
  matrix T, then T = X T[R,:] and T = T[:,R] X^t, so T[R,:] = T[R,R] X^t has rank r <= rank M.
- vector of a piece G: phi(G) = v(G) M^-1, where v(G) = (T[G][b])_{b in R} are G's values
  against the basis pieces only.
- prediction (conjecture): f(glue(G, H)) = phi(G)^t M phi(H) = v(G) M^-1 v(H)^t.
  On the discovery block it is equivalent to the certified row recombination. For a held-out
  piece H and any piece X it is checked exactly: with M^-1 = B / d (integers),
  (v(H) B) . v(X) == d * T[H][X]. Pairs with X in R hold trivially (v(X) is a column of M),
  so they are counted apart and carry no evidence.
  When r exceeds EXACT_R_MAX, M^-1 is taken mod the prime 2^61 - 1 instead: a residue that
  differs from T[H][X] mod p proves a failure; agreement mod p proves nothing and is counted
  as "unproved", never as a success.
- product: G.H, the gluing that keeps the boundary (tables.product). Structure constants:
  row(G_i.G_j) restricted to discovery columns = sum_l c_ij^l row(G_l); with c = N / d,
  N_ij = v(G_i.G_j) B. Checked on every discovery column; a row that does not recombine is a
  refutation of the basis's closure on this census.
- commutativity: N_ij == N_ji. Associativity: sum_l N_ij^l N_lk^m == sum_l N_jk^l N_il^m for
  all i, j, k, m (both sides are d^2 times the rational identity).
- refutation pair: pieces G1, G2 with f(G1) = f(G2) (f of the piece itself as a plain
  multigraph, boundary labels forgotten) and a piece H with T[G1][H] != T[G2][H].
"""
from itertools import repeat
from operator import add, mul

from .graphs import glue
from .linalg import P_LARGE, integer_inverse
from .linalg_check import check_integer_inverse, check_mod_inverse
from .tables import as_mgraph, product
from .util import canonical_json, sha256_hex

EXACT_R_MAX = 80
# Budget, not a derived limit: r^2 products, each evaluated on every discovery column, and an
# r^5 associativity check. 32 covers every structured basis of the full configuration (largest
# 29, Hamiltonian cycles at k = 4) within the run-time budget.
ALGEBRA_R_MAX = 32
SPLIT_RULE = ("held out iff int(SHA-256(canonical JSON [n, [[u, v], ...]] of the piece), base 16) "
              "mod 4 == 0; the rest is discovery")


def is_held_out(g):
    ser = canonical_json([g.n, [list(e) for e in g.edges]])
    return int(sha256_hex(ser), 16) % 4 == 0


def split(graphs):
    disc, held = [], []
    for i, g in enumerate(graphs):
        (held if is_held_out(g) else disc).append(i)
    return disc, held


def _axpy(acc, a, row):
    return list(map(add, acc, map(mul, repeat(a), row)))


def _vec_times(v, B):
    out = [0] * len(B[0]) if B else []
    for x, brow in zip(v, B):
        if x:
            out = _axpy(out, x, brow)
    return out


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


class InverseRefused(ArithmeticError):
    pass


def checked_inverse(M):
    """(exact, d, B) with M^-1 = B / d (exact) or M B = I mod 2^61-1 (not exact).

    The inverse comes from the proposer (linalg.integer_inverse or _inverse_mod) and is not
    trusted: linalg_check.check_integer_inverse / check_mod_inverse (which do not import
    linalg) verify M B = d I with d > 0, or M B = I mod p, exactly. InverseRefused otherwise.
    """
    r = len(M)
    if r == 0:
        return True, 1, []
    if r <= EXACT_R_MAX:
        d, B = integer_inverse(M)
        ok, why = check_integer_inverse(M, d, B)
        exact = True
    else:
        d, B = 1, _inverse_mod(M, P_LARGE)
        ok, why = check_mod_inverse(M, B, P_LARGE)
        exact = False
    if not ok:
        raise InverseRefused(why)
    return exact, d, B


def _tally(res, kind, exact, num, d, actual, witness):
    """Compare one predicted value (num / d, or num mod p) with the actual value."""
    if exact:
        ok, unproved = num == d * actual, False
    else:
        ok = (num - actual) % P_LARGE == 0
        unproved = ok
    if unproved:
        res["unproved_" + kind] += 1
    elif not ok:
        res["failures_" + kind] += 1
        if res["first_failure"] is None:
            res["first_failure"] = witness


def fresh_prediction_check(R, M, disc, v_disc, new_rows, new_new):
    """Genuine held-out check on new pieces.

    v_disc[x] = (T[x][b])_{b in R} for discovery pieces x (from the discovery table);
    new_rows[h][t] = f(glue(H_h, disc[t])); new_new[h][h2] = f(glue(H_h, H_h2)) for h2 >= h.
    Coordinates of a new piece come from its values on the basis columns R only. Checked:
    ND = new x (discovery minus R), NN = new x new (h <= h2).
    """
    exact, d, B = checked_inverse(M)
    r = len(R)
    pos = {x: t for t, x in enumerate(disc)}
    Rset = set(R)
    coords = [[row[pos[b]] for b in R] for row in new_rows]
    res = {"pairs_ND": 0, "failures_ND": 0, "unproved_ND": 0, "pairs_NN": 0, "failures_NN": 0,
           "unproved_NN": 0, "first_failure": None,
           "method": "exact" if exact else "mod 2^61-1 (failures proved; agreements unproved)"}
    for h, row in enumerate(new_rows):
        w = _vec_times(coords[h], B) if r else []
        if not exact:
            w = [x % P_LARGE for x in w]
        for t, x in enumerate(disc):
            if x in Rset:
                continue
            res["pairs_ND"] += 1
            num = sum(map(mul, w, v_disc[x])) if r else 0
            _tally(res, "ND", exact, num, d, row[t], ["new", h, "disc", x])
        for h2 in range(h, len(new_rows)):
            res["pairs_NN"] += 1
            num = sum(map(mul, w, coords[h2])) if r else 0
            _tally(res, "NN", exact, num, d, new_new[h][h2], ["new", h, "new", h2])
    return res


def prediction_check(T, R, held, disc):
    """Check the frozen prediction on held x held (i <= j) and held x discovery pairs.

    Equivalent to rank(full table) = rank(discovery block) (review I3): reported as
    "the discovery block reaches the full-table rank", not as out-of-sample evidence."""
    r = len(R)
    Rset = set(R)
    M = [[T[a][b] for b in R] for a in R]
    exact, d, B = checked_inverse(M)
    v = {}
    for x in held + disc:
        v[x] = [T[x][b] for b in R]
    res = {"pairs_HH": 0, "failures_HH": 0, "unproved_HH": 0,
           "pairs_HD_nontrivial": 0, "failures_HD": 0, "unproved_HD": 0, "pairs_HD_trivial": 0,
           "first_failure": None, "method": "exact" if exact else "mod 2^61-1 (failures proved; agreements unproved)"}
    for hi, H in enumerate(held):
        w = _vec_times(v[H], B) if r else []
        if not exact:
            w = [x % P_LARGE for x in w]
        for kind, X in [("HH", X) for X in held[hi:]] + [("HD", X) for X in disc]:
            if kind == "HD" and X in Rset:
                res["pairs_HD_trivial"] += 1
                continue
            res["pairs_HH" if kind == "HH" else "pairs_HD_nontrivial"] += 1
            num = sum(map(mul, w, v[X])) if r else 0
            if exact:
                ok = num == d * T[H][X]
                unproved = False
            else:
                ok = (num - T[H][X]) % P_LARGE == 0
                unproved = ok
            if unproved:
                res["unproved_" + kind] += 1
            elif not ok:
                res["failures_" + kind] += 1
                if res["first_failure"] is None:
                    res["first_failure"] = [H, X, T[H][X]]
    return res


def structure_constants(cache, p, basis, R, T, disc, disc_graphs):
    """Integer structure constants N[i][j] (c = N / d) and the list of closure failures."""
    r = len(R)
    M = [[T[a][b] for b in R] for a in R]
    exact, d, B = checked_inverse(M)
    if not exact:
        raise InverseRefused("structure constants need the exact inverse (basis above EXACT_R_MAX)")
    pos = {x: n for n, x in enumerate(disc)}
    basis_rows = [[T[b][x] for x in disc] for b in R]
    N = [[None] * r for _ in range(r)]
    failures = []
    for i in range(r):
        for j in range(r):
            P = product(basis[i], basis[j])
            row = [cache.values(glue(P, X))[p] for X in disc_graphs]
            vv = [row[pos[b]] for b in R]
            nij = _vec_times(vv, B)
            acc = [0] * len(disc)
            for a, brow in zip(nij, basis_rows):
                if a:
                    acc = _axpy(acc, a, brow)
            if acc != [d * x for x in row]:
                failures.append([i, j])
            N[i][j] = nij
    return d, N, failures


def commutative(N):
    r = len(N)
    return all(N[i][j] == N[j][i] for i in range(r) for j in range(r))


def associative(N):
    r = len(N)
    for i in range(r):
        for j in range(r):
            # (e_i e_j) e_k versus e_i (e_j e_k), for every k
            for k in range(r):
                lhs = [0] * r
                for l, a in enumerate(N[i][j]):
                    if a:
                        lhs = _axpy(lhs, a, N[l][k])
                rhs = [0] * r
                for l, a in enumerate(N[j][k]):
                    if a:
                        rhs = _axpy(rhs, a, N[i][l])
                if lhs != rhs:
                    return False, [i, j, k]
    return True, None


def refutation_pair(cache, p, graphs, T):
    """(G1, G2, H, f value): G1 is the first piece of its f-value class that has a member with
    a different row, G2 the first such member, H the first column where they differ; among
    classes, the least (G1, G2). None if no class has two different rows."""
    groups = {}
    for i, g in enumerate(graphs):
        groups.setdefault(cache.values(as_mgraph(g))[p], []).append(i)
    best = None
    for val in sorted(groups):
        members = groups[val]
        for a, g1 in enumerate(members):
            g2 = next((m for m in members[a + 1:] if T[m] != T[g1]), None)
            if g2 is not None:
                h = next(c for c in range(len(T)) if T[g1][c] != T[g2][c])
                if best is None or (g1, g2) < best[:2]:
                    best = (g1, g2, h, val)
                break
    return best
