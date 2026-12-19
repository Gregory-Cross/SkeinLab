"""Exact certificates for two wider exchanges on unrestricted symmetric TSP."""
from fractions import Fraction
from itertools import combinations


class WiderRefused(ValueError):
    """No exclusion was established by this certificate."""


def _admit(c, e):
    if type(c) is not tuple or len(c) < 4:
        raise WiderRefused("MATRIX")
    n = len(c)
    for r in c:
        if type(r) is not tuple or len(r) != n:
            raise WiderRefused("ROW")
        if any(type(x) not in (int, Fraction) for x in r):
            raise WiderRefused("COST")
    for i in range(n):
        if c[i][i] != 0 or any(c[i][j] != c[j][i] for j in range(i)):
            raise WiderRefused("SYMMETRY")
    if type(e) is not tuple or len(e) != 2 or any(type(i) is not int for i in e) or not 0 <= e[0] < e[1] < n:
        raise WiderRefused("EDGE")
    return n


def _possible(c, e, i, j):
    u, v = e
    if i in e or j in e:
        return True
    base = c[u][v] + c[i][j]
    return c[u][i] + c[v][j] >= base or c[u][j] + c[v][i] >= base


def check_block(c, e, w, rows):
    """Verify depth-two conditional relocation; return the canonical target."""
    n = _admit(c, e)
    u, v = e
    if n < 5:
        raise WiderRefused("BLOCK_SIZE")
    if type(w) is not int or not 0 <= w < n or w in e:
        raise WiderRefused("CITY")
    if type(rows) is not tuple or any(type(r) is not tuple or len(r) != 3 or any(type(x) is not int for x in r) for r in rows):
        raise WiderRefused("ROWS")
    neighbors = [x for x in range(n) if x != w and _possible(c, e, w, x)]
    expected = tuple((a, b) for a, b in combinations(neighbors, 2) if (a, b) != e)
    if tuple((a, b) for a, b, _ in rows) != expected:
        raise WiderRefused("COVERAGE")
    for a, b, p in rows:
        if p == -1:
            if c[u][w] + c[w][v] + c[a][b] >= c[u][v] + c[a][w] + c[w][b]:
                raise WiderRefused("SINGLE_GAIN")
        else:
            if p not in (a, b) or p in e:
                raise WiderRefused("DIRECTION")
            q = b if p == a else a
            insert = min(c[u][w] + c[p][v], c[u][p] + c[w][v])
            for t in range(n):
                if t in (q, w, p) or (min(q, t), max(q, t)) == e or not _possible(c, e, p, t):
                    continue
                if c[q][t] + insert >= c[u][v] + c[q][w] + c[p][t]:
                    raise WiderRefused("BLOCK_GAIN")
    return e


def _components(c, e, vertices):
    left = set(vertices)
    total = 0
    while left:
        front = [left.pop()]
        total += 1
        while front:
            i = front.pop()
            hits = [j for j in left if _possible(c, e, i, j)]
            left.difference_update(hits)
            front.extend(hits)
    return total


def _no_path(c, e, W):
    m = len(W)
    adj = [sum(1 << j for j, v in enumerate(W) if i != j and _possible(c, e, u, v))
           for i, u in enumerate(W)]
    full = (1 << m) - 1
    endpoints = [0] * (full + 1)
    for i in range(m):
        endpoints[1 << i] = 1 << i
    for mask in range(1, full):
        live = endpoints[mask]
        while live:
            bit = live & -live
            live -= bit
            opts = adj[bit.bit_length() - 1] & (full ^ mask)
            while opts:
                nxt = opts & -opts
                opts -= nxt
                endpoints[mask | nxt] |= nxt
    return not endpoints[full]


def check_path(c, e, kind, vertices):
    """Verify a separator or excessive leaves on the internal possible graph."""
    n = _admit(c, e)
    W = tuple(i for i in range(n) if i not in e)
    if type(vertices) is not tuple or any(type(i) is not int or i not in W for i in vertices) or tuple(sorted(set(vertices))) != vertices:
        raise WiderRefused("PATH_VERTICES")
    if kind not in ("cut", "leaves", "reach"):
        raise WiderRefused("PATH_KIND")
    if kind == "cut":
        if len(vertices) > 2:
            raise WiderRefused("CUT_SIZE")
        if _components(c, e, (i for i in W if i not in vertices)) <= len(vertices) + 1:
            raise WiderRefused("CUT_COMPONENTS")
    elif kind == "leaves":
        if len(vertices) != 3:
            raise WiderRefused("LEAF_COUNT")
        if any(sum(_possible(c, e, i, j) for j in W if j != i) > 1 for i in vertices):
            raise WiderRefused("LEAF_DEGREE")
    else:
        if n > 12 or vertices:
            raise WiderRefused("REACH_SCOPE")
        if not _no_path(c, e, W):
            raise WiderRefused("REACH_LIVE")
    return e
