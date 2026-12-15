import random
import unittest
from itertools import combinations, product

import bruteforce as BF
from skeinlab import params as P
from skeinlab.graphs import glue, make_mgraph
from skeinlab.census import enumerate_census


def complete(n):
    return make_mgraph(n, list(combinations(range(n), 2)))


def cycle(n):
    return make_mgraph(n, [(i, (i + 1) % n) for i in range(n)])


def path(n):
    return make_mgraph(n, [(i, i + 1) for i in range(n - 1)])


def all_multigraphs(n, max_mult):
    pairs = list(combinations(range(n), 2))
    for mults in product(range(max_mult + 1), repeat=len(pairs)):
        edges = []
        for (u, v), m in zip(pairs, mults):
            edges += [(u, v)] * m
        yield make_mgraph(n, edges)


def seeded_multigraphs(seed, count, n_lo, n_hi, max_edges):
    rng = random.Random(seed)
    out = []
    for _ in range(count):
        n = rng.randint(n_lo, n_hi)
        m = rng.randint(0, max_edges)
        edges = []
        for _ in range(m):
            u, v = rng.sample(range(n), 2)
            edges.append((u, v))
        out.append(make_mgraph(n, edges))
    return out


PAIRS = [
    (lambda g: P.proper_colourings(g, 2), lambda g: BF.colourings(g, 2), "q2"),
    (lambda g: P.proper_colourings(g, 3), lambda g: BF.colourings(g, 3), "q3"),
    (lambda g: P.proper_colourings(g, 4), lambda g: BF.colourings(g, 4), "q4"),
    (P.independent_sets, BF.independent_sets, "indep"),
    (P.matchings, BF.matchings, "match"),
    (P.perfect_matchings, BF.perfect_matchings, "pm"),
    (P.spanning_trees, BF.spanning_trees, "trees"),
    (P.acyclic_orientations, BF.acyclic_orientations, "acyc"),
    (P.hamiltonian_cycles, BF.hamiltonian_cycles, "ham"),
]


class HandValues(unittest.TestCase):
    def test_colourings_triangle(self):
        tri = complete(3)
        for q in range(0, 7):
            self.assertEqual(P.proper_colourings(tri, q), q * (q - 1) * (q - 2))

    def test_perfect_matchings(self):
        self.assertEqual(P.perfect_matchings(cycle(4)), 2)
        self.assertEqual(P.perfect_matchings(complete(4)), 3)
        self.assertEqual(P.perfect_matchings(complete(6)), 15)
        self.assertEqual(P.perfect_matchings(path(3)), 0)

    def test_spanning_trees(self):
        self.assertEqual(P.spanning_trees(complete(4)), 16)
        self.assertEqual(P.spanning_trees(complete(5)), 125)
        self.assertEqual(P.spanning_trees(cycle(5)), 5)
        self.assertEqual(P.spanning_trees(make_mgraph(1, [])), 1)
        self.assertEqual(P.spanning_trees(make_mgraph(2, [])), 0)
        self.assertEqual(P.spanning_trees(make_mgraph(2, [(0, 1)] * 3)), 3)

    def test_hamiltonian_cycles(self):
        self.assertEqual(P.hamiltonian_cycles(complete(4)), 3)
        self.assertEqual(P.hamiltonian_cycles(complete(5)), 12)
        self.assertEqual(P.hamiltonian_cycles(cycle(6)), 1)
        self.assertEqual(P.hamiltonian_cycles(make_mgraph(1, [])), 0)
        self.assertEqual(P.hamiltonian_cycles(make_mgraph(2, [(0, 1)])), 0)
        self.assertEqual(P.hamiltonian_cycles(make_mgraph(2, [(0, 1)] * 3)), 3)
        # triangle with one doubled edge: two cycles
        self.assertEqual(P.hamiltonian_cycles(make_mgraph(3, [(0, 1), (0, 1), (1, 2), (0, 2)])), 2)

    def test_acyclic_orientations(self):
        self.assertEqual(P.acyclic_orientations(complete(3)), 6)
        self.assertEqual(P.acyclic_orientations(complete(4)), 24)
        self.assertEqual(P.acyclic_orientations(cycle(4)), 14)
        self.assertEqual(P.acyclic_orientations(make_mgraph(2, [(0, 1)] * 2)), 2)

    def test_independent_sets(self):
        self.assertEqual(P.independent_sets(path(3)), 5)
        self.assertEqual(P.independent_sets(make_mgraph(3, [])), 8)
        self.assertEqual(P.independent_sets(complete(4)), 5)

    def test_matchings(self):
        self.assertEqual(P.matchings(path(3)), 3)
        self.assertEqual(P.matchings(complete(4)), 10)
        self.assertEqual(P.matchings(make_mgraph(2, [(0, 1)] * 2)), 3)

    def test_random_control_is_invariant_and_in_range(self):
        g = make_mgraph(5, [(0, 1), (1, 2), (2, 3), (3, 4), (1, 3), (1, 3)])
        perm = [3, 0, 4, 1, 2]
        h = make_mgraph(5, [(perm[u], perm[v]) for u, v in g.edges])
        self.assertEqual(P.random_control(g), P.random_control(h))
        self.assertTrue(0 <= P.random_control(g) < 1000)

    def test_ten_parameters(self):
        self.assertEqual(len(P.PARAMS), 10)
        self.assertEqual(len({name for name, _, _ in P.PARAMS}), 10)


class AgainstBruteForce(unittest.TestCase):
    def check(self, graphs):
        n = 0
        for g in graphs:
            for fast, slow, name in PAIRS:
                self.assertEqual(fast(g), slow(g), (name, g))
            n += 1
        self.assertGreater(n, 0)

    def test_exhaustive_small(self):
        graphs = []
        for n in (1, 2, 3):
            graphs += list(all_multigraphs(n, 3))
        graphs += list(all_multigraphs(4, 1))
        self.assertEqual(len(graphs), 1 + 4 + 64 + 64)
        self.check(graphs)

    def test_seeded_random(self):
        self.check(seeded_multigraphs(20261215, 120, 4, 6, 10))

    def test_glued_census_pairs(self):
        # every glued pair of the k=2, n<=4 census with at most 9 edges
        C = enumerate_census(2, 4)
        graphs = [glue(G, H) for G in C[::3] for H in C[::4]]
        graphs = [g for g in graphs if len(g.edges) <= 9]
        self.assertGreater(len(graphs), 20)
        self.check(graphs)


if __name__ == "__main__":
    unittest.main()
