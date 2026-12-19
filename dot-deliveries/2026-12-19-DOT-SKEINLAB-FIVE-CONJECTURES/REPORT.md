# Card 0076 · Five frozen conjectures

**SEALED author evidence. Three refuted, one unproved, one outside the adversarial width.** R01, R05 and R07 each mark an **optional** edge in a positive strict integer metric. R02 did not misfire in 13,312 targeted proposals and 3,072 separate structured tie cases; its implication is unproved. R08 cannot fire at any (n≤10). It is sound *conditional on firing* at (n=11) by the existing compatibility-path lemma, but the count proof stops at (n=12). None of this authorizes a new deletion rule.

## 1. One verdict per rule

**SOURCE.** Atom labels and thresholds are unchanged from the [0072 frozen rule book](FROZEN-RULES.json). `with / without` means the exact minimum over tours with / without the marked edge. Equal values make the edge optional; indefinite, numerical-only or merely legal local paths never prove exclusion.

| Rule | Unchanged conjunction | Verdict | Exact outcome / lock disposition |
|---|---|---|---|
| **R01** | `exchange_incompatible ≥ 1`; `trop_twohop_ord__best2_any ≥ 3339`; `poly_price_ord__best2_any ≤ 1455` | **REFUTED** | (n=10), edge (1,8); (701/701), observed **16, 3537, 0**. Strict triangle defect −1. Remove from theorem queue; do not delete. |
| **R02** | `nn_min ≤ 10`; `exchange_jv_margin_ord ≥ 3960` | **OPEN after bounded attack** | Largest protected ordinal **3909**, attained at (n=10). Signed JV covered all 12 archived positives replayed, but no universal implication was proved. Do not delete from this rank alone. |
| **R05** | `exchange_worstorient_ord ≥ 3339`; `gauge_ord__best2_all ≤ 2582` | **REFUTED** | (n=10), edge (5,8); (3592/3592), observed **3444, 2327**. Strict triangle defect −1. Remove from theorem queue; do not delete. |
| **R07** | `nn_max ≥ 6`; `exchange_jv_margin_ord ≥ 3259` | **REFUTED** | (n=10), edge (3,9); (1062/1062), observed **7, 3351**. Strict triangle defect −1. Remove from theorem queue; do not delete. |
| **R08** | `gauge_abs_ord ≤ 252`; `exchange_incompatible ≥ 35` | **VACUOUS at (n≤10); conditional theorem at (n=11); open at (n≥12)** | No empirical survival claim from tiny runs. Through (n=11) the count argument alone proves the existing compatibility test would close it. At (n=14) the 12 archive firings have no compatible spanning path but do not establish universal containment. |

**SOURCE.** [WITNESSES.json](WITNESSES.json) gives complete cost vectors (lexicographic unordered edges), both optimal tours, atom values, and exact tie multiplicities. R01 has 1 marked and 1 avoiding optimum, R05 has 2 and 4, R07 has 1 and 1. Their true signed JV margins are **−3, −16, −1**, respectively. The main run checked each against **181,440 literal unoriented tours**, a marking-penalty subset DP, and a separately implemented edge-seen subset DP. The stand-alone standard-library [replay](postimage/replay76.py.txt) independently derives every required atom and both exact minima from the frozen rule book and integers, without the hill, projections, fitting, or LP machinery. It accepted all three witnesses, rejected five corruptions of each, and reproduced original seeds and equal-visible-star pairs ([transcript](INDEPENDENT-REPLAY.json)).

## 2. The adversarial search and visibility controls

**SOURCE.** The pre-run [freeze](FREEZE.md), UTC clock and SHA-256 preceded the deterministic 52-seed [roster](ROSTER.json) and log. Inputs were the original 0054 protected case (marked (0,6) required, (37/42)), edited 0060 case (same mark required, (47/52)), the exact 0072 tiny and comparison R04 optional counterexamples, and low-vertex induced n=8/10 seeds from full R03 n=14 and R06 n=12 counterexamples. The latter originals were read and their earlier conditional values checked, not added to the new adversarial bounds. The roster includes 12 synthetic cases (small integer alphabet, rounded Manhattan, planted cycle, overlapping matching bands), and up to eight eligible distinct prior true-excluded cases per rule from the unchanged public 0072 comparison order, with archived bytes hash-checked. A re-tied starting point was validated for each **104** seed/label pairs. Translating all costs uniformly preserves every comparison; a potential p on one vertex preserves every exact label because every tour pays 2p.

