# Card 0070 · Nine families, three new structure kinds

**SEALED · SOURCE.** Added **33 edge statistics** to the pinned **1,000-column** SkeinLab catalogue. The **polyhedral** kind cleared the frozen development bar: mean per-graph AP **0.90551 → 0.91623**, lift **+0.01072**, **11.34%** of available headroom. All three kinds together also passed (**+0.01090**), with only **+0.00018** more AP than polyhedral alone. Neither tropical nor algebraic low rank passed. This is **development evidence**, not an independent validation or a safe-deletion rule.

## The reused bench

**SOURCE.** The actual 0025 public dev emitter and all 12 sealed library dependencies were reusable. Both regenerated original arrays matched the 0025 published SHA-256 **byte for byte**. The original 1,000-column baseline, deterministic seed, 15 families, costs, cheap-screen mask, and exact E/O/R labels were retained. [JOIN.json](JOIN.json) binds the 375,180 row identities and source discrepancies: the 6,360 development total includes **120 at n=16/18**, not only n=8–14. Those 120 supply runtime/replay evidence only. [0033](REFERENCES.md) was a follow-on rule/certificate check, not a replacement feature bench. No concealed 0025 pool, secret seed, or fitted model was opened or used. No external evaluation pool was scored.

**SOURCE.** On the main 6,240 graphs, 5,040 were assigned to training and 1,200 to the development comparison by the prior 0025 hash rule and salt. Ranking conditions on being open after the unchanged cheap screen. Among the fixed split, **2,576** training graphs (57,058 rows) and **607** comparison graphs (**13,660** rows) contain both hard-E and protected open edges. The omitted **593** comparison graphs have no hard-E positives, not a missing oracle; they remain in the sealed table. Graph-weighted prevalence on the scored comparison graphs is **0.329**. The fixed within-graph label-shuffle reference yielded **0.429**, well below the unshuffled baseline. No graph contributes to both fitting and comparison.

**SOURCE.** The same frozen equal-graph weighted ridge was used throughout, not 0025's original interaction model. Fit on the training fold only, with ridge 0.01, train means/scales and exact-value aliases removed old-first within each arm. Unavailable numeric features would be filled with the train mean without a learned availability flag; none of the new LP rows was missing. AP is computed with tie blocks per graph and then averaged. Intervals resample whole graphs within the given family/size strata with the fitted scores fixed; they are descriptive paired intervals, not simultaneous or population confidence statements. The +10% headroom bar meant **+0.00945** raw AP on this baseline, with positive paired lower endpoint also required.

## Marginal performance (same fixed development comparison)

**SOURCE.** Every “+” arm appends to the old 1,000. [METRICS.json](METRICS.json) records full precision. No post-score feature selection or retuning.

| Addition to old catalogue | Macro AP | Δ AP | Paired 95% band for Δ | Share of headroom | Frozen bar |
|---|---:|---:|---:|---:|---|
| Old 20 cheap controls (context only) | 0.86426 | -0.04126 | [-0.05270, -0.02925] | -43.7% | reference |
| Old 1,000 (baseline) | 0.90551 | +0.00000 | — | +0.0% | reference |
| P1 primal occupancy | 0.91268 | +0.00717 | [+0.00417, +0.01058] | +7.6% | no pass |
| P2 dual/reduced costs | 0.91052 | +0.00501 | [+0.00189, +0.00832] | +5.3% | no pass |
| P3 cut geometry | 0.90653 | +0.00102 | [-0.00070, +0.00284] | +1.1% | no pass |
| **Polyhedral kind** | 0.91623 | +0.01072 | [+0.00643, +0.01539] | +11.3% | **PASS** |
| T1 min-plus landmarks | 0.90471 | -0.00080 | [-0.00269, +0.00050] | -0.8% | no pass |
| T2 min-plus envelope | 0.90543 | -0.00008 | [-0.00061, +0.00042] | -0.1% | no pass |
| T3 tropical minors | 0.90487 | -0.00064 | [-0.00205, +0.00090] | -0.7% | no pass |
| Tropical kind | 0.90432 | -0.00120 | [-0.00362, +0.00082] | -1.3% | no pass |
| A1 ordinary SVD | 0.90536 | -0.00015 | [-0.00046, +0.00012] | -0.2% | no pass |
| A2 potential-residual SVD | 0.90487 | -0.00064 | [-0.00148, -0.00003] | -0.7% | no pass |
| A3 nonnegative factors | 0.90534 | -0.00017 | [-0.00069, +0.00022] | -0.2% | no pass |
| Algebraic kind | 0.90447 | -0.00104 | [-0.00290, +0.00017] | -1.1% | no pass |
| **All three new kinds** | 0.91641 | +0.01090 | [+0.00609, +0.01573] | +11.5% | **PASS** |
| All, with near-existing names removed | 0.91641 | +0.01090 | [+0.00609, +0.01573] | +11.5% | **PASS** |

