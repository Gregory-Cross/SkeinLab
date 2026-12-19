# Card 0063 · What closes the last LP-feasible NO arc?

**SEALED · INFERENCE.** A known directed **D₄⁺** inequality closes the entire forced subtour face for C1 arc **0→7**. Its left side is **7/2 > 3** at the only feasible LP point. Neither projected blossom/2-matching/comb inequalities nor **D₃⁺/D₃⁻** separate that point. In fact, no inequality valid for undirected tours and depending only on the direction-forgetting projection can separate it. No one of the **29** eligible arcs on the six frozen eight-vertex controls is excluded.

## The frozen point and why it is the entire face

**SOURCE (0058, TARGET.json).** C1 uses exactly the union of these two directed cycle covers; all nonlisted arcs have zero weight. The cycles are written in directed order, with closure understood.
- **P** = (0,7,1,2)(3,4,5,6).
- **Q** = (0,7,3,1)(2,5,4,6).

The forced arc 0→7 is their only common arc. The exact primal x* has value 1 there and **1/2 on each of the remaining 14 supported arcs**, all listed in TARGET.json. The same published point was checked against the two in/out degree-one equations at every vertex, nonnegativity, the fixed arc and all **254** nonempty proper outgoing shores. Minimum outgoing value is 1; 28 shores are tight. On C1 the chosen arc is also forced by the support: it is the only arc leaving 0.

**INFERENCE.** Every nonnegative vector with the in/out degree equations on this support is x(λ) = λP + (1−λ)Q for 0≤λ≤1, in incidence notation. To see this directly, on each of the seven differing rows the P-only and Q-only values sum to one. Each matching column equates the P-value on one such row to the P-value on the next under P⁻¹Q. This permutation on the differing tails is the single cycle (7,6,1,2,4,5,3), so all seven P-values equal λ. The degree equations fix the shared arc at one. An independent scan of the 40,320 successor permutations found just P and Q, both with two components.

The outgoing shore {0,1,2,7} has values 0 on P and 2 on Q, so its subtour constraint gives 2(1−λ)≥1. The shore {0,1,3,7} has values 2 on P and 0 on Q, giving 2λ≥1. Thus λ=1/2. Checking the other shores proves this is a singleton, not an empty face before strengthening, nor merely one feasible point among others.

## Exact separation in the frozen ladder

