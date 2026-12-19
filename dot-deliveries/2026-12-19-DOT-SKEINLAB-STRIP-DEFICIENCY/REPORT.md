# Card 0034: the grid strip's missing dimension

**Verdict — the one-dimensional deficiency does not hold for genuinely completable states. It breaks at the first tested width, t = 6 (rank 1 of 4). At t = 14 the exact rank is 1 of 64, not 63.** The one-dimensional deficiency reproduces at every tested width only after the old *necessary* filters, before testing actual completion.

## Grid: exhaustive, two independent enumerations

**SOURCE:** Card 0031 fixed the strip construction, stage selector and boundary convention; its published `logs/PANEL.csv` reports 233 distinct degree-legal forests, 144 filter survivors and rank 63 at t = 14. This pass reproduced that cut exactly and classified every descriptor by completion.

| t | Chosen stage | Degree-legal descriptors / CKN rank | Necessary-filter survivors / CKN rank | Exactly completable descriptors / CKN rank | Exact CKN deficiency |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 6 | 64 | 5 / 4 | 3 / 3 | 1 / 1 | 3 |
| 8 | 84 | 13 / 8 | 8 / 7 | 1 / 1 | 7 |
| 10 | 104 | 34 / 16 | 21 / 15 | 1 / 1 | 15 |
| 12 | 124 | 89 / 32 | 55 / 31 | 1 / 1 | 31 |
| 14 | 144 | 233 / 64 | 144 / 63 | 1 / 1 | 63 |

**SOURCE:** The reserved close edge is `(0,1)` in all five cuts. Both enumerations found exactly one acyclic future cover before adding the close edge. Only one distinct prefix descriptor (not necessarily one concrete prefix cover) makes a single spanning cycle with that future. Neither enumeration hit its cap. See `logs/GRID-SUMMARY.json` and `logs/grid-crosscheck.jsonl`.

**INFERENCE:** To check completeness, split any completing Hamiltonian cycle along the cut and remove the close edge from the suffix. Both parts have prescribed degrees and no closed components. Conversely, matching the endpoint paths of two such covers gives a Hamiltonian cycle precisely when their compressed union on the boundary is a single cycle, since every vertex already has degree two in the full union. This turns the two finite exhaustive cover enumerations into an exact test. In the actual support-owned compatibility matrix there is one suffix column, one nonzero row, rank one and no right kernel. The nullities in the table instead use the ambient CKN columns.

**SOURCE:** All right-kernel bases are in `KERNELS.json`, by width and matrix. Each hexadecimal number represents an entire vector, with bit zero representing the first CKN column; omitted leading zeroes are zero coordinates. Columns use increasing bit masks, port order as in Card 0031's `postimage/checker/check31.py.txt:ckn_columns` on the increasing boundary vertex order. In the fixed-column convention the necessary-filter one-dimensional generators are `6`, `e8`, `6880`, `e8808000`, `6880800080000000`. These are not the kernel of the exactly completable row set. Exact t = 6 already has the three independent vectors `1`, `6`, `8`.

**INFERENCE (why the suffix is unique on these cuts):** In column-major numbering with w = t, the nonanchor boundary is `{2w+3,…,3w−1} ∪ {3w+2}`. The future support is the teeth `(2w+r,3w+r)` for `3 ≤ r < w`, and the path edges `(3w+r,3w+r+1)` for `2 ≤ r < w−1`. Every nonanchor boundary vertex has exactly one future edge, so those edges are forced. Vertex `3w+3` then has degree two already. Each of the remaining `w−4` unseen vertices needs exactly one more edge, and on their even path only the alternating perfect matching works. This argument explains the unique suffix on precisely that shape; it does not prove that the selector produces this shape at every width.

**INFERENCE:** There is no all-width one-deficiency theorem for exact completion at these cuts. No extrapolation is claimed for the necessary-filter pattern, for other grid cuts, or beyond t = 14.

## Rider A: two different cylinder matrices give different answers

**SOURCE / INFERENCE:** On the published t = 20 cylinder, the witness-by-standard-CKN matrix has rank 512 and 54,658 ones, but cannot be permuted to nonsingular triangular form: every row has at least 10 ones, whereas a nonsingular triangular binary matrix has a row of weight one. The same obstruction also has an alternating-cycle certificate in `logs/RIDER-A.json`.

**SOURCE / INFERENCE:** The witness-by-witness matching-connectivity matrix *does* have a compact triangular certificate at t = 20, using independent row and column permutations. Number witnesses zero-based in the four chunks' published order. Use rows `254,253,…,0,256,511,255,257,258,…,510` and exactly the reverse order for columns. Check 512 ones on the diagonal and all 130,816 zeros below it. Writing the new row positions as 9-bit integers labels the paired original rows by complementary codes. A common permutation cannot work, since the original symmetric matrix has an all-zero diagonal. This is a finite certificate for the **witness self-matrix**, not for the projected matrix, the actual support-owned suffix matrix, or cylinder attainment at every even width.

**SOURCE:** Exactly 2 of the 512 witnesses have no interleaving chords in cyclic order `[0,20,44,…,60,63]` (published rows 255 and 511). This is an order-specific statement, not a claim that all 20 endpoints lie on a single face in the natural concentric cylinder embedding.

## Rider B: the injected seed helped, but did not recover direct enumeration

**SOURCE:** Fixed 0031 cylinder t = 16, stage 171. Using the original criteria, unmodified direct enumeration replayed 694 descriptors at rank 128/128 (80,000 nodes); the original seeded arm found none (12,000 seed nodes). Injecting the first direct witness accepted by the inherited checker gave 69 descriptors at rank 58/128 after 80,000 unchanged move proposals (338 covers). The direct and injected sets share 64 descriptors of rank 58; the five injected-only descriptors do not raise that rank. The direct arm was capped, so those five are not necessarily unreachable by direct enumeration.

**SOURCE / INFERENCE:** The injected seed passes the original filters, but is not genuinely completable. Its selected edges `(35,36)` and `(35,51)` force the only residual choices `(36,52)` and `(51,52)`, giving a proper 4-cycle. We did not change the seed or retune the arm after that finding. The intervention answers the inherited filter-defined comparison, not a claim about reach from a truly completable seed. It establishes that seeding was one bottleneck but does not decide whether the remaining gap is a move-space restriction or the cap.

## Historical caveats and scope

**SOURCE:** In 0031 all 48 nonstrip arms at t ∈ {16,18,20} were censored: enumerated and seeded arms for line, chords, circle, thinned, relabelled, staggered, random-circle and random-staggered. The 32 plateau in the capped enumeration is an enumeration-order artifact, not an intrinsic bound. We ran no new nonstrip arms. The stale nested `INDEPENDENT-BINDINGS.json` is not carried forward; this delivery binds its own replay instructions. These are fixed-cut results, not solved tour timings or a general algorithm.
