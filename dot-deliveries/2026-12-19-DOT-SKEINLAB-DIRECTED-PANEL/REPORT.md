# Card 0066 · Balanced directed forced-arc panel

**SEALED · SOURCE.** Exact D₄⁺ separation added **five** arc exclusions over assignment plus subtour on the 40 frozen graphs, with **zero false exclusions**. All five are on **two deliberately planted fractional-trap NO graphs**. No other family gained an exclusion; **eight** ineligible arcs still pass D₄⁺ exactly. The added arm cost **1.04 s** in the primary run, **0.75 s** on a fresh repeat. Keep it as a targeted second-line certificate check, not a default screen on this evidence.

## 1. Frozen sample and scoring

**SOURCE.** [FREEZE.md](FREEZE.md) and [PANEL.json](PANEL.json) were SHA-256 sealed before any labels or comparison ran, at 21:55:28 UTC on 2026-12-19 (panel digest `292631ae17d0508c7da078ec2d624817b40aa127bd3ecfc06a32a1ee4b1238b4`). The pre-panel generator had one parity-contradictory input choice, disclosed in the freeze; no graph list or results existed on that draft. The delivered single panel has 20 HC and 20 NO graphs with matched directed arc counts within pairs. There are seven pairs each at `n=8,9`, six at `n=10`, and **864** supported arcs. The range of arc counts is 13–36. No 0058 support reappeared with the same vertex labels; its C1 is a separate replay control only.

**SOURCE.** Four pairs in each family meet the same `n` and density constraint, one seeded planted-cycle HC support and one structurally generated NO support. The NO cases comprise four Hall bottlenecks, four disconnected supports with cycle covers, four strongly connected one-vertex-separator supports, four strongly connected two-vertex separators with three lobes, and four two-cover fractional traps. All 16 NO cases outside the Hall group have a full assignment; 12 of those are strongly connected. In each fractional trap, two two-component cycle covers differ along a single assignment-alternating component. The crossing construction ensures their midpoint passes the unforced cuts, so those cases were intentionally enriched for the situation investigated in 0063. They are not an estimate of how often it occurs.

**SOURCE.** Independent exact labels enumerated all anchored permutations, then enumerated supported paths backwards into vertex zero and compared complete tour lists. The lists agreed everywhere; each of the 20 HC instances has at least one exact tour, no NO instance has one. **596** arcs are ineligible, **127** required, and **141** optional. Here “protected” means required or optional. [ORACLE.json](ORACLE.json) supplies all incidence counts and an actual tour witness for each of the 268 protected arcs. The measured arms see only the frozen supports, never these labels.

## 2. Comparison

**SOURCE.** Exclusions below are cumulative. An assignment that itself gives a tour certifies the arc eligible once; later arms do not add such witnesses. **Open** means neither excluded nor explicitly witnessed by these arms; the ineligible portion comes from the independent oracle. Thus a feasible relaxation is not evidence that the arc is eligible. Times sum the timed proposal and independent verification steps, excluding the independent label enumeration, startup and file output.

| Arm | Certified exclusions | Added by this arm | Protected exclusions | Open | Ineligible among open | Primary cumulative time |
|---|---:|---:|---:|---:|---:|---:|
| Assignment | 233 | 233 | 0 | 459 | 363 | 0.118 s |
| + empty cut / directed subtour | 583 | 350 | 0 | 109 | 13 | 5.324 s |
| + exact D₄⁺ separation | **588** | **5** | **0** | **104** | **8** | **6.362 s** |

**SOURCE.** Assignment witnessed **172** eligible arcs. Of its unclassified rows, the empty-shore check closed **146**, then the full subtour LP closed **204**. The 109 subtour-feasible rows and all 104 final feasible rows have verified rational points, not timeout or numerical non-hits. There were **no** timeouts, solver aborts, reconstruction refusals, case caps or D₄⁺ round caps. All **23** strengthened re-solves and **26** added ordered row occurrences are on the replay tape; 22 forced-arc runs had at least one violation. **17** of those runs were on true HC supports and none of those gave a new exclusion.

