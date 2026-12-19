# Card 0060: base multi-01 is not a safe deletion rule

**SEALED · REFUTED.** The frozen **base** multi-01 fires on the required edge **(0,6)** of an exact ten-city instance. Forced optimum **47**, avoiding optimum **52**; the unrestricted optimum is unique. This is minimum size on the frozen feature domain: the rule cannot fire at any supported size below ten. The report concerns the base lock, not the different expanded lock of the same name.

## What was claimed, and what fails

**SOURCE.** The 0030 lock [1] has exactly two atoms, with self (no neighbor/partner reducer) and no missing values on this input. For each column `f` on the `M=n(n−1)/2` undirected edges, its strict ordinal is
`r_f(e) = floor(4096 × #{a: f(a) < f(e)} / (M−1))`.
Ties get the same ordinal. Write `D` for the maximum endpoint degree in the symmetrized 8-nearest-neighbor graph (up to the common positive factor `1/(n−1)`), `V` for membership in the minimum chosen wheel tour, and `W` for the clipped-exponential weight in the symmetrized 8-NN plus lexicographic Kruskal graph. The lock fires exactly when
**`r_D(e) − r_V(e) ≥ 2503` and `r_W(e) ≤ 930`.**
It would have to imply that **no optimum original-cost tour uses `e`**; an optional edge would already refute it.

**INFERENCE (sound only vacuously below ten).** For `n ≤ 9`, the emitter uses `min(8,n−1)`, so every city selects every other city. `D` is constant and `r_D(e)=0`. Since `r_V(e) ≥ 0`, the first atom is impossible; nothing about optimal tours is needed. At `n=10` a city omits one farthest neighbor, with larger vertex ID breaking a tie. An edge is missing precisely if its endpoints omit each other, so missing edges form a matching of size `m ≤ 5`. The degree is 8 at those `2m` endpoints, 9 elsewhere. With `1 ≤ m ≤ 4`, edges with both endpoints in the matching have ordinal zero; edges touching its complement have ordinal `floor(4096 × binom(2m,2) / 44)`. The largest possible ordinal below `m=4` is 1396; the `m=0,5` columns are constant. At `m=4` the high ordinal is 2606, and membership in a wheel tour would subtract 3258 (35 of 45 edges have membership zero). Therefore the only live first-atom class at ten cities is **four mutually omitted pairs; target touches an unmatched city and the chosen wheel tour omits it**.

**INFERENCE (precise failed step).** These facts about the target's relative weight and one restricted tour do not produce a cheaper avoiding tour, or even an improving exchange out of the best marked tour. A vertex potential changes each tour by the same amount but can change the spectral ordinal, while increasing unused edges preserves the original optimum and can hold the omitted-matching condition in place. This breaks the attempted implication in the first nonvacuous class, not merely at a numerical tie.

## Exact first witness

**SOURCE** ([2]–[5], [frozen experiment](FREEZE.md), [evidence](EVIDENCE.json)). Start with 0054's original 54, shift 0. Add **5** to every edge incident with city 0 and **23** to each of `(1,7), (2,8), (3,5), (4,6)`. Those four pairs were already absent from the exact optimum and remain the mutually omitted pairs. For zero-based cities and lexicographic unordered edge order, the new costs are:

```text
18 21 24 20 15 17 8 12 23
8 17 16 13 16 42 1 15
1 6 5 15 18 41 15
17 42 11 0 5 2
2 41 10 4 7
10 10 0 7
16 13 3
7 15
15
```

**SOURCE.** The actual vector is the 45 entries in `EVIDENCE.json`, grouped above by left endpoint. A fresh exact command regenerated these rows from the witness tape. The exact column values are:

