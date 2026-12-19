"""Verify a full-coverage two-edge exchange in a complete symmetric TSP."""
from fractions import Fraction


class ExchangeRefused(ValueError):
    """The supplied domain or witness did not establish exclusion."""


def check_exclusion(costs, edge, witness, partners):
    """Return the verified canonical edge; raise ExchangeRefused otherwise.

    Costs are immutable rows of exact int or Fraction. Partners are the
    increasing tuple of all cities outside the edge and witness. This result
    concerns unconstrained Hamiltonian cycles, not directed or branched TSP.
    """
    if type(costs) is not tuple:
        raise ExchangeRefused("MATRIX_TYPE")
    n = len(costs)
    if n < 4:
        raise ExchangeRefused("SIZE")
    for row in costs:
        if type(row) is not tuple or len(row) != n:
            raise ExchangeRefused("ROW")
        if any(type(value) not in (int, Fraction) for value in row):
            raise ExchangeRefused("COST")
    for i in range(n):
        if costs[i][i] != 0:
            raise ExchangeRefused("DIAGONAL")
        for j in range(i):
            if costs[i][j] != costs[j][i]:
                raise ExchangeRefused("ASYMMETRIC")
    if type(edge) is not tuple or len(edge) != 2:
        raise ExchangeRefused("EDGE_SHAPE")
    u, v = edge
    if type(u) is not int or type(v) is not int or not 0 <= u < v < n:
        raise ExchangeRefused("EDGE")
    if type(witness) is not int or not 0 <= witness < n or witness in edge:
        raise ExchangeRefused("WITNESS")
    if type(partners) is not tuple or any(type(x) is not int for x in partners):
        raise ExchangeRefused("PARTNER_TYPE")
    expected = tuple(x for x in range(n) if x not in (u, v, witness))
    if partners != expected:
        raise ExchangeRefused("COVERAGE")
    for x in partners:
        old = costs[u][v] + costs[witness][x]
        if costs[u][witness] + costs[v][x] >= old:
            raise ExchangeRefused("FIRST")
        if costs[u][x] + costs[v][witness] >= old:
            raise ExchangeRefused("SECOND")
    return edge
