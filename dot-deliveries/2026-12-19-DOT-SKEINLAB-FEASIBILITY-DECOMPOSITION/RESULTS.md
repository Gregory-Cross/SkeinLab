# Verdict: no width-20 rank speedup beyond the stress family

**SOURCE.** The new feasibility check was the useful change. With the original order, raw or rank alone each finished 6/78 cases; feasibility raised that to 20/78 in raw and 22/78 with rank. The two extra rank completions were banded cases at t=8, not at t=20. Within the stress family, feasibility made both weight settings of t=20 complete without a single GF(2) drop: the largest retained profile was just 32, below the universal cap of 512. On the grid and uneven families, min-degree + feasibility + rank completed 14/14 and 8/8, but their actual t stayed at or below 10 and 16 respectively. All eight novel twisted grids capped. No non-stress complete run demonstrated a t=20 rank crossover.

SOURCE. This is a frozen 39-support by two-weight benchmark, 702 scheduled arms. 162 independently replayed optima agreed with the separate degree-potential reference, 540 candidate-capped runs replayed through the last completed stage without an optimum, and 0 wall-capped runs have no optimum. All arrays are author evidence. Counts below are weighted instances (one original and one fresh weight setting), not independent topologies.

SOURCE. Fixed-width comparison used the exact original anchored path width. The representation order changed on 58/78 weighted cases and the standard min-degree elimination order widened it on 70/78. The order changes do not alter the support. Min-degree + feasibility + rank completed 14/14 grid trials with largest observed matching t=10; the completion gain there is not a t=20 rank gain. Min-degree was measured only in combination with F and rank; no raw min-degree arm establishes either component's separate effect for that heuristic.

## Completion and matching widths

Completion in budget by family (original+fresh weighted draws). The number in each cell is verified complete/attempted. See the separate TSV tables for each family, width, pool and arm's individual resource outcomes, and the private per-stage certificates. In particular, an anchored bag wider than 20 need not have even one t=20 degree profile.

| Family | O-raw | O-rank | O-F | O-F-rank | R-raw | R-F | R-F-rank | M-F-rank | R-F-rank-T |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| band | 0/8 | 0/8 | 0/8 | 2/8 | 0/8 | 0/8 | 2/8 | 2/8 | 2/8 |
| cylinder | 0/14 | 0/14 | 2/14 | 2/14 | 0/14 | 2/14 | 2/14 | 0/14 | 2/14 |
| grid | 0/14 | 0/14 | 4/14 | 4/14 | 0/14 | 4/14 | 4/14 | 14/14 | 4/14 |
| stress | 6/12 | 6/12 | 12/12 | 12/12 | 6/12 | 12/12 | 12/12 | 12/12 | 12/12 |
| triangulated | 0/14 | 0/14 | 0/14 | 0/14 | 0/14 | 0/14 | 0/14 | 2/14 | 0/14 |
| twisted | 0/8 | 0/8 | 0/8 | 0/8 | 0/8 | 0/8 | 0/8 | 0/8 | 0/8 |
| uneven | 0/8 | 0/8 | 2/8 | 2/8 | 0/8 | 2/8 | 2/8 | 8/8 | 2/8 |

SOURCE. Largest candidate t on completed arms (not width and not a peak beyond a cap):

| Family | O-raw | O-rank | O-F | O-F-rank | R-raw | R-F | R-F-rank | M-F-rank | R-F-rank-T |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| band | — | — | — | 8 | — | — | 8 | 8 | 8 |
| cylinder | — | — | 10 | 10 | — | 10 | 10 | — | 10 |
| grid | — | — | 12 | 12 | — | 12 | 12 | 10 | 12 |
| stress | 14 | 14 | 20 | 20 | 14 | 20 | 20 | 22 | 20 |
| triangulated | — | — | — | — | — | — | — | 10 | — |
| twisted | — | — | — | — | — | — | — | — | — |
| uneven | — | — | 10 | 10 | — | 10 | 10 | 16 | 10 |

SOURCE. Outside stress: 8 completed rank-enabled runs reached t≥16, of which 0 reached t≥20 (runs, not distinct graphs). See the private all-arms log; compare O-F-rank to O-F or R-F-rank to R-F on *the same* graph, not to a different width or a timeout. When a solver recorded large t only in an unfinished run, its completed-stage receipts are valid, not the claimed total time or final optimum.

## Matched solve + replay time

SOURCE. 6 cases completed in every arm. They were the two weights each of stress t=10,12,14. Their full totals are bound under `common` in logs/summary.json. For exactly that cohort, time per arm (ms) was:

O-raw 2,659.1; O-rank 2,193.0; O-F 220.7; O-F-rank 231.2; R-raw 2,715.1; R-F 215.3; R-F-rank 237.3; M-F-rank 152.3; R-F-rank-T 231.5.

The table below uses **separate pairwise matched subsets** (both arms completed) for diagnostic resolution beyond that common cohort. Sums are in milliseconds; order-inclusive charges all work to produce and verify the selected order; lower is better. Column A-wins counts strict solve+replay wins. Tiny gaps can reflect shared-machine variation.

