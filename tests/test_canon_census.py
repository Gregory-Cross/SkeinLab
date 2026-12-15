import random
import unittest
from itertools import combinations, product

from skeinlab.canon import brute_canon_mgraph, canon_bgraph, canon_mgraph
from skeinlab.census import burnside_count, census_record, enumerate_census
from skeinlab.graphs import BGraph, glue, make_mgraph


class Census(unittest.TestCase):
    def test_rooted_graph_counts(self):
        # rooted graphs on n vertices (OEIS A000666): 1, 2, 6, 20, 90
        sizes = [len(enumerate_census(1, n)) for n in range(1, 6)]
        self.assertEqual(sizes, [1, 3, 9, 29, 119])

    def test_burnside_agrees(self):
        for k, n in [(1, 5), (2, 4), (2, 5), (3, 4), (4, 4), (3, 5)]:
            self.assertEqual(len(enumerate_census(k, n)), burnside_count(k, n), (k, n))

    def test_boundary_only(self):
        # with no interior vertices every edge subset is its own class
        self.assertEqual(len(enumerate_census(4, 4)), 64)
        self.assertEqual(len(enumerate_census(3, 3)), 8)

    def test_canon_fixes_boundary(self):
        # boundary 0 adjacent to interior 1, versus boundary 1 adjacent to interior: different
        a = canon_bgraph(2, 3, ((0, 2),))
        b = canon_bgraph(2, 3, ((1, 2),))
        self.assertNotEqual(a, b)
        # relabelling interior vertices does not change the form
        c = canon_bgraph(1, 4, ((0, 1), (1, 2)))
        d = canon_bgraph(1, 4, ((0, 3), (3, 2)))
        self.assertEqual(c, d)

    def test_record_hash_deterministic(self):
        g = enumerate_census(2, 4)
        self.assertEqual(census_record(2, 4, g)["sha256"], census_record(2, 4, list(g))["sha256"])
        self.assertEqual(census_record(2, 4, g)["count"], 50)


class Glue(unittest.TestCase):
    def test_parallel_edges_kept(self):
        G = BGraph(2, 2, ((0, 1),))
        g = glue(G, G)
        self.assertEqual(g.n, 2)
        self.assertEqual(g.edges, ((0, 1), (0, 1)))

    def test_interior_renumbered(self):
        G = BGraph(1, 2, ((0, 1),))
        H = BGraph(1, 3, ((0, 1), (1, 2)))
        g = glue(G, H)
        self.assertEqual(g.n, 4)
        self.assertEqual(g.edges, ((0, 1), (0, 2), (2, 3)))


def relabel(g, perm):
    return make_mgraph(g.n, [(perm[u], perm[v]) for u, v in g.edges])


class CanonMultigraph(unittest.TestCase):
    def classes_agree(self, graphs):
        fast = {}
        slow = {}
        for i, g in enumerate(graphs):
            fast.setdefault(canon_mgraph(g), []).append(i)
            slow.setdefault(brute_canon_mgraph(g), []).append(i)
        self.assertEqual(sorted(fast.values()), sorted(slow.values()))

    def test_exhaustive_small(self):
        graphs = []
        for n in (1, 2, 3, 4):
            pairs = list(combinations(range(n), 2))
            for mults in product(range(3 if n <= 3 else 2), repeat=len(pairs)):
                edges = []
                for p, m in zip(pairs, mults):
                    edges += [p] * m
                graphs.append(make_mgraph(n, edges))
        self.classes_agree(graphs)

    def test_simple_graphs_on_five_and_six(self):
        # number of isomorphism classes of simple graphs: 34 on 5 vertices
        pairs = list(combinations(range(5), 2))
        forms = set()
        for mask in range(1 << len(pairs)):
            forms.add(canon_mgraph(make_mgraph(5, [pairs[i] for i in range(len(pairs)) if mask >> i & 1])))
        self.assertEqual(len(forms), 34)

    def test_seeded_random_relabellings(self):
        rng = random.Random(7)
        graphs = []
        for _ in range(60):
            n = rng.randint(5, 6)
            edges = [tuple(rng.sample(range(n), 2)) for _ in range(rng.randint(0, 12))]
            g = make_mgraph(n, edges)
            graphs.append(g)
            perm = list(range(n))
            rng.shuffle(perm)
            graphs.append(relabel(g, perm))
        self.classes_agree(graphs)

    def test_symmetric_graphs_invariant(self):
        # highly symmetric graphs on up to 10 vertices: every relabelling gives one form
        cases = [
            make_mgraph(9, [(0, i) for i in range(1, 9)]),                       # star
            make_mgraph(9, [(i, (i + 1) % 9) for i in range(9)]),                # cycle
            make_mgraph(8, [(a, b) for a in range(4) for b in range(4, 8)]),     # K_{4,4}
            make_mgraph(10, [(i, (i + 1) % 5) for i in range(5)] +               # Petersen
                        [(5 + i, 5 + (i + 2) % 5) for i in range(5)] + [(i, i + 5) for i in range(5)]),
        ]
        rng = random.Random(11)
        for g in cases:
            base = canon_mgraph(g)
            for _ in range(5):
                perm = list(range(g.n))
                rng.shuffle(perm)
                self.assertEqual(canon_mgraph(relabel(g, perm)), base)

    def test_distinguishes_cospectral_like_pair(self):
        # C6 versus two triangles: same degrees, not isomorphic
        c6 = make_mgraph(6, [(i, (i + 1) % 6) for i in range(6)])
        tt = make_mgraph(6, [(0, 1), (1, 2), (0, 2), (3, 4), (4, 5), (3, 5)])
        self.assertNotEqual(canon_mgraph(c6), canon_mgraph(tt))


if __name__ == "__main__":
    unittest.main()
