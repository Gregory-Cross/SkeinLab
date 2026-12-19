# Inexact side study: restricted edge sets

**SOURCE (logs/AGGREGATE-AUDIT.json).** The method retains the undirected union of each endpoint’s top k candidates. Compare best development-selected model, original nearest-neighbor and minimum optimized alpha. Fixed k is not fixed retained size; the table therefore reports edge count. Fitzpatrick, Ajwani and Carroll (CPAIOR 2021), [paper](https://arxiv.org/abs/2104.09345), [DOI](https://doi.org/10.1007/978-3-030-78230-6_26), accessed 2026-12-19 UTC: they study learned pruning followed by exact solving. This experiment differs in its proof-certified training negatives and unknown class.

**SOURCE.** A dominant replacement weight models forbidden edges in an exact Concorde solve. The original-route cost and allowed support are recomputed. An optimal penalized route that uses a forbidden edge proves no restricted tour exists; unknown outcomes are never infeasibility. A retained alternative optimum can have a different edge set from the reference tour. No sparse running-time claim follows from this dense encoding.

| k | Strategy | Instances | Reference survives | Some optimum survives | Infeasible | Unresolved | Mean retained edges | Finite positive gap: mean / max |
|---:|---|---:|---:|---:|---:|---:|---:|---:|
| 6 | model | 39 | 28 | 32 | 0 | 3 | 428.1 | 37.0 / 80 (0.056% mean) |
| 6 | nearest | 39 | 10 | 10 | 8 | 3 | 453.2 | 1263.4 / 8116 (1.001% mean) |
| 6 | alpha | 39 | 30 | 31 | 0 | 2 | 436.9 | 201.1 / 1105 (0.112% mean) |
| 12 | model | 39 | 39 | 39 | 0 | 3 | 854.8 | — |
| 12 | nearest | 39 | 25 | 26 | 8 | 3 | 887.5 | 947.6 / 1752 (0.448% mean) |
| 12 | alpha | 39 | 39 | 39 | 0 | 2 | 867.7 | — |
| 24 | model | 39 | 39 | 39 | 0 | 4 | 1754.4 | — |
| 24 | nearest | 39 | 30 | 31 | 5 | 3 | 1755.1 | 596.7 / 994 (0.822% mean) |
| 24 | alpha | 39 | 39 | 39 | 0 | 1 | 1724.8 | — |

**SOURCE.** The private per-run log retains full and restricted costs, edge counts, and outcomes. The public release reports only aggregate outcomes and finite nonzero gaps. This is an advisory graph reduction, never a certification-based elimination.

**SOURCE: solver diagnostics.** Among 351 cutoff solves, 19 caught fatal diagnostics (alpha 4, model 6, nearest 9); none were accepted as exact restricted optima or no-tour results. This is separate from full-data solver diagnostics. A proven zero-gap alternate and simple reference-edge survival both establish that some optimum remains. Failure to establish survival is not automatically a proved loss.