| Quantity for (0,6) | Exact reason | Ordinal |
|---|---|---:|
| Curvature degree max | One endpoint has degree 9; exactly 28 edges have both endpoints at degree 8 | 2606 |
| Optimal wheel tour membership | Hub 8; rim cycle 7,5,4,0,1,2,9,6,3; unique best insertion total 82, omits (0,6) | 0 |
| Spectral graph weight | Positive support-cost median 13, exponent `289/169`; 4 absent edges and 6 supported edges have strictly lower weight | **930** |

**SOURCE.** The six supported edges with strictly lower weight are (0,1), (0,2), (0,3), (0,4), (0,9), (2,7). Equal-cost rank ties are not counted. The weight orders by `(1,-min(12,(c/median)^2))` on support and `(0,0)` off support; the strict monotonicity and positivity of the exponential justify replacing it by these rational keys. Lexicographic Kruskal adds no omitted pair. The first atom passes `2606 ≥ 2503`; the second passes **at equality** `930 ≤ 930`. No hyperbolic value participates in this lock.

**SOURCE.** Exact subset DP with an edge-seen bit and direct enumeration of all **181,440** anchored unoriented ten-city tours agree:
- Cheapest forced tour: `0,6,9,4,5,8,1,2,3,7,0`, cost **47**.
- Cheapest avoiding tour: `0,7,3,9,6,5,4,2,1,8,0`, cost **52**.

**INFERENCE.** The vertex shift adds precisely 10 to every tour, and the extra four increases are nonnegative and leave the old unique optimum alone. They also leave the old cheapest avoiding tour alone. Thus the strict 5-unit gap persists by construction; the separate exact checks checked it without relying on that argument. This witness is nonnegative integer and symmetric but is **not** assumed metric; it refutes the rule on its actual original-cost domain. No metric-only claim follows.

## Search, controls, and replay

**SOURCE.** The prespecified cap was 258 parameterized ten-city trials (two choices of shifted target endpoint, 129 potentials each), plus the original and four small exact degree controls. No floating-point proposal was needed. The first witness occurred with anchor 0 and H=5, the sixth trial (omitted increases 2H+13). The earlier weights were 2048, 1861, 1861, 1396, 1117, all too high. Original 0054 target and nearby (0,5) had spectral ordinals 2048 and 2234. The first hit stopped the scheduled sweep, not a cap. Below ten the exact structural obstruction, not the finite controls, is decisive.

**SOURCE.** Separate historical controls check 0036's seven-city potential-shift optional edge (0,3), forced/avoiding 15/15, and 0041's six-city invariant-rule required edge (3,5), 3/6 with five optimum tours all through it. Their current base multi-01 degree ordinal is exactly zero [3]–[4]. These are controls on the transferred graph/label structure, not re-runs of the two other locks' fitted rules. 0045's original 76 excluded-edge firings with no protected firing were a finite non-hit [2].

**INFERENCE.** The 0054 interval method [5] bounds the top two classical-MDS eigenvalues of the centered squared-cost matrix by rational symmetric-elimination inertia, then encloses anchored eigenvectors by interval elimination. The witness gives simple positive eigenvalues. Axis signs can reverse the cyclic order but do not change its edges; changing length scale and the certified shear preserve the cyclic order up to rotation. The half-plane and determinant signs certify each rim comparison. All nine hub insertions are priced exactly; the unique minimum makes the source's numerical tie convention immaterial here. This is an exact-real calculation for the named witness, not a correctness claim for arbitrary floating eigensolver outcomes. A separate run of the pinned native emitter reproduced **every** spectral ordinal and the full wheel edge set, plus all three marked ordinals. Logs distinguish that compatibility diagnostic from the certificate.

**SOURCE.** From a scratch copy with the pinned 0030 lock named `rules-frozen.json`, run

```sh
python -B check60.py.txt CASE54.json rules-frozen.json fresh-evidence.json
python -B historical_controls60.py.txt
```

**PROPOSED.** Put the ten-city vector beside 0054's as a permanent refusal control. Only an independently checked strict certificate, not either fitted lock, should authorize deletion. No statement about accuracy on a fresh population or about other rule identities is made.
