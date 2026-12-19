# Statistical comparison: unseen instance groups

# Card 0018 statistical protocol and implementation

**SOURCE (stats18.py): labels and selection.** Exclusion is 1 for checker-certified excluded edges and 0 for edges in the one Concorde optimum; unproved non-tour edges are never assigned a supervised exclusion label. Difficulty is 1 for open at the cheap stage, 0 for closed. The model has no incumbent cost, optimal-tour flag, gap to optimality, certificate receipt or cheap-stage verdict among its inputs. Higher inexact inclusion score is 1 minus the selected model's estimated probability of exclusion **conditional on being labelled**; it is only an order, not an estimate of optimal-tour membership among unknown edges. Never let this model delete an edge with proof authority.

**SOURCE: inputs and memory.** A label-blind external uniform sample of at most 3,072 rows per matrix is used for learning and reported rankings. The exact full-edge census is separate. Compressed NPZ X is temporarily memory mapped by extracting X.npy in scratch. Retain a maximum of 128 rows per response class per matrix in model training, drawn by stable gate-independent SHA-256 ranks over the edge endpoints; opposite strata may have different sampling rates, corrected by inverse inclusion weights and equal total weight per instance. Every eligible row in the external sample is scored at validation and final evaluation. Greedy model selection uses an additional deterministic weighted capped sample of the internal validation rows, only for its forward-path search.

**SOURCE: splits.** Within each (family,n), SHA-256 rank selects max(1,floor(m/5)) whole development instances for validation where m>1, and none where m=1. Identifiers cannot be shared with the seed-committed evaluation pool. Center/scale learned on training only: median/IQR, use standard deviation if IQR is nearly zero, otherwise fallback 1, clip scaled main values to +/-8. Score AP uses same treatment of tied scores across all arms; candidate selection tie rule is fewer columns, then name. Refit the selected development arm definitions on all development data, then freeze before the separate evaluation pool. No second tuning after unveiling.

**SOURCE: arms.** Controls-only and full-catalogue versions of L2 logistic (Liblinear C=.04, 80 max iterations, 1e-4 tolerance), depth-three histogram boosted trees (80 steps, up to 7 leaves, min leaf 20, bins 63, learning rate .075, L2 1, fixed seed 1803), and hierarchical elastic net. Group lasso is one separate full-catalogue arm with exact proximal blocks defined by feature-name prefix before the first double underscore. Its proximal group threshold is .003 sqrt(block dimension), plus globally shared .003 ridge, with no group penalty on control block. Forward selection starts with all controls and considers every fit block not yet chosen, at most three strict improvements in validation AP of its fixed ridge model. Every attempted arm is logged.

**SOURCE: explicit hierarchy.** Main-effect weighted logistic uses elastic-net penalties L1 .004 and ridge .003. From at most 16 largest nonzero main coefficients, order candidate pairs by largest absolute parent product, then names; retain at most 64 terms. Product columns are clipped +/-8. Independently fit interaction-only coefficients with L1 .003 and ridge .004 using the complete *locked* main fit as a logistic offset. Therefore every entered interaction has two nonzero parent effects in the scoring model without needing to infer parent inclusion from tolerance after a joint solver. This is a nested fixed-parent elastic-net construction, not unrestricted joint hierarchical-lasso optimum. Proximal optimization uses backtracking, fixed 180-iteration cap and observed tolerances in logs.

**SOURCE: performance measure.** Instance-equal AP is primary. Pooled edge AP, per-instance ceil(10% of eligible rows) selection, expected fractional score ties, aggregate and macro precision/recall, scores by n/family/cell. For the frozen best fit-bearing and controls-only arm comparison on each target, pair the same groups and stratify whole-instance bootstrap by family and n (199 replicates, seed 1818). Validation numbers are exploratory; singleton strata contribute no within-cell variance. Prespecified signal: instance-equal AP increment at least +.01 and paired percentile 95% lower bound >0 on the concealed pool. This is a screening threshold, not a publication-level multiple-comparisons claim. All family combinations and all target results remain visible. Shuffled-label controls preserve within-instance prevalence, so graph-level effects can remain predictive. An intentionally leaked true label produces AP 1 where a positive class exists. Neither negative control feeds an official fit.


## Primary results

| Target | Fit arm chosen on development | Control arm | Held-out fit AP | Control AP | Δ AP paired 95% percentile interval | Pass gate |
|---|---|---|---:|---:|---|---|
| exclusion | full_boost | controls_boost | 1.00000 | 1.00000 | +0.00000 [-0.00000, +0.00000] | no |
| proof_difficulty | full_boost | controls_boost | 0.93445 | 0.93592 | -0.00147 [-0.01274, +0.00923] | no |

**SOURCE.** Held-out sample: 39 instances and 101,338 edges before known-label restriction.
**SOURCE.** Selected arms were chosen only on the development split and refit on development before the concealed evaluation; unselected arms below are descriptive. Stratified 199-resample bootstrap has only two graphs per cell, so it is not a claim of robustness across families or new proof information.

### exclusion

