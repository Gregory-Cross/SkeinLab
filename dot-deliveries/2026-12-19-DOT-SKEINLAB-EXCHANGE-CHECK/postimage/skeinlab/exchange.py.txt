"""Untrusted proposal helpers for complete symmetric two-edge exclusion."""


def propose_partners(n, edge, witness):
    """Propose coverage only; this makes no claim that any swap improves."""
    u, v = edge
    return tuple(i for i in range(n) if i not in (u, v, witness))


def propose_exclusion(costs, edge, witness_order=None):
    """Return a proposal (city, partners) or None, never a verified decision.

    The input is assumed to be a complete symmetric cost matrix. This function
    is for candidate generation only; validate every result independently.
    """
    u, v = edge
    n = len(costs)
    order = range(n) if witness_order is None else witness_order
    for w in order:
        if w == u or w == v:
            continue
        pp = propose_partners(n, edge, w)
        target = costs[u][v]
        if all(target + costs[w][x] >
               max(costs[u][w] + costs[v][x], costs[u][x] + costs[v][w]) for x in pp):
            return w, pp
    return None