**SOURCE.** Each uncapped arm offered 128 proposals versus 24 per start in 0072's hill. A found counterexample ended its rule as frozen. Results are finite falsification, not independent replications, no-effect estimation, or a held-out check.

| Rule | Arms entered | Proposals attempted | Accepted states checked by independent DP | Stop |
|---|---:|---:|---:|---|
| R01 | 1 | 94 | 42 | exact first protected firing |
| R02 | 104 | 13,312 | 9,659 | 104 arm caps; no outer wall cap |
| R05 | 9 | 1,047 | 689 | 8 arm caps; exact first protected firing |
| R07 | 1 | 6 | 5 | exact first protected firing |
| R08 | 0 | 0 | 0 | arithmetic width obstruction, not empirical pass |

**SOURCE.** R02 reached ordinals 3510, 3792, 3909 in the (n=6,8,10) hill respectively; both optional and required arms exhausted. In a [separately frozen](TIE-SUPPLEMENT-FREEZE.md) post-primary control, **3,072** extreme marked tied cases from rank-one product costs at (n=9,10) did not fire; best ordinal **2925** had signed (J=0) and costs (333/333). These are additional probes, not a retuned primary. No new graph above n=10 was used as an adversary. Full exit details, best per-arm scores and eligible/no-op/invalid counters are in [ADVERSARY.json](ADVERSARY.json).

**SOURCE / INFERENCE (visibility).** Four paired completions based on 0054, edited 0060, and both R04 controls preserve *all* entries in the marked endpoints' two stars and preserve strict positive metric legality. For each pair the negative-hidden completion is required and the positive-hidden completion excluded. Their exact conditional costs appear in [ADVERSARY.json](ADVERSARY.json). For (e=ab), a marked tour has (n-3) hidden edges; an avoiding tour has (n-4). If (M) is greater than the sum of absolute visible costs, the hidden shift decides the comparison; use a common off-diagonal (4M) shift to make both metrics strict. This replays [0064's boundary][r64], not a proof against scoring functions inspecting the whole matrix. Cross-edge ordinals, gauge residuals and compatibility can distinguish same-two-star completions. Third-star JV/MAX3 can legitimately use more information, but still need strict and fully covered gains. [References](REFERENCES.md) distinguish these claims from published strict 2-opt and prior prototype evidence.

**INFERENCE (other width gates).** R07 cannot fire below n=8 because the strictly cheaper neighbor count is at most n−2. R01 and R05 have no trivial partner-cap obstruction at n≥4 (there is at least one disjoint partner); that is not an attainment claim at every width.

## 3. What reduces to a known certificate, and what remains

### R02: direct check works; an ordinal is not a signed margin

**INFERENCE.** For mark \(e=ab\), write
$$
J(e)=\max_{r\notin\{a,b\}}\min_{x\notin\{a,b,r\}}
 [c(ab)+c(rx)-\max(c(ar)+c(bx),c(ax)+c(br))].
$$
The known covered JV test asks (J(e)>0) ([0068][r68], [J2](REFERENCES.md)). If (J(e)=0) and an optimum uses (e), pick a maximizing witness (r). That tour must contain some (rx) disjoint from (e); one reconnection is legal and no dearer. It yields an avoiding optimum, so a **required** R02 refutation must have (J(e)<0), whereas **optional** can have zero. An ordinal does not certify the sign. For (n≤12) the neighbor atom is tautological since it counts at most (n-2). At (n=4) the only partner is the opposite edge; each signed (J) value occurs in at least a pair, so the maximum ordinal is 3276 and R02 is vacuous there. For n=5 through (8), a firing needs a unique maximum; for (n=9,10), at most one other edge can tie or exceed the mark. The primary closest mark has (42/44) strict-lower positions; the threshold needs (43/44).

