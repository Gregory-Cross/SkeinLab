# Card 0073 · Can the fits choose the next exact proof?

**SEALED · SOURCE. No incremental fit gain on this frozen panel.** At the fixed 12-token budget, the fit-and-LP chooser verified **245/256** hard exclusions in cross-family development and **58/64** in the fresh block family. The strongest controls verified exactly those counts too: **zero** raw or headroom lift in either comparison. The whole ladder proved **312/320**; every remaining edge had a best forced tour no more expensive than the incumbent, so no sound lower bound could strictly beat that incumbent. Not a general negative result about fits.

## 1. Freeze and truth

**SOURCE.** [FREEZE.md](FREEZE.md) locks the study, including the deciding bar, before data or feature measurements. [PANEL.sha256](PANEL.sha256) locks the realized matrix and panel bytes before any fit is computed. Three generated eight-city families: **I**, independent integer costs with ties, shifted to a strict metric; **G**, Manhattan distances on a small integer grid plus a common constant; and **B**, the separate fresh block-toll metric family. There are 20 instances per family and no replacement after labelling. B is separate from SkeinLab's existing held-out pools; no B2 held-out source was opened. Labels came from all 2,520 anchored unoriented tours per graph and were independently reproduced by an edge-conditional subset recurrence. The latter reconstructs forced OPT by splitting the tour at the mark and avoids it by forbidding the edge. The exact original costs, labels, row identities and eligible-screen masks stay fixed. [Cases](CASES.json) · [Panel digest](PANEL.sha256) · [Per-instance summary](CASE-SUMMARY.tsv).

| Family | Graphs | Open after screen | Hard E among open | Checked by at least one rung |
|---|---:|---:|---:|---:|
| I · development | 20 | 296 | 108 | 108 |
| G · development | 20 | 375 | 148 | 144 |
| B · fresh family | 20 | 260 | 64 | 60 |
| Total | **60** | **931** | **320** | **312** |

**SOURCE.** Of all 1,680 edge instances, 1,069 are E, 243 optional and 368 required. The common cheap screen closed 661 via unforced SEC reduced-cost fixing and another 88 via a zero-penalty rooted 1-tree lower bound with the mark forced. No protected edge was removed. The chooser's candidate set is the **whole** open set, not the 320 edges the oracle later calls hard E. Its arm inputs contain neither that mask's labels nor any conditional exact optima. Incumbents come from four fixed nearest-neighbour starts with at most one strict 2-opt pass each. They were optimal in 57 of 60 cases by the separate oracle; knowing that was not a permission to substitute exact optima.

## 2. The proof-reason panel

**SOURCE.** “Can prove” counts the rung in isolation against the same common screen and incumbent. “First” uses the declared ladder order. Counts overlap outside the first column. No reconstruction refusal, exhausted comb cap, panel cap, or false exclusion occurred. In particular, a tie is never a proof.

| Exact rung | Can prove / 320 | First | What it checks |
|---|---:|---:|---|
| JV third-city | 7 | 7 | Two strict swaps covering each way the third city must attach |
| MAX3 | 20 | 13 | Hidden-edge completion fibers for one fixed third star |
| Forced 1-tree | 86 | 77 | Minimal constrained tree at each frozen root/penalty, compared with the incumbent |
| Forced subtour LP | 303 | 206 | Rational, matching primal and dual on degree/box/cut rows |
| Forced LP plus 3-tooth combs | 304 | 1 | Extra valid rows, exact separation at the final rational point |
| X2 | 127 | 5 | Every marked tour has a strictly cheaper tour within two edge deletions |
| X3 | 279 | 3 | Same finite coverage allowing up to three deletions |
| PROP | 18 | 0 | Degree-two and premature-cycle deductions to fixed point, from common-screen receipts |
| No proof | — | **8** | See failure breakdown |

