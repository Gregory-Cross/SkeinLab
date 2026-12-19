# Statistical tier: internal instance-grouped evaluation

**INFERENCE: No reliable exclusion-ranking lift from the full fit catalogue.** The boosted control model was stronger than the full fit model. Sparse logit AP rose a little, but its fixed-budget precision and recall did not improve. Additive-tree and planar logit results and the spectral boosted result are leads, not replicated improvements.

**SOURCE (logs/stats.json.gz, DATA.md).** 1,659 training instances / 23,262 edges, 412 internal-evaluation instances / 5,663 edges. No secret pool use here. Internal evaluation labels: 324 excluded, 2,053 optional, 3,286 required.

| Excluded-versus-protected model | Instance-equal AP | Edge AP | Δ AP vs same control (95% paired percentile) | Precision / recall at per-instance top 10% |
|---|---:|---:|---|---:|
| all_fits · l1_logit | 0.5901 | 0.6481 | +0.0047 [-0.0228, +0.0258] | 0.1253 / 0.2809 |
| all_fits · boosted_trees | 0.7115 | 0.7645 | -0.0120 [-0.0382, +0.0121] | 0.1372 / 0.3075 |
| controls · l1_logit | 0.5854 | 0.6441 | — | 0.1280 / 0.2869 |
| controls · boosted_trees | 0.7235 | 0.7752 | — | 0.1467 / 0.3286 |
| plus_additive_tree · l1_logit | 0.5978 | 0.6564 | +0.0124 [-0.0010, +0.0287] | 0.1474 / 0.3302 |
| plus_additive_tree · boosted_trees | 0.7301 | 0.7799 | +0.0066 [-0.0065, +0.0278] | 0.1556 / 0.3487 |
| plus_base · l1_logit | 0.5928 | 0.6490 | +0.0074 [-0.0123, +0.0249] | 0.1362 / 0.3053 |
| plus_base · boosted_trees | 0.7246 | 0.7707 | +0.0012 [-0.0233, +0.0340] | 0.1478 / 0.3313 |
| plus_hyperbolic · l1_logit | 0.5847 | 0.6430 | -0.0007 [-0.0072, +0.0055] | 0.1309 / 0.2932 |
| plus_hyperbolic · boosted_trees | 0.7090 | 0.7622 | -0.0145 [-0.0286, -0.0008] | 0.1463 / 0.3279 |
| plus_mds · l1_logit | 0.5891 | 0.6458 | +0.0037 [-0.0050, +0.0145] | 0.1350 / 0.3025 |
| plus_mds · boosted_trees | 0.7177 | 0.7647 | -0.0058 [-0.0336, +0.0271] | 0.1393 / 0.3122 |
| plus_mst · l1_logit | 0.5864 | 0.6424 | +0.0010 [-0.0055, +0.0119] | 0.1312 / 0.2939 |
| plus_mst · boosted_trees | 0.7151 | 0.7670 | -0.0084 [-0.0291, +0.0047] | 0.1415 / 0.3171 |
| plus_planar · l1_logit | 0.5974 | 0.6614 | +0.0120 [-0.0082, +0.0348] | 0.1371 / 0.3073 |
| plus_planar · boosted_trees | 0.7235 | 0.7751 | +0.0000 [-0.0057, +0.0073] | 0.1454 / 0.3258 |
| plus_spectral · l1_logit | 0.5903 | 0.6484 | +0.0049 [-0.0113, +0.0212] | 0.1433 / 0.3210 |
| plus_spectral · boosted_trees | 0.7308 | 0.7790 | +0.0074 [-0.0123, +0.0232] | 0.1543 / 0.3457 |
| plus_sphere · l1_logit | 0.5855 | 0.6430 | +0.0001 [-0.0120, +0.0106] | 0.1364 / 0.3056 |
| plus_sphere · boosted_trees | 0.7138 | 0.7644 | -0.0097 [-0.0275, +0.0028] | 0.1397 / 0.3130 |
| plus_ultrametric · l1_logit | 0.5953 | 0.6530 | +0.0099 [-0.0023, +0.0239] | 0.1331 / 0.2982 |
| plus_ultrametric · boosted_trees | 0.7124 | 0.7601 | -0.0111 [-0.0268, +0.0095] | 0.1408 / 0.3155 |

**SOURCE.** Aggregate top-budget precision/recall uses 726 candidate slots and fractional ties; the full log includes equal-instance versions. Chance exclusion AP is 0.0572 by edge prevalence, 0.0415 under equal instance weight. Bootstrap resamples whole instances within n/family 199 times, pairing predictions. It is conditional on this split, not a simultaneous interval.

| Other class × model | Control instance-equal AP | With fits |
|---|---:|---:|
| optional · l1_logit | 0.8928 | 0.9200 |
| optional · boosted_trees | 0.9403 | 0.9468 |
| required · l1_logit | 0.9910 | 0.9923 |
| required · boosted_trees | 0.9951 | 0.9958 |

**SOURCE: Controls.** matched_iid: logit 0.5696, boosted 0.7096; permuted_controls: logit 0.2877, boosted 0.3655; permuted_full: logit 0.2883, boosted 0.3452. Label permutation preserves instance prevalence, so graph-level signal remains possible. An intentionally leaked answer gives AP 1; the planted training-only signal with independently permuted internal evaluation falls to 0.1471 and has 202 protected counterexamples. These controls never feed official learner features.

**SOURCE: Handoff to the symbolic tier.** Training-only marginal ranking supplied ultrametric__single_link_absres, ultrametric__single_link_res, sphere__geodesic_rank_min, ultrametric__single_link_rank_shift_min, mst__direct_edge, planar__gabriel. This is not adjusted feature importance; incremental model comparisons use the fixed controls. See FROZEN-RULES.json for selected predicates.