**SOURCE.** The [12 old R02 positives](ARCHIVAL-R02.json) at (n=8,10,12,14) all passed **signed JV** and exact rational forced-subtour LP replay against a checked feasible incumbent. The **6** (n≤10) rows also passed the pinned three-star MAX3 validator (the other six signed MAX3 values are above that validator's width; diagnostic only). This explains that sample with an existing certificate; it is not evidence that the high ordinal logically implies signed JV.

**PROPOSED (exact open obligation).** Either prove that all R02 firings have (J>0), a sufficient but stronger signed implication, or prove exclusion independently for its (J≤0) slice. A sharp next finite test is a prespecified (n=10) replay from `R02-canonical-29019`’s optional arm, then vary one nonendpoint weight at a time under exact re-tying and look for the one additional lower signed margin, separating (J=0) and (J<0). Freeze the candidate weights or exact comparison breakpoints first. If a firing has (J≤0), determine its label independently; even if excluded it refutes only the signed implication and must pass a second certificate to be deleted. If it is optional or required, it refutes R02 itself. Another useful boundary test is (n=5), first arithmetically possible and not reached by this targeted primary or structured panel.

### R08: a rigorous score-width limit and a partial reduction

**INFERENCE.** For (e=ab), let (G_e) be the graph on its (n-2) nonendpoints with precisely the disjoint partner edges not strictly incompatible with (e). The two-edge test eliminates a pair only when **both** possible swaps are strictly cheaper; equality leaves the pair compatible ([J1, Lemma 1](REFERENCES.md)). Removing (a,b) from an optimal cycle containing (e) leaves a spanning path in (G_e) with (n-3) edges. Thus every protected edge has
$$
I(e)\le\binom{n-2}{2}-(n-3)=\binom{n-3}{2}.
$$
At (n≤10), even the raw partner count is at most 28, below 35. At (n=11), raw capacity is 36 but protection allows **28**: a firing leaves at most **one** compatible edge where a path needs **eight**. This is an exact reduction to existing [0013 C/D][r13] (indeed an immediate edge-count precheck) and does not need the gauge atom. It does not establish an actual firing at that size or benchmark its frequency. At (n=12), raw capacity is 45 and a protected mark can have up to 36 incompatible partners by this argument. A firing leaves at most 10 compatible edges, a spanning path needs only 9, and edge count is no longer sufficient.

**SOURCE.** The [12 archived R08 positives](ARCHIVAL-R08.json) are all **original n=14**. All 12 checked exact forced-subtour lower bounds strictly above feasible incumbents, **none** passed signed JV, and all MAX3 signed diagnostics were nonpositive. All 12 compatible graphs had no spanning path in the separately replayed Boolean D recurrence. This is empirical overlap with an existing proof class, **diagnostic above** 0013's n≤12 executable checker limit; it does not extend that checker or convert the 12 rows into a general R08 theorem. At n≤11 the reduction is mathematical, not inferred from those rows.

**PROPOSED (exact open obligation).** At the first open width, n=12, test whether R08 can fire when its compatible graph has a spanning path. The first structured case is exactly a 10-vertex path plus zero or one compatible chord (strict signs on the remaining partners), with the two endpoint stars and gauge ordinal bound computed exactly. Match the path and degree counts, keep all 2-opt equality cases, and first check mark-conditional versus avoiding optimum. A protected firing ends the conjecture; an excluded firing with a compatible path rules out implication to D but not exclusion. No such n=12 adversary was generated here. If all candidate families are infeasible, an exact inequality proof coupling the low gauge rank with incompatibility, not new evidence about observed fit quality, would be needed to generalize.

**PROPOSED · Integration.** Retire the three refuted conjunctions from theorem search, keep the remaining raw scores at most as proof-attempt priorities, and prefer signed JV, exact compatibility-domain checking or a strict forced-bound certificate at the point of deletion. Do not land code, re-open held-out data, or change any rules on this evidence alone.

[r13]: https://github.com/Gregory-Cross/SkeinLab/blob/2f37d08607f0de8b8e63d7d0fac475b9612f90db/dot-deliveries/2026-12-19-DOT-SKEINLAB-WIDER-EXCHANGE/LEMMAS.md
[r64]: https://github.com/Gregory-Cross/SkeinLab/blob/489bf0ac0605cd0fd0f59951c881441c277c6de7/dot-deliveries/2026-12-19-DOT-SKEINLAB-INVARIANT-OBSTRUCTION/REPORT.md
[r68]: https://github.com/Gregory-Cross/SkeinLab/blob/8c1880fc2d771b98f40e579aba27e17b5fdcca0d/dot-deliveries/2026-12-19-DOT-SKEINLAB-SAFE-LOCAL-RULE/REPORT.md