**INFERENCE · Certificate scope.** JV/MAX3 reuse the pinned proposer and separately coded check from [0068](REFERENCES.md#skeinlab-pins). The tree checker checks actual tree ownership and root incidence, the minimum property by every unused edge's path-exchange inequality after contracting any forced non-root edge, and rational objective reweighting. The 1-tree bound is optimal over the named finite penalty pool, not an optimized Held–Karp value for all multipliers. HiGHS only proposes LP points. The checker requires exact primal feasibility, exact dual signs/domination and matching rational objective; it also checks each used comb directly against all eight-city tours. The 42,840 distinct valid three-tooth rows come from enumerating every oriented-handle representative and disjoint crossing tooth triple; five teeth are impossible on eight vertices. A rational primal that passes this full list, together with a dual on the used subset, settles the complete stated relaxation. X2/X3 enumerate the finite annotated tour neighborhoods; a candidate improving tour may keep the mark, but a globally optimal one cannot strictly improve. PROP does not use later rung proofs or guessed labels. [Primary methods](REFERENCES.md#primary-methods).

**SOURCE · Distinguishable misses, not one category.**

- **Incumbent bottleneck.** Sixteen hard-E rows have forced-tour OPT ≤ the actual incumbent. On such a row *even an exact solution of the forced tour problem* cannot certify by a strict lower bound. Eight of those rows are nonetheless proved by local exchange. The eight unproved are four at G03 and four at B00, all in the same bottleneck. Example G03, edge 01: U=48, OPT=46, forced OPT=48.
- **This relaxation versus a better incumbent.** One further row, I02 edge 37, has U=78, OPT=77, forced OPT=79. The exact forced SEC is **78**, so this specific bound would work with a tour of cost 77, not with U=78. One comb arm raises it to **79**, proving the only marginal comb exclusion. This is not intrinsic SEC weakness at the optimal incumbent.
- **Intrinsic relaxation limit.** On this panel no hard row with forced OPT above U had exact SEC ≤ OPT. That absence does not rule out a gap. The separate pinned 0038 sentinel faithfully replays **forced SEC 37½ < OPT 38 < forced-tour OPT 39**, with 720/720 strict 2-opt moves deleting its mark. Unlike a time cap, its feasible rational SEC point rules out *any* strictly sufficient dual of that relaxation, even against the optimal incumbent. The comb rung closes this sentinel at 39. It is a diagnostic only; it does not enter fitting, ranks or counts.
- **Scheduling versus a proof being unavailable.** At 12 tokens the all-fits schedule misses nine hard-E rows that have a checked proof somewhere in the ladder (seven development and two new family). All nine are on the three instances with a nonoptimal incumbent. In those nine cases it tried only SEC/tree/JV/PROP and spent the budget without calling its successful local or comb rung. That is a proof *choice* failure, not a missing mathematical certificate. Exact X2/X3 local-minimum witnesses, finite tree-pool misses and PROP fixed-point misses have their own codes; none is generalized into an impossibility theorem.

**SOURCE.** [RUNG-TAGS.tsv](RUNG-TAGS.tsv) binds every open edge to its first rung, all 8 outcomes and exact lower bounds; [REASON-COUNTS.json](REASON-COUNTS.json) defines codes and examples. The packed replay tapes contain the matching primal/dual vectors, star certificates, exchange witness indices and propagation trace. There were 894 already-comb-feasible starting points, 36 one-batch cases and one three-batch case; 0 caps.

## 3. Does an additional representation help choose a proof?

**SOURCE.** Each model estimates probability of a checked success *at each rung*. Rank by that probability divided by the frozen cost token. Attempt only affordable rungs, stop on checked proof or exhausted choices. All 611 actual protected candidates also participated and zero were removed. “Fixed” is the original declared order, not a strong optimized baseline. Development is two honest cross-family predictions (train I, test G; train G, test I); fit on I+G once for B. This is one deliberately small family-to-family comparison. The model and its scores never authorize deletion without the exact replayed proof.

| Cohort and budget | Cost only | LP only | Tie/graph | All cheap + LP | **Same + fits** | Fixed order | Attainable ceiling |
|---|---:|---:|---:|---:|---:|---:|---:|
| Development, 8 | 244 | 245 | 245 | 245 | **245** | 77 | 249 |
| Development, **12** | 244 | 245 | 245 | 245 | **245** | 82 | 252 |
| Development, 18 | 246 | 246 | 246 | 246 | **246** | 245 | 252 |
| Fresh B, 8 | 58 | 58 | 55 | 58 | **58** | 20 | 59 |
| Fresh B, **12** | 58 | 58 | 58 | 58 | **58** | 25 | 60 |
| Fresh B, 18 | 58 | 58 | 58 | 58 | **58** | 58 | 60 |

**SOURCE.** Denominators are 256/64 hard E for development/B; the theoretical ceiling is the number with some affordable rung on that edge, not 100%. Under the stipulated `(fit−control)/(1−control)` definition, gap to perfect is 11/256 on development and 6/64 on B; fit lift is 0 times headroom, with grouped paired count-rate intervals **[0,0]**. Zero interval means identical per-instance proof counts with some best controls here, not evidence of zero effects on populations. Neither comparison met the frozen positive gate. The all-fits arm spent **6,267** accounting tokens on all open development candidates versus 6,168 for union; on B it spent **2,692** versus 2,580. Same ceilings are opportunities, not identical utilization; no runtime speedup claim.

**SOURCE · What drove these choices.** Use the existing cost and tie/graph columns, legacy metric-tree and MDS residuals, the 11 polyhedral columns of [0070](REFERENCES.md#skeinlab-pins), and its 22 tropical/algebraic columns. 0070 passed before the freeze; 0071 was still open and is not included, even though it later sealed. The new B family is not the 0070 development corpus. On the primary budget within-graph joint permutation of the LP block in the fixed all-fit model drops selected proofs I **104→73**, G **141→136**, B **58→55**; permuting any of the other four blocks changes no counts at this budget. This is a fixed diagnostic of the fitted model, not a causal or broad importance claim. Across hard E, its first action was SEC on 277 and TREE on 43; the nine affordable misses were concentrated entirely in the three cases where this incumbent was not optimal.

**SOURCE · Costs and independence.** Primary median elapsed milliseconds per open-edge rung in fixed order: **0.0068, 0.0699, 2.344, 4.369, 6.364, 0.380, 1.101, 0.0367**. PROP is a shared graph operation, and X2/X3 include per-graph neighborhood scoring but not the fixed grid-independent tour-neighbor bookkeeping (0.305 s one time). COMB includes the forced SEC start; timings do not translate the accounting tokens into seconds. Median cost-only per-matrix feature times for cost, tie/graph, legacy fit and the combined 0070 emitter were 0.54, 0.78, 0.21 and 4.23 ms. Feature process takes only bound cost bytes, receives no oracle/optimization outcomes or forced solves, imports only the published unforced LP and cost-map emitter, and has no missing values here. [Feature schema](FEATURE-SCHEMA.json) · [Metrics](METRICS.json) · [Replay](REPLAY.md).

## 4. Recommendation

**INFERENCE.** The easy starting point was poor because it put several cheap but redundant actions before SEC; learning its correction does not distinguish extra fitting information from already-available LP or cost information. The exact panel does distinguish two separate causes: where the incumbent simply blocks any strict bound, and where a genuinely optimistic LP remains too low after improving the incumbent (the external diagnostic). No protected exclusions in this experiment come from supervised scores.

**PROPOSED.** Do not put these fit features into a default chooser on the present evidence. The next useful controlled test would enrich a new panel specifically for certified SEC optimism *and* failures of a standard incumbent heuristic, keep those cohorts separate, pay for feature and check time, and compare any chooser against inexpensive fixed next-step baselines such as SEC-first or an incumbent-improvement gate. Keep the 0038 fractional chamber and I02's lone panel comb as diagnostics, not as independent lucky hits. A genuine improvement would choose different exact proof families in fresh structurally distinct hard cases while outperforming the no-fit controls. This report is author evidence, not team review or an integration decision.