**SOURCE (FREEZE.sha256, EVIDENCE.json, and the primary formula references).** Project y_ij = x_ij + x_ji. For odd F⊆δ(H), the blossom expression is y(δ(H)∖F) + |F|−y(F) ≥ 1. A three-tooth comb requires y(δ(H)) + ∑ y(δ(T_i)) ≥ 10; disjoint teeth of size two give the usual TSP 2-matching rows. No five disjoint crossing teeth fit on eight vertices. For Dₖ, the signs refer to [the published formulas, Eq. (30)–(31)](https://www.cirrelt.ca/documentstravail/cirrelt-2007-13.pdf#page=13). Directed templates are ordered tuples, not deduplicated LP rows; projected handle complements and tooth permutations are identified.

| Rung | Exact enumeration coverage | Worst margin at x* | Violations |
|---|---:|---:|---:|
| Projected odd-set blossom | 127 handle/complement pairs, 2,122,240 odd-set templates covered by exact two-parity minimization | minimum LHS − RHS = 0 | 0 |
| Projected 2-matching (three two-vertex teeth) | 6,720 | minimum LHS − RHS = 1 | 0 |
| Other projected three-tooth combs | 36,120 | minimum LHS − RHS = 0 | 0 |
| Directed D₃⁺ and D₃⁻ | 336 tuples per sign | maximum LHS − RHS = 0 for both | 0 for both |
| Directed D₄⁺ and D₄⁻ | 1,680 tuples per sign | maximum LHS − RHS = 1/2 for both | 2 per sign |

**INFERENCE (projection obstruction).** Actually y* is **inside the eight-city undirected tour polytope**, not just its comb relaxation. It is exactly the midpoint of the undirected tours given by cyclic orders **(0,7,3,6,4,5,2,1)** and **(0,7,1,3,4,5,6,2)**. Their common edges are {0,7} and {4,5}. Every other positive edge is in exactly one of the tours and has weight 1/2. This is checked coordinate by coordinate in PROJECTION.json. Every directed tour on at least three vertices projects to an undirected tour, so substituting y=x+xᵀ into an inequality valid on undirected tours is safe; the displayed decomposition means none of those direct pullbacks can cut x*. This does not concern lifts using additional variables or retaining arc orientation.

**INFERENCE (the separating row).** D₄⁺ on ordered tuple (0,7,1,2), in the published cycle-plus-backward-chords convention, gives

    x_07 + x_71 + x_12 + x_20 + 2 x_70 + 2 x_10 + x_17 ≤ 3.

The terms x_70 and x_17 are zero on C1. The row evaluates to 4 on P and 3 on Q, so on the whole supported assignment line it is 3+λ≤3. The directed subtour shore {0,1,3,7} already forces λ≥1/2; hence the row and that shore alone (with the support and degree equations) are inconsistent. This proves the strengthened forced LP has **no feasible point**. At x*, the gap is 1/2. D₃ passed at this point and the directed search stopped at k=4. “First” means within these named families on this point, not minimal among all possible directed inequalities.

## Validity and controls

**INFERENCE (validity of the displayed row).** On any eight-city directed Hamiltonian cycle, x_70 and x_10 cannot both be one because they enter the same vertex.
- If x_70=1, then x_07=0 (no two-city subtour), x_71=0 (same tail), and x_20=x_10=0 (same head). At most one of x_12,x_17 can be used.
- If x_10=1, both x_12 and x_17 are zero (same tail), and x_20=x_70=0 (same head). At most one of x_07,x_71 can be used, since using both makes the directed three-cycle 1→0→7→1.
- If both are zero, all positive terms have coefficient one and lie inside a proper four-city shore; a full tour uses at most three arcs internal to it.

Thus the displayed inequality is valid on the complete digraph, and restricting unsupported arcs to zero preserves validity. This proof does not use the panel truth labels.

**SOURCE (exact replay).** On all 5,040 complete-digraph anchored tours the maximum row value is 3; decreasing the right side to 2 is refused by 576 of those tours. Changing a half weight of x* to zero is refused by the degree check. On each frozen support, independent anchored tour enumeration matched every pinned 0058 arc-support count. For each eligible arc the replay retained an actual tour satisfying both the original forced LP and the added inequality, rather than using numerical feasibility as a proxy.

| Case | Support arcs | Directed tours | Required / optional arcs | Eligible arcs excluded |
|---|---:|---:|---:|---:|
| A0 | 10 | 1 | 8 / 0 | 0 |
| A1 | 10 | 0 | 0 / 0 | 0 |
| B0 | 21 | 1 | 8 / 0 | 0 |
| B1 | 21 | 0 | 0 / 0 | 0 |
| C0 | 15 | 2 | 3 / 10 | 0 |
| C1 | 15 | 0 | 0 / 0 | 0 |

**INFERENCE.** Adding this one certificate to the published 0058 decisions settles its last ineligible arc, making 63/63 across the six examples. The original valid exclusions stay valid when adding a valid inequality. This is six fixed graphs and one orientation-sensitive obstruction, not a population rate, general algorithm, or scalability result.

## Replay

**SOURCE.** The package has no solver dependency. In a fresh scratch directory with the supplied files, run:

    sha256sum -c FREEZE.sha256
    python -B verify63.py.txt > fresh-evidence.json
    cmp EVIDENCE.json fresh-evidence.json
    python -B audit_projection63.py.txt > fresh-projection.json
    cmp PROJECTION.json fresh-projection.json
    sha256sum -c EVIDENCE.sha256

The author replay also used --published-oracle with the pinned 0058 ORACLE.json; the optional cross-check does not change the evidence bytes. Actual clocks are in RUN.log. Independent project review has not occurred.

**PROPOSED.** Keep C1 as a negative control for using direct symmetrization as a diagnostic: it distinguishes a known orientation-sensitive D₄ row from every symmetric cut applied through y alone. No larger experiment is needed to establish that distinction.
