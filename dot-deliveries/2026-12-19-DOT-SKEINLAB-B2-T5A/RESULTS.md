# T5A | Polyhedral, tropical, algebraic and proximity features

**SOURCE — COMPLETE under the frozen budgets.** Forty label-blind advisory columns on all 6,360 development graphs (375,180 edge rows; the LP family explicitly had missing rows). The strongest marginal separation is subtour-cut tightness. The best rule-eligible new score is the beta=3/2 open-lune margin. Eight signed scores exceed the frozen descriptive novelty bar, and no T5A statistic on its own certifies an exclusion.

**SOURCE.** The original immutable development feature, target and cost bytes matched the pinned 0025 digests in T0. The complete census is 1,560 graphs each at n=8,10,12,14 and 60 each at n=16,18. All 20 rule-eligible columns passed edgewise equality under a deterministic relabelling and 7× rescaling for every graph. Fourteen unit/integration controls passed, including explicit small false-rule cases and independent cut enumeration. The T5A tape was delivered to T2; T2 reports the actual joint expanded search separately.

**INFERENCE.** LP scores are strong because this small panel is often close to the continuous relaxation: the LP value is within 10⁻⁵ of the exact optimum in 5,914 of the 6,156 available cases. The same LP primal nonetheless reports zero on 11,465 O/R edges. Thus it is a useful fit, not a label or proof. All LP outputs remain out of the exact atom alphabet. The cutoff for n=18 was declared before the run; no solver wall/round cap fired. A high AP correlation alone does not justify adding a near-optimum computational proxy to a proof path.

**INFERENCE.** The frozen redundancy test understates overlap between different proximity formulations: k-NN's best feature is nearly identical to a legacy rank (|r| .998413) and the new lune margins are all close to legacy ultrametric residuals (not above .98). Still, the five lune scores crossing the descriptive bar merit one joint search that explicitly checks incremental benefit and counterexamples. This is development marginal attribution, not evidence of incremental performance or theorem novelty. The strongest tropical residual lost to plain cost in both strata. The best overall NMF feature came in narrowly below the .01 headroom bar (+.009949, 1,613 wins vs 1,608 losses); that is not a qualitative win. In the nonmetric stratum NMF and SVD means lift while still losing more cases than they win.

**PROPOSED.** Prioritize verified cut tightness only as a proposal ordering, and beta/Gabriel/RNG signed margins as testable hypothesis inputs; retain the stronger incumbent/inequality checks as the only gate. Demand an integer inequality or certificate witness before promoting any discovered rule. The existing SVD/NMF and global tropical rank summaries are low priority; keep exact min-plus witnesses in T4's boundary problem, not as a presumed best generic cost predictor.

Each table maximum is descriptive, selected across both fixed score directions and displayed on matched rows. Compare each AP only with its paired cost baseline. Median timings include missing cases and are per graph, not summed elapsed wall time.

**SOURCE.** 6360 development cases; metric 4896 , LP status {'OK': 6156, 'CUTSPACE_CAP': 60, 'AMBIGUOUS_COLOUR': 144} , rational witness 95 / 100 requested cases; median per-case milliseconds {'emit_ns': 4.726051, 'polyhedral_ns': 3.280854, 'proximity_ns': 0.1488635, 'tropical_ns': 0.12606, 'algebraic_ns': 0.9119415, 'tropical_pivot_ns': 0.094562, 'tropical_witness_ns': 0.0279415, 'svd_ns': 0.0951425, 'nmf_ns': 0.801701, 'lune_ns': 0.094437, 'knn_ns': 0.025058, 'triangle_ns': 0.01382} .
**SOURCE.** Post-score only: LP objective agrees approximately with the exact optimum on 5914 / 6156 available cases; integral-primal cases 5849 ; positive-on-E edges 1065 ; zero-on-protected edges 11465 .

### all
| Family | Descriptive best feature/sign | AP / cost | Raw / headroom lift | W/T/L | Paired cases | nearest legacy abs(r) |
|---|---|---|---|---|---:|---|
| subtour_lp | b2a_lp_cut_tight_fraction + | 0.827069 / 0.528607 | +0.298461 / +0.633148 | 2732/27/347 | 3106 | 0.825896 (c17__base__n) |
| tropical_pivot | b2a_trop_path_r2_signed - | 0.406583 / 0.530342 | -0.123759 / -0.263509 | 796/32/2439 | 3267 | 0.403081 (control__degree_rc) |
| tropical_rank_witness | b2a_trop_disjoint_lb + | 0.322424 / 0.530342 | -0.207919 / -0.442703 | 151/84/3032 | 3267 | 0.409249 (c18__hyperdelta__nonzero_fraction12) |
| spectral_svd | b2a_svd_r2_signed + | 0.525268 / 0.530342 | -0.005074 / -0.010804 | 1533/39/1695 | 3267 | 0.665295 (c17__mds__d1_rank_shift_min) |
| nonnegative_factor | b2a_nmf_r2_signed + | 0.535015 / 0.530342 | +0.004673 / +0.009949 | 1613/46/1608 | 3267 | 0.582210 (c18__additive_tree__nj_fista_res) |
| lune_proximity | b2a_beta15_margin + | 0.605542 / 0.530342 | +0.075200 / +0.160116 | 2345/82/840 | 3267 | 0.897890 (c18__ultrametric__single_link_absres) |
| mutual_knn | b2a_endpoint_depth + | 0.549751 / 0.530342 | +0.019409 / +0.041325 | 1693/197/1377 | 3267 | 0.998413 (c17__base__knn_rank_min) |
| triangle_diagnostic | b2a_triangle_witness_fraction + | 0.347063 / 0.530342 | -0.183279 / -0.390239 | 454/86/2727 | 3267 | 0.693757 (whole__triangle_rate) |

