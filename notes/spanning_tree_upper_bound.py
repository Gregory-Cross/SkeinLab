"""Coordinator's check of the spanning-tree rank pattern (own derivation, no SkeinLab code).
For gluing two k-boundaried pieces, tau(G1 glued G2) = sum_{P,Q} a_P b_Q M[P][Q], where a_P counts spanning forests of
piece 1 whose components all meet the boundary and induce partition P on it, and
M[P][Q] = 1 iff join(P, Q) is one block and |P| + |Q| = k + 1. So rank(M) bounds the connection rank from above."""
from fractions import Fraction

def partitions(n):
    if n == 0:
        yield []
        return
    for p in partitions(n - 1):
        for i in range(len(p)):
            yield p[:i] + [p[i] + [n - 1]] + p[i + 1:]
        yield p + [[n - 1]]

def join_is_one(P, Q, k):
    par = list(range(k))
    def f(x):
        while par[x] != x:
            par[x] = par[par[x]]; x = par[x]
        return x
    for B in P + Q:
        for x in B[1:]:
            par[f(x)] = f(B[0])
    return len({f(x) for x in range(k)}) == 1

def rank_q(M):
    A = [[Fraction(x) for x in r] for r in M]; r = 0
    for c in range(len(A[0])):
        piv = next((i for i in range(r, len(A)) if A[i][c] != 0), None)
        if piv is None: continue
        A[r], A[piv] = A[piv], A[r]
        for i in range(len(A)):
            if i != r and A[i][c] != 0:
                f = A[i][c] / A[r][c]; A[i] = [x - f * y for x, y in zip(A[i], A[r])]
        r += 1
    return r

for k in range(1, 7):
    Ps = list(partitions(k))
    M = [[1 if len(P) + len(Q) == k + 1 and join_is_one(P, Q, k) else 0 for Q in Ps] for P in Ps]
    print(f"k={k} partitions={len(Ps)} rank(M)={rank_q(M)}")