**INFERENCE.** P1 and P2 have positive paired lower endpoints but neither clears the lift bar alone. P3's standalone estimate does not distinguish it from zero. The jointly appended kind passed, but the arms do not establish an interaction, a necessity claim for P3, or causality. The two non-polyhedral kinds were each slightly below baseline; the all-kinds minus polyhedral point difference is small and no extra paired contrast was frozen. They are not reasons to promote those families. These outcomes concern this development split, baseline, and estimator, not the whole kinds of mathematics.

## Cost, redundancy and admission

**SOURCE.** [METHOD.md](METHOD.md) defines the nine families, each with its runtime work, mathematical object and leakage boundary. P1/P2/P3 are separate views of **one** shared ordinary subtour relaxation: primal coordinates, dual coordinates, and crossing-cut profile. T1/T2 are two constructions of min-plus approximations; T3 tests small nonsingular minors exactly. A1/A2 use ordinary low-rank objectives on different matrices, and A3 uses fixed-iteration nonnegative factors. Approximate geometry stays outside exact project modules.

**SOURCE.** Timings below are elapsed milliseconds within a graph worker, over all 6,360; parallel wall time and per-cap regimes differ. LP solve includes all-cut numerical feasibility checking and is paid once. [FEATURE-COSTS.csv](FEATURE-COSTS.csv) includes all six sizes and sums. All new LP calls completed under the freeze; the slowest case used nine rounds. The old readback took about seven minutes; the added slab took about 35 seconds with two workers on this run. They overlapped and these clocks are not isolated speed measurements.

| Family cost | Median ms | p95 ms |
|---|---:|---:|
| P1 primal occupancy | 0.014 | 0.030 |
| P2 dual/reduced costs | 0.010 | 0.017 |
| P3 cut geometry | 0.504 | 3.574 |
| Shared polyhedral solve | 4.060 | 9.944 |
| T1 min-plus landmarks | 0.058 | 0.141 |
| T2 min-plus envelope | 0.102 | 0.221 |
| T3 tropical minors | 0.955 | 1.649 |
| A1 ordinary SVD | 0.119 | 0.234 |
| A2 potential-residual SVD | 0.084 | 0.187 |
| A3 nonnegative factors | 0.970 | 1.340 |
| One complete added layer | 7.474 | 16.871 |

**SOURCE.** Weighted train-only redundancy: 60 old constant/resolution-floor columns and 236 old exact aliases left **704** baseline columns in the fitted alphabet. No new field was constant or an exact alias of an old field. Of the new fields, one pair reported bytewise-equal values on the scored training rows, `w5_70__poly__cut__near_share` and `w5_70__poly__cut__tight_share`. No valid train correlation from any new to any old column reached 0.98 in absolute value; the largest was **0.9611**, `w5_70__trop__minor__max_assignment_gap` with `c17__base__node_sd_max`. At the correlation cut the two new multicolumn components are the primal mass/complement and the two cut shares. That is why the all/prune sensitivity has exactly the same scores. The entire nearest-old ledger and the clusters touching a new column are published in [REDUNDANCY.csv](REDUNDANCY.csv) and [REDUNDANCY-CLUSTERS.json](REDUNDANCY-CLUSTERS.json); the complete train correlation component ledger is in the sealed dev layer. This is a coarse train association check, not evidence of independence from the old view.

**SOURCE.** All nine new families received only cost matrices in a separate process; the emitter's imports and interface passed the source guard and malformed/label-bearing input refusals. The old replay is the pinned producer: it emits its feature block *before* the same worker computes the original labels; the evaluator now joins only finished artifacts. All 375,180 truth/cheap rows were reconciled to their replay receipt and byte-matched old target; the first n=8 matrix in each of the 15 families got a distinct exhaustive truth replay. A fresh one-process replay reproduced 90 new slabs across all size-family groups and checked 15 n=8 LP objectives against an all-cuts solve. Independent AP replay checked **9,712 graph×arm** values from the raw score tape. Numerical LP statistics do not independently verify an exact bound, and neither feature ranking nor its consistency authorizes edge deletion.

## Handoff

**SOURCE.** [SCHEMA.json](SCHEMA.json) and [TABLE-MANIFEST.json](TABLE-MANIFEST.json) seal **375,180 × 1,033** as unchanged original columns plus a separate keyed 33-column layer. [REPLAY.md](REPLAY.md) materializes the public sources without touching a live checkout. The private archive contains the new slab, exact development truth/cheap mask, cost matrices, case/edge alignment, fits/evaluation tapes, timing and model digests. The already byte-reproducible 1.5 GB legacy layer is supplied by the documented replay, not embedded as a second copy. Neither closure decisions nor predictions are written to main, claims, or existing checker paths. Independent SkeinRev review remains separate.

**PROPOSED.** Prioritize the polyhedral block in later rule-search proposals, starting with joint primal and reduced-cost configurations whose chosen exact certificate can be verified independently. Compare using the same development W0 joins but reserve a genuinely untouched family for any claim of transfer. A useful next result is not a larger AP alone: it is a fixed pattern that captures exact, previously open exclusions with a proof and fails visibly when the proof premise is absent. Keep the non-polyhedral columns available as exploratory inputs, not promoted rules.
