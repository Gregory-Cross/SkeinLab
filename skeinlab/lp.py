"""Exact linear programming over the rationals, and two cut routines (B1-DESIGN.md section 5). Generic over finite
choice problems: nothing here knows about tours. A proposer only: what it returns is claimed after a checker in
skeinlab/tspcheck.py recomputes the bound from the certificate.

Words used here, in mathematical terms:
- linear program (LP): minimise cost.x over rational x >= 0 with A x = b, b >= 0.
- tableau: the matrix [A | I | b] that the simplex method updates by pivots (row operations); I holds one
  artificial column per row. Here it is kept as integers over one common denominator (integer pivoting). The basis lists, for each row, the column that is a unit vector there.
- reduced cost of column j: cost_j - y.A_j, where y (the duals, one per row) solves y B = cost_B for the basis
  matrix B. The objective row of the tableau holds the reduced costs; the reduced cost of the artificial column
  of row k is -y_k, so the duals are read off it.
- Bland's rule: the entering column is the least index with negative reduced cost; among rows with the least
  ratio rhs / entry the leaving row is the one whose basic column has the least index. It prevents cycling.
- budget: a limit on pivots; a run that reaches it stops with status "budget", and its duals (when it was in
  phase 2) are still a valid input to a Lagrangian certificate, whose checker decides what bound they give.
"""
from fractions import Fraction


class LPResult:
    __slots__ = ("status", "x", "y", "value", "pivots", "phase")

    def __init__(self, status, x, y, value, pivots, phase):
        self.status, self.x, self.y, self.value, self.pivots, self.phase = status, x, y, value, pivots, phase


