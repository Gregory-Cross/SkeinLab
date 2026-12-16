"""Milestone A4: the matchings connectivity matrix H_t (PLAN.md section 3).

Words used here, in mathematical terms:
- perfect matching of t points: a partition of {0, ..., t-1} into t/2 unordered pairs (t even).
- H_t: the 0/1 matrix with rows and columns indexed by the perfect matchings of t points, with
  H_t[M1][M2] = 1 exactly when the multigraph M1 + M2 on the t points (each pair an edge, a pair
  in both giving two parallel edges) is one cycle through all t points, and 0 otherwise.

Built only from that definition. The literature value of its GF(2) rank is used by run_all as a
comparison after certification; nothing here uses it.
"""


def perfect_matchings(t):
    """All perfect matchings of {0..t-1}, each a tuple of pairs (a, b), a < b, sorted; the list
    is in lexicographic order."""
    def rec(rest):
        if not rest:
            yield ()
            return
        a = rest[0]
        for i in range(1, len(rest)):
            b = rest[i]
            for tail in rec(rest[1:i] + rest[i + 1:]):
                yield ((a, b),) + tail
    return sorted(rec(tuple(range(t))))


def one_cycle(t, m1, m2):
    """True iff m1 + m2 is a single cycle through all t points."""
    p1, p2 = {}, {}
    for a, b in m1:
        p1[a], p1[b] = b, a
    for a, b in m2:
        p2[a], p2[b] = b, a
    # walk alternately along m1 and m2 from point 0; the walk closes after covering its cycle
    seen, x = 0, 0
    while True:
        y = p1[x]
        seen += 2
        x = p2[y]
        if x == 0:
            break
    return seen == t


def matrix(t):
    ms = perfect_matchings(t)
    return ms, [[1 if one_cycle(t, a, b) else 0 for b in ms] for a in ms]


def two_choice(m):
    """True iff m arises by repeatedly pairing the smallest unmatched point with one of the two
    smallest other unmatched points (an observation about bases; there are 2^(t/2 - 1) such
    matchings, since the last pair is forced)."""
    rest = sorted(x for p in m for x in p)
    partner = {}
    for a, b in m:
        partner[a], partner[b] = b, a
    while rest:
        a = rest[0]
        b = partner[a]
        if b not in rest[1:3]:
            return False
        rest = [x for x in rest if x not in (a, b)]
    return True


def common_pairs(matchings):
    """Pairs that lie in every matching of the list."""
    if not matchings:
        return []
    s = set(matchings[0])
    for m in matchings[1:]:
        s &= set(m)
    return sorted(s)
