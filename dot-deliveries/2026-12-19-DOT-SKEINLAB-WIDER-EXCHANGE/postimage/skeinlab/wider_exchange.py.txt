"""Untrusted witness search; checker reconstructs obligations independently."""
from itertools import combinations


def _network(c, e):
    u, v = e
    n = len(c)
    g = [set() for _ in range(n)]
    for a, b in combinations(range(n), 2):
        if a in e or b in e or c[u][v] + c[a][b] <= max(c[u][a] + c[v][b], c[u][b] + c[v][a]):
            g[a].add(b)
            g[b].add(a)
    return g


def block_candidate(c, e):
    """Return certificate, nearest absent patterns, and exact search-work counts."""
    n = len(c)
    if n < 5:
        return None, None, (0, 0)
    u, v = e
    g = _network(c, e)
    trials = tails = 0
    best = None
    for w in range(n):
        if w in e:
            continue
        missing = []
        rows = []
        target_add = c[u][w] + c[v][w] - c[u][v]
        for a, b in combinations(sorted(g[w]), 2):
            if (a, b) == e:
                continue
            trials += 1
            if c[a][w] + c[b][w] - c[a][b] > target_add:
                rows.append((a, b, -1))
                continue
            why = []
            for p, q in ((a, b), (b, a)):
                if p in e:
                    continue
                join_cost = min(c[u][w] + c[v][p], c[u][p] + c[v][w]) - c[u][v] - c[q][w]
                failed = []
                for t in sorted(g[p]):
                    if t in (q, w) or {q, t} == {u, v}:
                        continue
                    tails += 1
                    margin = c[p][t] - c[q][t] - join_cost
                    if margin <= 0:
                        failed.append((t, margin))
                if not failed:
                    rows.append((a, b, p))
                    break
                why.append((len(failed), p, failed[0][0], failed[0][1]))
            else:
                missing.append((a, b, min(why)))
        if not missing:
            return (w, tuple(rows)), None, (trials, tails)
        current = (len(missing), len(missing) + len(rows), w, missing[0])
        if best is None or current[0] * best[1] < best[0] * current[1]:
            best = current
    return None, best, (trials, tails)


def _components(g, W, skip):
    # Breadth layers, independent from checker's DFS.
    remain = set(W) - set(skip)
    ret = 0
    while remain:
        layer = {min(remain)}
        ret += 1
        while layer:
            remain -= layer
            layer = set.union(set(), *(g[x] for x in layer)) & remain
    return ret


def path_candidate(c, e):
    """Search all cuts of size at most two and compute a leaf deficit."""
    g = _network(c, e)
    W = tuple(x for x in range(len(c)) if x not in e)
    degs = sorted((len(g[x] & set(W)), x) for x in W)
    few = tuple(sorted(x for d, x in degs if d <= 1)[:3])
    if len(few) == 3:
        return ("leaves", few), None, 0
    trials = 0
    best = None
    for k in range(3):
        for subset in combinations(W, k):
            trials += 1
            got = _components(g, W, subset)
            if got > k + 1:
                return ("cut", subset), None, trials
            if best is None or (k + 2 - got, -k, subset) < best:
                best = (k + 2 - got, -k, subset)
    third = degs[2] if len(degs) > 2 else None
    want = sum(max(0, d - 1) for d, _ in degs[:3]) if third is not None else None
    return None, (want, tuple(x for d, x in degs[:3]), tuple(d for d, x in degs[:3]), best), trials

def reach_candidate(c, e, omit=None):
    """Exact graph feasibility, not cost optimization; return a path if live."""
    g = _network(c, e)
    W = tuple(i for i in range(len(c)) if i not in e)
    possible = set(W)
    if omit is not None:
        a, b = omit
        g[a].discard(b)
        g[b].discard(a)
    dead = set()
    steps = [0]
    def go(v, left):
        steps[0] += 1
        if not left:
            return (v,)
        key = (v, frozenset(left))
        if key in dead:
            return None
        opts = g[v] & left
        for x in sorted(opts, key=lambda x: (len(g[x] & left), x)):
            rest = go(x, left - {x})
            if rest is not None:
                return (v,) + rest
        dead.add(key)
        return None
    for v in sorted(W, key=lambda x: (len(g[x] & possible), x)):
        route = go(v, possible - {v})
        if route is not None:
            return None, route, steps[0]
    return ("reach", ()), None, steps[0]
