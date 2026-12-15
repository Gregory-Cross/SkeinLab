"""Boundaried graphs, multigraphs and gluing.

BGraph(k, n, edges): a simple graph on vertices 0..n-1; vertices 0..k-1 are the boundary
(vertex i carries label i+1), vertices k..n-1 are interior. edges is a sorted tuple of pairs
(u, v) with u < v, no repeats. Census objects are BGraphs.

MGraph(n, edges): a loopless multigraph on vertices 0..n-1; edges is a sorted tuple of pairs
(u, v) with u < v, repeats allowed (each repeat is a distinct parallel edge).

glue(G, H): the disjoint union of G and H with boundary vertex i of H identified with boundary
vertex i of G. Vertex numbering of the result: G's vertices keep their numbers; H's interior
vertex j (k <= j < H.n) becomes G.n + (j - k). Edges of G and of H are both kept, so an edge
between two boundary vertices present in both gives two parallel edges. Gluing never makes a
loop, because distinct boundary labels stay distinct.
"""
from collections import namedtuple

BGraph = namedtuple("BGraph", ["k", "n", "edges"])
MGraph = namedtuple("MGraph", ["n", "edges"])


def make_mgraph(n, edges):
    norm = []
    for u, v in edges:
        if u == v:
            raise ValueError("loops are not allowed")
        if not (0 <= u < n and 0 <= v < n):
            raise ValueError("edge endpoint out of range")
        norm.append((u, v) if u < v else (v, u))
    return MGraph(n, tuple(sorted(norm)))


def glue(G, H):
    if G.k != H.k:
        raise ValueError("boundary sizes differ")
    k = G.k

    def h_map(x):
        return x if x < k else G.n + (x - k)

    edges = list(G.edges)
    for u, v in H.edges:
        a, b = h_map(u), h_map(v)
        edges.append((a, b) if a < b else (b, a))
    return MGraph(G.n + H.n - k, tuple(sorted(edges)))


def mult_matrix(g):
    m = [[0] * g.n for _ in range(g.n)]
    for u, v in g.edges:
        m[u][v] += 1
        m[v][u] += 1
    return m


def adjacency_masks(g):
    adj = [0] * g.n
    for u, v in g.edges:
        adj[u] |= 1 << v
        adj[v] |= 1 << u
    return adj


def components(n, adj):
    """Connected components as sorted lists of vertices, ordered by least vertex."""
    seen = 0
    comps = []
    for s in range(n):
        if seen >> s & 1:
            continue
        comp_mask = 1 << s
        frontier = 1 << s
        while frontier:
            nxt = 0
            x = frontier
            while x:
                low = x & -x
                v = low.bit_length() - 1
                nxt |= adj[v]
                x ^= low
            nxt &= ~comp_mask
            comp_mask |= nxt
            frontier = nxt
        seen |= comp_mask
        comps.append([v for v in range(n) if comp_mask >> v & 1])
    return comps
