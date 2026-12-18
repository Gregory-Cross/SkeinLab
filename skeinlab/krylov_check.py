"""Checker for the rank over Q of the matchings connectivity matrix H_t by a Krylov certificate (card A6-R4).
It imports no proposer. Lemma KR (hand proof, handoffs/A6-R4-LEMMAS.md) is what makes a passing check a rank.

Words as in skeinlab/krylov.py: t even, n = t/2, a matching is a partner tuple, H_t[p][q] = 1 iff p + q is one cycle
through all t points, N = (t-1)!!, D = 2^(n-1) (n-1)! (the number of one-cycle partners of any matching).

check_krylov_rank(t, ms, starts, adj, q) checks, and refuses (KrylovRefused) on the first failure:
  S.  every argument is of an exact standard sort (card S1-R3: a value of another sort could supply methods of its
      own, which neither the source binding nor this check covers): t an int; ms a list of tuples or lists of ints;
      starts and adj each an array of integers (array.array) or a list of ints; q a list of ints. Exact sorts:
      a subclass of any of these is refused.
  M.  ms lists N distinct perfect matchings of 0..t-1 (fixed-point-free involutions), so it lists them all.
  C1. every row adj[starts[i]:starts[i + 1]] lists exactly D distinct indices in range;
  C2. for every listed pair (i, j), ms[i] + ms[j] is one cycle through all t points (walked directly);
  C3. ms[0] has exactly D one-cycle partners among all N matchings (counted by brute force).
      Relabelling the points maps one-cycle pairs to one-cycle pairs and acts transitively on matchings, so every
      matching has exactly D partners; with C1 and C2, row i lists exactly the 1-entries of row i of H_t.
  K.  q has integer coefficients and q(0) != 0; u = q(H) e_0 (Horner, from the checked rows) satisfies H u = 0 on
      every one of the N entries; and N u[0] is divisible by q(0).
Then, by Lemma KR, dim ker H_t = N u[0] / q(0) and rank_Q H_t = N - dim ker H_t. Returns a dict of the results.
"""
from array import array


class KrylovRefused(ValueError):
    pass


def _ints(xs):
    """True if xs is an exact array of integers or an exact list of exact ints."""
    if type(xs) is array:
        return xs.typecode in "bBhHiIlLqQ"
    return type(xs) is list and all(type(x) is int for x in xs)


def _check_sorts(t, ms, starts, adj, q):
    if type(t) is not int:
        raise KrylovRefused("S: t is not an int")
    if type(ms) is not list or not all(type(p) in (tuple, list) and all(type(x) is int for x in p) for p in ms):
        raise KrylovRefused("S: the matchings are not a list of tuples or lists of ints")
    for name, xs in (("starts", starts), ("adj", adj), ("q", q)):
        if not (_ints(xs) if name != "q" else type(xs) is list and all(type(x) is int for x in xs)):
            raise KrylovRefused("S: " + name + " is not of an exact standard sort (an array of integers or a list "
                                "of ints; q a list of ints)")


def odd_double_factorial(t):
    """(t - 1)!! for even t >= 2: the number of perfect matchings of t points."""
    out = 1
    for x in range(t - 1, 0, -2):
        out *= x
    return out


def partner_count(t):
    """D = 2^(n-1) (n-1)!, n = t/2: the number of matchings q with p + q one cycle, for any matching p."""
    out = 1
    for i in range(1, t // 2):
        out *= 2 * i
    return out


def is_matching(p, t):
    return (len(p) == t and all(isinstance(x, int) and 0 <= x < t and x != a and p[x] == a for a, x in enumerate(p)))


def one_cycle(p, q):
    """True iff p + q is one cycle through all len(p) points: walk from point 0 along p then q until back at 0."""
    n, a = 0, 0
    while True:
        n += 1
        a = q[p[a]]
        if a == 0:
            return 2 * n == len(p)


def _product(starts, adj, v):
    """H v for the sparse rows (starts, adj)."""
    return [sum([v[j] for j in adj[starts[i]:starts[i + 1]]]) for i in range(len(starts) - 1)]


def check_krylov_rank(t, ms, starts, adj, q):
    _check_sorts(t, ms, starts, adj, q)
    if t < 2 or t % 2:
        raise KrylovRefused("t must be even and at least 2")
    N, D = odd_double_factorial(t), partner_count(t)
    ms = [tuple(p) for p in ms]
    if len(ms) != N or len(set(ms)) != N or not all(is_matching(p, t) for p in ms):
        raise KrylovRefused("M: the list is not the " + str(N) + " distinct perfect matchings of " + str(t) + " points")
    if len(starts) != N + 1 or starts[0] != 0 or starts[N] != len(adj):
        raise KrylovRefused("C1: the rows do not cover the adjacency exactly")
    for i in range(N):
        row = adj[starts[i]:starts[i + 1]]
        if len(row) != D or len(set(row)) != D or not all(0 <= j < N for j in row):
            raise KrylovRefused("C1: row " + str(i) + " does not list " + str(D) + " distinct indices in range")
    for i in range(N):
        p = ms[i]
        for j in adj[starts[i]:starts[i + 1]]:
            if not one_cycle(p, ms[j]):
                raise KrylovRefused("C2: the listed pair (" + str(i) + ", " + str(j) + ") is not one cycle")
    brute = sum(1 for p in ms if one_cycle(ms[0], p))
    if brute != D:
        raise KrylovRefused("C3: the first matching has " + str(brute) + " one-cycle partners, not " + str(D))
    q = list(q)
    if not q or not all(isinstance(x, int) for x in q) or q[0] == 0:
        raise KrylovRefused("K: q must be a nonempty list of integers with q(0) != 0")
    u = [0] * N
    for c in reversed(q):                      # Horner: u = q(H) e_0
        u = _product(starts, adj, u)
        u[0] += c
    hu = _product(starts, adj, u)
    bad = sum(1 for x in hu if x != 0)
    if bad:
        raise KrylovRefused("K: H q(H) e_0 is nonzero on " + str(bad) + " of " + str(N) + " entries")
    num = N * u[0]
    if num % q[0]:
        raise KrylovRefused("K: N u[0] = " + str(num) + " is not divisible by q(0) = " + str(q[0]))
    kernel = num // q[0]
    if not 0 <= kernel <= N:
        raise KrylovRefused("K: the kernel dimension " + str(kernel) + " is outside 0.." + str(N))
    return {"t": t, "N": N, "D": D, "entries_checked": N * D, "brute_partners": brute, "q": [str(x) for x in q],
            "q0": str(q[0]), "u0": str(u[0]), "kernel_dimension": kernel, "rank": N - kernel}
