# Verdict: rank reduction helped on four low-width banded cases; a general speedup at wider levels was not established

**SOURCE.** In band order, F+rank completed 16 of 96 cases versus 12 for F alone, with no completion losses. The four additions were `chords-w06-tied`, `chords-w06-wide` (actual maximum matching-endpoint t=8) and `staggered-w08-tied`, `staggered-w08-wide` (actual t=10). In min-degree order both completed eight, with no additions. Rank alone added no completions to raw in either order. Neither F nor F+rank completed at any nominal level w≥12. We therefore did not measure a high-width speed win or loss.

**SOURCE.** **The cap bound on natural supports, but only at small observed widths.** A finalized profile in a completed run reached 8/8 at t=8 (`chords-w06-tied`, B-FPR, close 0, stage 27). The largest verified-completion peak at t=10 was 11/16 (`thinned-w06-tied`, M-R, close 1, stage 26). Some fully replayed stages in *capped runs* reached 16/16 at t=10 (`chords-w06-tied`, M-FPR, close 0, stage 38). At t=12 the high was 21/32, or 65.625%, in a capped prefix (`staggered-w06-tied`, M-FPR, close 0, stage 35, ones mask 4095, twos mask 0). No finalized rank profile at t≥14 was observed, and none at t≥12 hit the frozen 75% near-cap definition. This does not test whether t≥14 can approach the cap.

## What the paired clock says

**SOURCE.** Only four weighted cases finished in all 12 arms, all at w=6 and actual maximum offered t=8: both weights of circle and the thinned band. They are two supports, not four independent topologies. For F+rank vs F, the strict win count was **2/4 in each order**.

| Order | Rank wins / misses / ties | Matched F+rank sum | Matched F sum | Median ratio |
|---|---:|---:|---:|---:|
| Band | 2 / 2 / 0 | 1,616,805,709 ns | 1,726,561,508 ns | 0.973 |
| Min-degree | 2 / 2 / 0 | 1,767,151,777 ns | 1,847,125,934 ns | 1.006 |

**SOURCE.** The separately labelled *pairwise-only* comparisons, which are selected on two arms rather than all twelve, were more favorable: B w6 **7/10** wins, summed 12,082,486,757 vs 15,628,743,179 ns; B w8 **2/2**, 2,791,770,721 vs 3,223,704,100 ns; M w6 **4/6**, 5,990,677,120 vs 7,255,501,952 ns; M w8 **2/2**, 3,914,363,713 vs 4,473,141,714 ns. None is a high-width result, and the matched sums do not override the win counts. The [full reduction](REDUCTION-RESULTS.md) and [comparison ledger](logs/public/comparisons.csv) give all pairs, incl. F+P±rank and order-inclusive sensitivity.

## Feasibility and evidence

**SOURCE.** Exactly **108** completed solver/checker runs agreed with the independent reference and **1,044** were verified candidate-capped prefixes (970 stage caps, 74 total caps). No wall or reference cap occurred. Every treatment schedule saw the same budgets; no capped row has an optimum. Replay checked **84,284** finalized stages and **120,071,620** offered candidates. The strong check made **zero** new drops in **38,407,117** post-c,p,k calls, including zero on thinned and staggered families; static parity also gave zero. F+P and F have equal completion counts and checked disposition totals, as do their rank twins. This refutes the predicted *incremental parity payoff in this panel*, not the [separating proof fixture](PROOFS.md).

**SOURCE.** The logged first disposition priority is capacity c → static parity p → connectivity k → strong parity D → duplicate/rank. Those counts are mutually exclusive **dispositions**, not how effective an individual rule would be in isolation. Bound transfer was off. No finalized rank profile exceeded its bound. Source checks, proofs, stronger-parity refusals and weakened-condition tests are bound in the delivery; all 96 reference costs were obtained independently of the boundary DP, with 48 checked additionally by subset DP.

**INFERENCE.** The result on unmodified supports is real but narrow: four additional bounded completions under the geometric order, and no convincing general timing win on the common cohort. A wider structural bag is not the same as reaching more degree-1 endpoints with many distinct matchings in one profile. To test high-t rank saturation, a subsequent panel needs a way to reach those states before the candidate budget, not merely a larger nominal band radius.

**SOURCE, ordering diagnostic.** The support-only B heuristic gave a smaller full scheduled bag than M on all 16 weighted relabelled cases. Across those cases, B completed eight arm-runs, M none. On the staggered family the corresponding totals are 16 and none. This is an ordering contrast in this census, not evidence of invariance to arbitrary relabelling. The [order audit](logs/order-audit.csv) separates actual structural width proxies from matching endpoint t.