| Model arm | Sampled eligible edges | Target-positive | Instance-weighted AP | Pooled AP | Top-10% precision / recall |
|---|---:|---:|---:|---:|---:|
| controls_boost | 96,128 | 94,296 | 1.00000 | 1.00000 | 1.0000 / 0.1021 |
| controls_hier | 96,128 | 94,296 | 0.99994 | 0.99996 | 1.0000 / 0.1021 |
| controls_ridge | 96,128 | 94,296 | 0.99988 | 0.99992 | 1.0000 / 0.1021 |
| family_group_lasso | 96,128 | 94,296 | 0.99998 | 0.99998 | 1.0000 / 0.1021 |
| forward_ridge | 96,128 | 94,296 | 0.99991 | 0.99995 | 1.0000 / 0.1021 |
| full_boost | 96,128 | 94,296 | 1.00000 | 1.00000 | 1.0000 / 0.1021 |
| full_hier | 96,128 | 94,296 | 0.99983 | 0.99989 | 0.9999 / 0.1021 |
| full_ridge | 96,128 | 94,296 | 0.99997 | 0.99998 | 1.0000 / 0.1021 |

| Group | Sampled eligible edges | Selected fit AP | Selected control AP |
|---|---:|---:|---:|
| 100 | 29,111 | 1.00000 | 1.00000 |
| 150 | 29,018 | 1.00000 | 1.00000 |
| 200 | 26,317 | 1.00000 | 1.00000 |
| 50 | 11,682 | 0.99999 | 0.99999 |
| clustered | 19,802 | 1.00000 | 1.00000 |
| gridtsplib | 20,184 | 1.00000 | 1.00000 |
| randommetric | 17,014 | 1.00000 | 1.00000 |
| torus | 19,988 | 1.00000 | 1.00000 |
| uniform | 19,140 | 1.00000 | 1.00000 |

Forward selected blocks (development only): spectralgraph, cylinder, curvature. See the frozen development log for validation outcomes and selection audit.

### proof_difficulty

| Model arm | Sampled eligible edges | Target-positive | Instance-weighted AP | Pooled AP | Top-10% precision / recall |
|---|---:|---:|---:|---:|---:|
| controls_boost | 101,338 | 7,102 | 0.93592 | 0.92861 | 0.6328 / 0.9054 |
| controls_hier | 101,338 | 7,102 | 0.89378 | 0.88766 | 0.6203 / 0.8875 |
| controls_ridge | 101,338 | 7,102 | 0.91112 | 0.90456 | 0.6265 / 0.8965 |
| family_group_lasso | 101,338 | 7,102 | 0.90579 | 0.90243 | 0.6255 / 0.8950 |
| forward_ridge | 101,338 | 7,102 | 0.91515 | 0.91107 | 0.6279 / 0.8985 |
| full_boost | 101,338 | 7,102 | 0.93445 | 0.92757 | 0.6341 / 0.9073 |
| full_hier | 101,338 | 7,102 | 0.86767 | 0.86643 | 0.6116 / 0.8751 |
| full_ridge | 101,338 | 7,102 | 0.91534 | 0.91526 | 0.6250 / 0.8943 |

| Group | Sampled eligible edges | Selected fit AP | Selected control AP |
|---|---:|---:|---:|
| 100 | 30,720 | 0.96224 | 0.93696 |
| 150 | 30,720 | 0.89356 | 0.90024 |
| 200 | 27,648 | 0.89754 | 0.93324 |
| 50 | 12,250 | 0.97481 | 0.97643 |
| clustered | 20,882 | 0.95026 | 0.95534 |
| gridtsplib | 20,882 | 0.97081 | 0.95496 |
| randommetric | 17,810 | 0.98121 | 0.97937 |
| torus | 20,882 | 0.98478 | 0.97849 |
| uniform | 20,882 | 0.85270 | 0.85814 |

Forward selected blocks (development only): mds, isomap, spectralgraph. See the frozen development log for validation outcomes and selection audit.

### Additional sensitivity (descriptive only)

| Analysis | Edges | Positive | Control AP | Fit AP | Δ fit−control | 95% paired interval |
|---|---:|---:|---:|---:|---:|---|
| exclusion_on_cheap_open_labelled | 1,892 | 60 | 0.911858 | 0.906760 | -0.005098 | [-0.01741049327339559, 0.007062468784916137] |
| known_optimum_edge_on_all_labelled | 96,128 | 1,832 | 0.998243 | 0.998344 | 0.000101 | [-5.485766124839197e-05, 0.00030401789873482074] |
| known_optimum_edge_on_cheap_open_labelled | 1,892 | 1,832 | 0.999869 | 0.999863 | -0.000006 | [-3.02153971854624e-05, 2.053804998830566e-05] |

### Negative controls

| Target | Shuffled control / full AP | Direct answer leak AP | Evaluation labels actually shuffled |
|---|---:|---:|---:|
| exclusion | 0.98549 / 0.98536 | 1.000 | 3,578 |
| proof_difficulty | 0.08650 / 0.08676 | 1.000 | 13,016 |

**SOURCE.** Interaction support and group lasso selections, edge-weighted AP, cell-level metrics and sensitivity detail are in the private model-scoring logs. No diagnostics feed deployment or proof. **INFERENCE.** The shuffled ordinary-exclusion AP remains high because baseline prevalence is 97.7% and permutation preserves graph-level composition. It is not evidence of hidden answer access.
