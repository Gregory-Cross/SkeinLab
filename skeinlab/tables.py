"""Gluing tables: T[i][j] = f(glue(C[i], C[j])) over a census C.

Every entry is computed (no symmetry shortcut), so T == transpose(T) is a real check that f
does not depend on which side of the gluing a piece is on. Entries must be Python ints.
"""
from .graphs import glue


def build_table(fn, census):
    T = []
    for G in census:
        row = []
        for H in census:
            v = fn(glue(G, H))
            if type(v) is not int:
                raise TypeError("parameter returned a non-int")
            row.append(v)
        T.append(row)
    return T


def is_symmetric(T):
    n = len(T)
    return all(T[i][j] == T[j][i] for i in range(n) for j in range(i + 1, n))