| Comparison A / B | Matched | Sum A/B ms | Order-inclusive A/B ms | A wins |
|---|---:|---:|---:|---:|
| O-rank / O-raw | 6 | 2,193.0 / 2,659.1 | 2,194.8 / 2,661.0 | 5 / 6 |
| O-F / O-raw | 6 | 220.7 / 2,659.1 | 222.5 / 2,661.0 | 6 / 6 |
| O-F-rank / O-F | 20 | 20,234.5 / 22,447.6 | 20,245.1 / 22,458.2 | 8 / 20 |
| R-raw / O-raw | 6 | 2,715.1 / 2,659.1 | 2,805.4 / 2,661.0 | 3 / 6 |
| R-F / O-F | 20 | 21,482.9 / 22,447.6 | 22,123.2 / 22,458.2 | 13 / 20 |
| R-F-rank / O-F-rank | 22 | 26,544.2 / 26,599.6 | 27,198.5 / 26,610.8 | 9 / 22 |
| R-F-rank / R-F | 20 | 19,894.4 / 21,482.9 | 20,534.8 / 22,123.2 | 4 / 20 |
| R-F-rank / M-F-rank | 20 | 21,568.9 / 10,472.4 | 22,173.8 / 10,491.4 | 2 / 20 |
| R-F-rank-T / R-F-rank | 22 | 27,218.7 / 26,544.2 | 27,873.0 / 27,198.5 | 8 / 22 |

SOURCE. (F) can rule out a descriptor before weighting/rank can use it. (R) is the proxy-selected same-width order, (M) is min-degree measured with (F) and rank, and (T) is only the switched 0023 transfer policy. The min-fill baseline's induced native path width and static proxy are in orders.tsv; it was not run as a solver arm.
## Feasibility and rank evidence

| Arm | Feasibility checks | Capacity drops | Parity drops | Connection drops | GF(2) row drops | Transfer attempts / strict drops | Peak RSS KiB |
|---|---:|---:|---:|---:|---:|---:|---:|
| O-raw | 0 | 0 | 0 | 0 | 0 | 0 / 0 | 99,428 |
| O-rank | 0 | 0 | 0 | 0 | 120,313 | 0 / 0 | 99,444 |
| O-F | 9,762,388 | 1,276,860 | 324 | 76,274 | 0 | 0 / 0 | 114,940 |
| O-F-rank | 9,917,751 | 1,258,659 | 296 | 80,241 | 124,326 | 0 / 0 | 114,968 |
| R-raw | 0 | 0 | 0 | 0 | 0 | 0 / 0 | 99,516 |
| R-F | 9,987,002 | 1,337,608 | 324 | 72,490 | 0 | 0 / 0 | 116,172 |
| R-F-rank | 10,098,053 | 1,314,304 | 296 | 76,201 | 124,943 | 0 / 0 | 116,400 |
| M-F-rank | 6,292,165 | 861,009 | 64 | 105,476 | 96,265 | 0 / 0 | 93,156 |
| R-F-rank-T | 10,098,053 | 1,314,304 | 296 | 76,201 | 124,943 | 0 / 0 | 116,264 |

SOURCE. T was disabled on every instance: all 78 incumbents failed the fixed excess condition (U−Σπ≤n). The two columns R-F-rank and R-F-rank-T therefore represent the same mathematical choices. Timing differences are repeat variability, not evidence for or against transferring bounds. Among ten pairwise completed non-stress O-F-rank/R-F-rank cases, the summed peak counts of occupied degree profiles were identical (1,358 apiece). Neither equal-width arm had a case complete that the other did not, despite 58/78 strict improvements in the static pressure proxy.

SOURCE. These counts include completed stages in candidate-capped prefixes; comparisons with different coverage do not estimate identical work. Keep/drop partitions and every certificate were independently checked. Actual occupied profile counts are measured after feasibility and before selecting the matching representatives, not the optimization proxy or the t histogram of future exits.

| t | CKN GF(2) cap per degree profile | Largest kept profile in raw arms | Largest kept profile in rank arms |
|---:|---:|---:|---:|
| 6 | 4 | 15 | 4 |
| 8 | 8 | 105 | 8 |
| 10 | 16 | 195 | 16 |
| 12 | 32 | 210 | 32 |
| 14 | 64 | 140 | 64 |
| 16 | 128 | 64 | 64 |
| 18 | 256 | 16 | 16 |
| 20 | 512 | 32 | 32 |
| 22 | 1,024 | 2 | 2 |
| 24 | 2,048 | 0 | 1 |

SOURCE. Raw is not expected to respect H_t rank. Retained rank profiles were checked against the appropriate theoretical 0023/A4 extension. For aggregate per-bag W_k, widths were checked in the actual anchored schedule and checker kept sums bound per closing branch, not globally pooled. No GF(2) rank violation occurred.

INFERENCE. Treat completion yield and equal-width profile pressure as the deciding evidence, not the headline nominal strip width. Min-degree can widen the bag while improving the edge processing pattern; its completion result is a reason to test future degree balance and ordering jointly, not a reason to extrapolate the stress-family speedup. Capped graph families do not have a measured total-time crossover.