### metric
| Family | Descriptive best feature/sign | AP / cost | Raw / headroom lift | W/T/L | Paired cases | nearest legacy abs(r) |
|---|---|---|---|---|---:|---|
| subtour_lp | b2a_lp_cut_tight_fraction + | 0.823654 / 0.539858 | +0.283795 / +0.616756 | 1859/22/256 | 2137 | 0.825896 (c17__base__n) |
| tropical_pivot | b2a_trop_path_r2_signed - | 0.384573 / 0.541265 | -0.156692 / -0.341574 | 399/21/1864 | 2284 | 0.403081 (control__degree_rc) |
| tropical_rank_witness | b2a_trop_disjoint_lb + | 0.305919 / 0.541265 | -0.235346 / -0.513034 | 30/19/2235 | 2284 | 0.409249 (c18__hyperdelta__nonzero_fraction12) |
| spectral_svd | b2a_svd_r2_signed + | 0.530279 / 0.541265 | -0.010986 / -0.023949 | 1103/26/1155 | 2284 | 0.665295 (c17__mds__d1_rank_shift_min) |
| nonnegative_factor | b2a_nmf_r2_signed + | 0.538415 / 0.541265 | -0.002850 / -0.006213 | 1156/27/1101 | 2284 | 0.582210 (c18__additive_tree__nj_fista_res) |
| lune_proximity | b2a_gabriel_margin + | 0.632536 / 0.541265 | +0.091271 / +0.198963 | 1768/48/468 | 2284 | 0.837447 (c18__ultrametric__single_link_absres) |
| mutual_knn | b2a_endpoint_depth + | 0.562726 / 0.541265 | +0.021461 / +0.046783 | 1256/68/960 | 2284 | 0.998413 (c17__base__knn_rank_min) |
| triangle_diagnostic | b2a_metric_status + | 0.305919 / 0.541265 | -0.235346 / -0.513034 | 30/19/2235 | 2284 | 1.000000 (c18__hyperdelta__metric_triangle_check) |

### nonmetric
| Family | Descriptive best feature/sign | AP / cost | Raw / headroom lift | W/T/L | Paired cases | nearest legacy abs(r) |
|---|---|---|---|---|---:|---|
| subtour_lp | b2a_lp_cut_tight_fraction + | 0.834600 / 0.503795 | +0.330805 / +0.666670 | 873/5/91 | 969 | 0.825896 (c17__base__n) |
| tropical_pivot | b2a_trop_path_r2_signed - | 0.457724 / 0.504963 | -0.047239 / -0.095424 | 397/11/575 | 983 | 0.403081 (control__degree_rc) |
| tropical_rank_witness | b2a_trop_disjoint_lb + | 0.360772 / 0.504963 | -0.144190 / -0.291272 | 121/65/797 | 983 | 0.409249 (c18__hyperdelta__nonzero_fraction12) |
| spectral_svd | b2a_svd_r2_signed + | 0.513625 / 0.504963 | +0.008663 / +0.017499 | 430/13/540 | 983 | 0.665295 (c17__mds__d1_rank_shift_min) |
| nonnegative_factor | b2a_nmf_r2_signed + | 0.527115 / 0.504963 | +0.022152 / +0.044748 | 457/19/507 | 983 | 0.582210 (c18__additive_tree__nj_fista_res) |
| lune_proximity | b2a_beta15_margin + | 0.544461 / 0.504963 | +0.039499 / +0.079789 | 533/27/423 | 983 | 0.897890 (c18__ultrametric__single_link_absres) |
| mutual_knn | b2a_mutual_depth + | 0.523824 / 0.504963 | +0.018861 / +0.038100 | 509/126/348 | 983 | 0.999155 (c17__base__knn_rank_max) |
| triangle_diagnostic | b2a_triangle_witness_fraction + | 0.442662 / 0.504963 | -0.062300 / -0.125850 | 424/67/492 | 983 | 0.693757 (whole__triangle_rate) |

**SOURCE.** Frozen development display gate (AP headroom >=.01 plus max |r|<.98): 8 sign-specific scores.
- b2a_lp_cut_tight_fraction +: +0.633148 headroom, max |r| 0.825896 (c17__base__n), 2732/27/347 W/T/L.
- b2a_lp_x -: +0.489174 headroom, max |r| 0.929337 (control__subtour_x), 2460/26/620 W/T/L.
- b2a_beta15_margin +: +0.160116 headroom, max |r| 0.897890 (c18__ultrametric__single_link_absres), 2345/82/840 W/T/L.
- b2a_gabriel_margin +: +0.159542 headroom, max |r| 0.837447 (c18__ultrametric__single_link_absres), 2291/75/901 W/T/L.
- b2a_rng_margin +: +0.140494 headroom, max |r| 0.885230 (c18__ultrametric__single_link_absres), 2195/85/987 W/T/L.
- b2a_lp_lower_rc +: +0.048658 headroom, max |r| 0.819047 (c18__ultrametric__single_link_absres), 1591/65/1450 W/T/L.
- b2a_rng_fraction +: +0.031715 headroom, max |r| 0.944817 (c17__base__knn_rank_min), 1771/125/1371 W/T/L.
- b2a_beta15_fraction +: +0.021741 headroom, max |r| 0.921416 (c17__base__knn_rank_min), 1714/119/1434 W/T/L.
