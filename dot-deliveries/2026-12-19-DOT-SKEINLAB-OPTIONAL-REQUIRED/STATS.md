# Frozen ranking results and V1 limitations

**SOURCE.** Frozen ridge estimators and ablations are structurally identical except their feature blocks; exact optional positive / required negative universe, weighted equally by graph before paired bootstrap. Matched=0019 controls+cheap ties+generalized V1. Full adds all 404 fits. V1 in the full-range table is the named cost-generalized diagnostic, preserving the original coordinates on their admitted subdomain; cone distances use checked rational feasibility and primal-dual equality, or marked, exact checked lower-bound slots if equality cannot be certified. On the literal panel the keys are exactly 0020 V1 from the pinned release and the model has no added nonconstant availability feature there.

| Pool | 0019 controls | +ties | V1 | V1+fits | Matched | Full |
|---|---:|---:|---:|---:|---:|---:|
| id | 0.97751 | 0.99684 | 0.96615 | 0.97873 | 0.99735 | 0.99726 |
| spokes | 0.96191 | 0.99226 | 0.93972 | 0.94933 | 0.99363 | 0.99318 |
| new | 0.96073 | 0.99593 | 0.91809 | 0.82231 | 0.99605 | 0.95965 |

## All fixed contrasts

| Pool | Contrast | Delta AP | Paired 95% |
|---|---|---:|---|
| id | control_tie-control | +0.01933 | [+0.01638, +0.02263] |
| id | full-control_tie | +0.00043 | [-0.00032, +0.00132] |
| id | full-matched | -0.00008 | [-0.00052, +0.00042] |
| id | full-v1 | +0.03111 | [+0.02628, +0.03663] |
| id | v1_fit-v1 | +0.01258 | [+0.00993, +0.01567] |
| spokes | control_tie-control | +0.03035 | [+0.02471, +0.03719] |
| spokes | full-control_tie | +0.00093 | [-0.00057, +0.00255] |
| spokes | full-matched | -0.00044 | [-0.00153, +0.00055] |
| spokes | full-v1 | +0.05347 | [+0.04436, +0.06490] |
| spokes | v1_fit-v1 | +0.00961 | [+0.00564, +0.01364] |
| new | control_tie-control | +0.03519 | [+0.03036, +0.04013] |
| new | full-control_tie | -0.03628 | [-0.04235, -0.03064] |
| new | full-matched | -0.03640 | [-0.04249, -0.03073] |
| new | full-v1 | +0.04156 | [+0.03506, +0.04860] |
| new | v1_fit-v1 | -0.09578 | [-0.10925, -0.08295] |

## Exact V1 fibre checks

A V1-only deterministic classifier must mislabel at least the minority label per exact feature fibre. AP is not a 0/1 loss. The bound shown below is the separate optimistic block-AP ceiling from FREEZE, not guaranteed attainable. All observed V1-only AP values obey it. A richer model can split fibres. A finite floor of zero does not contradict 0020’s existence result on other graphs.

| Pool | Scope | Graphs | Scored edges | Mixed fibres | Min wrong unweighted | Weighted error lower bound | AP ceiling | V1 AP | (V1+fits) − V1 [95%] |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| id | all | 715 | 14889 | 14 | 14 | 0.001326 | 0.999999614 | 0.96615 | +0.01258 [+0.00993, +0.01567] |
| id | literal | 206 | 6435 | 0 | 0 | 0.000000 | 1.000000000 | 0.99969 | -0.00003 [-0.00020, +0.00018] |
| spokes | all | 707 | 12385 | 9 | 9 | 0.000933 | 0.999999569 | 0.93972 | +0.00961 [+0.00564, +0.01364] |
| spokes | literal | 198 | 6138 | 0 | 0 | 0.000000 | 1.000000000 | 0.99903 | +0.00027 [-0.00002, +0.00068] |
| new | all | 680 | 12010 | 13 | 13 | 0.001499 | 0.999999564 | 0.91809 | -0.09578 [-0.10925, -0.08295] |
| new | literal | 171 | 5012 | 0 | 0 | 0.000000 | 1.000000000 | 0.99951 | -0.00043 [-0.00134, +0.00028] |

## Achieved informativeness and power proxy

| Pool | Both-class graphs | Macro paired SD | Planning MDE at σ=.22 | Observed-SD planning MDE |
|---|---:|---:|---:|---:|
| id | 455 | 0.00815 | 0.0289 | 0.0011 |
| spokes | 317 | 0.01166 | 0.0346 | 0.0018 |
| new | 542 | 0.11095 | 0.0265 | 0.0133 |

**INFERENCE.** On the conservative σ=.22 planning scenario the spokes cohort falls below the 422 graph threshold; ID and new meet it. The achieved SD is outcome-dependent and headroom matters: with matched AP .99735/.99363/.99605 the maximum mathematically possible AP lifts are only .00265/.00637/.00395. Thus this comparison is far past the original +.01 practical bound in baseline performance; it cannot tell us if smaller lifts generalize. A +.03 target is arithmetically out of reach at these baseline scores regardless of sample size. The tie-control prevalence and acceptance did not select the score cohort after reveal. No alternative definition is substituted for the primary.