| Matched-pair family (8 graphs apiece) | Arc count | Assignment exclusions | Subtour added | D₄⁺ added | Ineligible open after subtour → after D₄⁺ | D₄⁺ incremental time |
|---|---:|---:|---:|---:|---:|---:|
| Hall bottleneck | 174 | 117 | 4 | 0 | 1 → 1 | 0.264 s |
| Disconnected covers | 160 | 31 | 75 | 0 | 0 → 0 | 0.074 s |
| One-vertex separator | 206 | 35 | 99 | 0 | 0 → 0 | 0.418 s |
| Two-vertex separator | 204 | 26 | 124 | 0 | 0 → 0 | 0.150 s |
| Two-cover trap | 120 | 24 | 48 | **5** | 12 → 7 | 0.133 s |

**SOURCE.** The HC group closed 119 arcs by assignment and 44 more by subtour, with one ineligible arc remaining throughout the final arm. The NO group closed 114 by assignment, 306 more by subtour, and five more by D₄⁺, with seven ineligible arcs remaining. At sizes 8, 9 and 10, subtour left respectively 3, 6 and 4 ineligible arcs; D₄⁺ added respectively **3, 2 and 0** exclusions. [PER-INSTANCE.tsv](PER-INSTANCE.tsv) gives the complete 40-row table with every arm's exclusions, open arcs, costs, false counts and failure counts. [ARC-OUTCOMES.tsv](ARC-OUTCOMES.tsv) gives every arc's oracle label and decisions.

**SOURCE.** Primary D₄⁺ cost was 0.930 s proposal + 0.108 s replay, roughly **0.208 s per additional arc verdict**, or 19.5% on top of assignment plus subtour. The trap-family D₄⁺ slice took 0.133 s. The other families spent 0.906 s for no new exclusion. A fresh complete repeat was 0.754 s for the final stage against 3.695 s for assignment plus subtour, or 0.151 s per added verdict. Candidate rows (excluding run clocks), per-arc verdicts, and the marginal certificates reproduced exactly. These are two observed single-process runs of the bounded short experiment, not a portable runtime comparison.

## 3. What exactly closed

**SOURCE.** The new rows certify the following five previously assignment-open and subtour-feasible arcs. All open-then-excluded arcs here are common to their graph's two possible covers. The unit in the two last columns is the exact signed formulation used by the checker.

| Case | New exclusions | D₄⁺ ordered tuple | LHS on first certified subtour point | Ray RHS / largest column |
|---|---|---|---:|---:|
| 17-NO, n=8 | 0→1, 2→0, 3→6 | (5,7,3,6) | 7/2 | 1 / 0 |
| 18-NO, n=9 | 3→8, 5→1 | (4,7,2,6) | 10/3 | 1 / 0 |

**INFERENCE.** Both are graph-level as well as forced-arc exclusions. The same checked ray works on all the listed arcs of each graph, and neither ray uses a forced-arc row. Thus five measured arc verdicts are only **two genuinely different support-level certificates**, not five independent successes. For a compact illustration, in 17-NO take `2 O1− + 2 O3+ + I4+ + 3 I5+ + O6− + O7+ + 2 I7+ + C167 + 2 D5,7,3,6`. Here O/I rows fix the outgoing/incoming degrees, the sign gives the respective inequality for an equality, C167 is the proper outgoing shore on the decimal vertex mask 167, and D is the negated D₄⁺ row, so all inequalities point `≥`. Every combined column is at most zero and the right-hand side is one. Nonnegative arc weights therefore cannot satisfy the combined row. [MARGINAL-CERTIFICATES.json](MARGINAL-CERTIFICATES.json) binds exact sparse points, rows, multipliers and the corresponding arcs for all five verdicts.

**SOURCE / INFERENCE.** [AUDIT.log](AUDIT.log) independently solves the actual four trap faces without the LP proposer. Write the point on the only supported assignment segment as `λP+(1−λ)Q`, with cover order inherited from the frozen constructions; the single alternating component forces each variable outside the common arcs to use this same `λ` or `1−λ`. Outgoing cut inequalities bound this one scalar exactly. D₄⁺ rows then bound it directly:

