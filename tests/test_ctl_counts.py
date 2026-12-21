"""Tour-count facts the controller's tests rest on (card 0021; checked in the triage of Duet R1, section 3, and
its erratum: the lab's 0073 panel is eight-city): the number of tours, of tours through an edge, the sizes of the
2- and 3-exchange neighbourhoods, and the number of MAX3 patterns. Each count is taken here by enumeration from
the definition and compared with the closed form and with what the controller's own enumerations produce."""
import itertools
import unittest

from tests import ctl_support as S

K = S.module("tsp_check")
T = S.module("tsp_tests")

# n: (tours, tours through one edge, |N_2|, tours at exactly three removed edges, |N_3|)
FACTS = {5: (12, 6, 5, 5, 10), 6: (60, 24, 9, 20, 29), 7: (360, 120, 14, 49, 63), 8: (2520, 720, 20, 96, 116),
         9: (20160, 5040, 27, 165, 192)}
FACTORIAL = {2: 2, 3: 6, 4: 24, 5: 120, 6: 720, 7: 5040, 8: 40320}


class Counts(unittest.TestCase):
    def test_tours_and_neighbourhoods(self):
        for n, (tours, through, n2, exactly3, n3) in FACTS.items():
            B = S.Brute(n)
            self.assertEqual(len(B.tv), tours)
            self.assertEqual(len(set(B.tm)), tours)
            self.assertEqual(tours * 2, FACTORIAL[n - 1])                     # (n-1)!/2
            self.assertEqual({len(js) for js in B.by}, {through})
            self.assertEqual(through, FACTORIAL[n - 2])                       # (n-2)!
            self.assertEqual(n2 * 2, n * (n - 3))                             # n(n-3)/2
            self.assertEqual(n2 + exactly3, n3)
            for i in sorted({0, tours // 3, tours - 1}):
                d = [(B.tm[i] ^ m).bit_count() >> 1 for m in B.tm]
                self.assertEqual((d.count(2), d.count(3)), (n2, exactly3))
                self.assertEqual(d.count(1), 0)                               # no two tours differ in one edge
                for k, size in ((2, n2), (3, n3)):
                    want = {frozenset(B.E[q] for q in B.te[j]) for j, x in enumerate(d) if 2 <= x <= k}
                    self.assertEqual(T.neighbourhood(B.tv[i], k), want)       # the controller's enumeration is N_k
                    self.assertEqual(len(want), size)

    def test_the_eight_city_facts(self):
        self.assertEqual(FACTS[8], (2520, 720, 20, 96, 116))
        self.assertEqual(FACTS[7][:3] + FACTS[7][4:], (360, 120, 14, 63))
        self.assertEqual((FACTS[9][2], FACTS[9][4]), (27, 192))

    def test_marked_tours_are_the_tours_through_the_edge_once_each(self):
        for n in (4, 5, 6, 7, 8):
            pairs = list(itertools.combinations(range(n), 2))
            for a, b in (pairs if n <= 6 else pairs[:: 5]):
                got = [K.tour_edges(t) for t in K.marked_tours(n, a, b)]
                self.assertEqual(len(got), FACTORIAL[n - 2])
                self.assertEqual(len(set(got)), len(got))
                self.assertTrue(all((a, b) in es and len(es) == n for es in got))
                self.assertTrue(all(sorted(t) == list(range(n)) for t in K.marked_tours(n, a, b)))

    def test_max3_pattern_counts(self):
        self.assertEqual([T.max3_pattern_count(n) for n in (5, 6, 7, 8, 9, 10)], [2, 6, 21, 55, 120, 231])
        for n in (5, 6, 7, 8, 9, 10):
            c = S.hash_matrix(n, 1, 9, "patterns")
            self.assertEqual(K.max3_margin(c, 0, 1, 2)[1], T.max3_pattern_count(n))
            self.assertEqual(K.max3_margin(c, n - 1, 1, 3)[1], T.max3_pattern_count(n))

    def test_comb_row_counts(self):
        self.assertEqual(len(T.comb_rows(7)), 2100)
        self.assertEqual(len(T.comb_rows(6)), len({r[0] for r in T.comb_rows(6)}))
        with self.assertRaises(ValueError):
            T.comb_rows(8)


if __name__ == "__main__":
    unittest.main()