def solve(rows, rhs, cost, budget=None):
    """rows: list of dicts {column: integer} (the nonzero entries of A); rhs: list of non-negative integers; cost:
    list of integers over the columns. Two-phase dense simplex with Bland's rule, exact, by integer pivoting: the
    tableau is stored as integers T with one common denominator d (the actual tableau is T / d), and a pivot on
    entry p = T[r][s] replaces every other row T_i by (p T_i - T_i[s] T_r) / d_old, then sets d = p; every stored
    entry is a minor of the original integer matrix, so each division is exact. Returns an LPResult (x, y and
    value as Fractions); status "optimal", "infeasible", "unbounded" or "budget"."""
    m, ncols = len(rows), len(cost)
    width = ncols + m + 1
    T = []
    for i, row in enumerate(rows):
        if type(rhs[i]) is not int or rhs[i] < 0:
            raise ValueError("right-hand sides must be non-negative integers")
        t = [0] * width
        for j, v in row.items():
            if type(v) is not int:
                raise ValueError("entries must be integers")
            t[j] = v
        t[ncols + i] = 1
        t[-1] = rhs[i]
        T.append(t)
    if any(type(x) is not int for x in cost):
        raise ValueError("costs must be integers")
    basis = [ncols + i for i in range(m)]
    state = {"d": 1, "pivots": 0}

    def pivot(r, s, obj):
        p = T[r][s]
        dd = state["d"]
        Tr = T[r]
        for i in range(m):
            if i != r:
                Ti = T[i]
                a = Ti[s]
                if a:
                    T[i] = [(x * p - a * y) // dd for x, y in zip(Ti, Tr)]
                else:
                    T[i] = [(x * p) // dd for x in Ti]
        a = obj[s]
        if a:
            obj[:] = [(x * p - a * y) // dd for x, y in zip(obj, Tr)]
        else:
            obj[:] = [(x * p) // dd for x in obj]
        state["d"] = p
        basis[r] = s
        state["pivots"] += 1

    def run(obj, allowed):
        while True:
            if budget is not None and state["pivots"] >= budget:
                return "budget"
            dd = state["d"]
            enter = next((j for j in allowed if obj[j] * dd < 0), None)
            if enter is None:
                return "optimal"
            leave = None
            for i in range(m):
                a = T[i][enter]
                if a * dd > 0:
                    if leave is None:
                        leave = i
                    else:
                        lhs = T[i][-1] * T[leave][enter]
                        rhs_ = T[leave][-1] * a
                        if lhs < rhs_ or (lhs == rhs_ and basis[i] < basis[leave]):
                            leave = i
            if leave is None:
                return "unbounded"
            pivot(leave, enter, obj)

    # phase 1: minimise the sum of the artificials (objective row stored as d times the reduced costs)
    d1 = [0] * width
    for j in range(ncols):
        d1[j] = -sum(T[i][j] for i in range(m))
    d1[-1] = -sum(T[i][-1] for i in range(m))
    st = run(d1, range(ncols))
    if st == "budget":
        return LPResult("budget", None, None, None, state["pivots"], 1)
    if d1[-1] != 0:
        return LPResult("infeasible", None, None, None, state["pivots"], 1)
    # drive the artificials out of the basis where a structural column can replace them
    for i in range(m):
        if basis[i] >= ncols:
            j = next((j for j in range(ncols) if T[i][j] != 0 and j not in basis), None)
            if j is not None:
                pivot(i, j, d1)
    # phase 2: stored reduced costs D_j = d c_j - sum_i c_basis(i) T_ij
    dd = state["d"]
    cb = [cost[basis[i]] if basis[i] < ncols else 0 for i in range(m)]
    D = [0] * width
    for j in range(width):
        cj = cost[j] if j < ncols else 0
        D[j] = cj * dd - sum(cb[i] * T[i][j] for i in range(m) if cb[i] and T[i][j])
    st = run(D, range(ncols))
    dd = state["d"]
    y = [Fraction(-D[ncols + k], dd) for k in range(m)]
    x = [Fraction(0)] * ncols
    for i in range(m):
        if basis[i] < ncols:
            x[basis[i]] = Fraction(T[i][-1], dd)
    value = sum((cost[j] * x[j] for j in range(ncols) if x[j] != 0), Fraction(0))
    return LPResult(st, x, y, value, state["pivots"], 2)


def stoer_wagner(n, w):
    """Exact global minimum cut of the complete graph on n >= 2 vertices with symmetric rational weights w.
    Returns (value, one side as a frozenset, phases)."""
    groups = [{i} for i in range(n)]
    W = [list(row) for row in w]
    active = list(range(n))
    best, best_side, phases = None, None, 0
    while len(active) > 1:
        phases += 1
        conn = {v: W[active[0]][v] for v in active[1:]}
        prev = active[0]
        while conn:
            nxt = max(sorted(conn), key=lambda v: conn[v])
            val = conn.pop(nxt)
            if not conn:
                if best is None or val < best:
                    best, best_side = val, frozenset(groups[nxt])
                for v in active:
                    if v != prev and v != nxt:
                        W[prev][v] += W[nxt][v]
                        W[v][prev] = W[prev][v]
                groups[prev] |= groups[nxt]
                active.remove(nxt)
                break
            prev = nxt
            for v in conn:
                conn[v] += W[nxt][v]
    return best, best_side, phases


def max_flow(n, cap, s, t):
    """Maximum flow from s to t with rational capacities cap[u][v] (breadth-first augmenting paths). Returns
    (value, the set of vertices reachable from s in the final residual graph)."""
    res = [list(row) for row in cap]
    flow = Fraction(0)
    while True:
        parent = [None] * n
        parent[s] = s
        queue = [s]
        head = 0
        while head < len(queue) and parent[t] is None:
            u = queue[head]
            head += 1
            for v in range(n):
                if parent[v] is None and res[u][v] > 0:
                    parent[v] = u
                    queue.append(v)
        if parent[t] is None:
            return flow, frozenset(v for v in range(n) if parent[v] is not None)
        b, v = None, t
        while v != s:
            u = parent[v]
            b = res[u][v] if b is None or res[u][v] < b else b
            v = u
        v = t
        while v != s:
            u = parent[v]
            res[u][v] -= b
            res[v][u] += b
            v = u
        flow += b