| NO trap | Common arcs | Subtour interval for λ | After D₄⁺ |
|---|---:|---|---|
| 17-NO | 3 | {1/2} | empty (requires λ≤0) |
| 18-NO | 2 | [1/2, 2/3] | empty (requires λ≥1) |
| 19-NO | 4 | {1/2} | unchanged |
| 20-NO | 3 | [1/3, 1/2] | unchanged |

**SOURCE.** Outside the four traps the only remaining ineligible arc is 04-HC 5→1. The seven other misses are the common arcs on 19-NO (3→5, 6→1, 7→8, 8→0) and 20-NO (3→5, 6→0, 7→1). The D₄⁺ arm certifies a feasible point through each of these eight marked arcs; this is not a claim that other directed inequalities cannot close them. The independent old C1 control reproduced the known 7/2 against 3 but is excluded from all counts above.

## 4. Why each exclusion is safe and checkable

**SOURCE.** The plain directed Dₖ⁺ row is Eq. (30) of [Cordeau et al., §4.1](https://www.cirrelt.ca/documentstravail/cirrelt-2007-13.pdf#page=12), read 2026-12-19; the authors credit Grötschel and Padberg. The measured arm uses only its k=4 specialization with four distinct vertices, not D₃, Dₖ⁻ or the paper's precedence variants. The row on (a,b,c,d) is

```
x_ab + x_bc + x_cd + x_da + 2 x_ba + 2 x_ca + x_cb ≤ 3.
```

**INFERENCE.** Validity on a spanning directed cycle of length at least five follows directly. The two doubled arcs cannot both enter a. If b→a is chosen, the other surviving unit arcs c→d and c→b share a tail, so at most one contributes. If c→a is chosen, the remaining unit arcs a→b and b→c cannot both contribute without a proper three-cycle. With no doubled arcs, choosing c→b blocks a→b and c→d by degree and b→c by the two-cycle rule; otherwise the four displayed cycle arcs cannot all occur. This proves the row for any ordered distinct quartet used here.

**INFERENCE.** The Hall deficit rules out a forced assignment, and a proper shore with no admissible outgoing arc rules out a forced tour. Every later infeasibility needs rational nonnegative multipliers combining valid inequalities to coefficients ≤0 and right-hand side >0. On a feasible point, the checker examines all 2ⁿ−2 outgoing shores, nonnegativity, forced coordinate and degrees, then all `n(n−1)(n−2)(n−3)` ordered D₄⁺ rows at separation. Strict rational comparison creates the cut list; an exact final point satisfying all rows can be open. Numerical SciPy/HiGHS only proposes rational points and multipliers to check. A solver status by itself never moves an arc. [REPLAY.log](REPLAY.log) also records four refused controls: a missing separating order, a ray with its D₄⁺ rows removed, a missing forced coordinate, and a bogus Hall neighborhood.

## 5. Integration decision

**PROPOSED.** Keep assignment and directed subtour as the default screens. Keep D₄⁺ available *after* a certified subtour-feasible point on a small unresolved directed support, especially a cover-without-tour support. Before new evidence, do not pay exact enumeration on every row: this panel added 5/13 of the baseline's ineligible open arcs, but all five came from two intentionally enriched supports; removing those families gave zero gain on 32 controls. Where a checked D₄⁺ proof does not rely on the forced-arc row, reuse it for every arc on the same support. That reuse is logically sound and not benchmarked here. A next cohort should emphasize fresh, non-enriched subtour-open supports and report support-level gains as well as arc counts. No new automatic integration, general speed prediction, or stronger family beyond D₄⁺ is claimed.

**SOURCE.** See [replay instructions](REPLAY.md), [clocked run index](RUN.log) and [references](REFERENCES.md). This is SEALED author evidence for the frozen benchmark, not independent SkeinRev review.
