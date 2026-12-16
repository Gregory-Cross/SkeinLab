"""Gluing tables: T[i][j] = f(glue(C[i], C[j])) over a census C.

Every entry is computed (no symmetry shortcut), so T == transpose(T) is a real check that the
pipeline does not depend on which side of the gluing a piece is on.

ValueCache evaluates all ten parameters once per isomorphism class. The key is
canon_mgraph(g), and the parameters are evaluated on that canonical multigraph itself. That is
sound whatever the quality of the canonical form: canon_mgraph always returns a relabelling of
its input (it is built from one vertex ordering of each component), so the key graph is
isomorphic to g, and all ten parameters are isomorphism invariants. A weaker canonical form
could only make the cache miss more often, never return a value of a non-isomorphic graph.
"""
from .canon import canon_mgraph
from .graphs import BGraph, MGraph, glue


class ValueCache:
    def __init__(self, params):
        self.fns = [fn for _, fn, _ in params]
        self.names = [name for name, _, _ in params]
        self.cache = {}

    def values(self, g):
        key = canon_mgraph(g)
        v = self.cache.get(key)
        if v is None:
            v = tuple(fn(key) for fn in self.fns)
            for x in v:
                if type(x) is not int:
                    raise TypeError("parameter returned a non-int")
            self.cache[key] = v
        return v


class CompactValueCache(ValueCache):
    """ValueCache with an exact compact key: the bytes [n, u1, v1, u2, v2, ...] of the canonical
    multigraph's edge list (n <= 255). The same classes as ValueCache, in less memory (A5)."""

    def values(self, g):
        key = canon_mgraph(g)
        kb = bytes([key.n] + [x for e in key.edges for x in e])
        v = self.cache.get(kb)
        if v is None:
            v = tuple(fn(key) for fn in self.fns)
            for x in v:
                if type(x) is not int:
                    raise TypeError("parameter returned a non-int")
            self.cache[kb] = v
        return v


def build_value_table(cache, rows, cols):
    """Table of value tuples: out[i][j] = cache.values(glue(rows[i], cols[j]))."""
    return [[cache.values(glue(G, H)) for H in cols] for G in rows]


def project(vt, p):
    return [[t[p] for t in row] for row in vt]


def build_table(fn, census):
    """Single-parameter table without the cache (used by tests and small checks)."""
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


def product(G, H):
    """The gluing that keeps the boundary: G.H is again a k-boundaried (multi)graph."""
    g = glue(G, H)
    return BGraph(G.k, g.n, g.edges)


def as_mgraph(G):
    """The piece itself as a plain multigraph (boundary labels forgotten)."""
    return MGraph(G.n, tuple(G.edges))
