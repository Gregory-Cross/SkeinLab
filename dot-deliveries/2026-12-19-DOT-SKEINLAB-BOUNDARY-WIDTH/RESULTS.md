# Verdict: rank pays at real width in the checked stress family; transfer is not the main gain

SOURCE. With the same certified degree-two preprocessing in all arms, the rank DP completed through **t=20**. At t=20, raw versus eager rank used **24,664 vs 17,772 KiB** peak RSS on development; independently replayed solve times were **768.2 vs 247.9 ms** development and **676.8 vs 224.6 ms** fresh. These are matched timings, not timings against capped arms. The largest observed single t=20 profile held 243 descriptors raw and 32 representatives under eager rank (CKN permits 512 generally). This is a structural stress result, not a claim of crossover on arbitrary width-20 supports.

## Primary unpreprocessed panel

SOURCE. Both 36-case pools have exact planted optimum certificates (nonnegative residuals around integer vertex potentials with a legal saturating tour). All low-n references were also checked by independent dense Held–Karp. The incumbent given to the DP is a different, legal, nonoptimal tour. Decompositions, structural widths, the largest t seen, the t of a constructed optimal prefix and all complete and partial receipts are distinct fields in the private archive. Fresh weights share the prescribed topologies; this is a new-weight replication, not unseen families.

| Pool | Exact complete trials / scheduled |
|---|---|
| Development | lazy 4/36, rank 4/36, raw 4/36, transfer 4/36 |
| Fresh | policy 4/36, rank 4/36, transfer 4/36 |

SOURCE. Development raw vs eager rank: 4 paired completions; rank 1774.0 ms, raw 2153.0 ms; rank faster in 3. Development raw vs lazy: 4 paired completions; lazy 2005.6 ms, raw 2153.0 ms; lazy faster in 2. Development raw vs always transfer: 4 paired completions; transfer 1639.5 ms, raw 2153.0 ms; transfer faster in 4. Fresh raw/lazy unpreprocessed reruns were optional and not run; compare these modes in the mandatory-port supplement instead. Candidate caps certify only completed stages of a prefix; any interrupted next-stage t is unverified. All complete optima agreed with reference. The broad strip families hit the frozen candidate budget, so no total-time crossover generalizes to them. Look up width, all arm statuses, checked candidate t and peak memory in logs.

## Separately frozen stress-family supplement

| t | Development raw / eager / transfer / lazy, ms | Fresh raw / eager / transfer / lazy / policy, ms |
|---:|---|---|
| 10 | 14.5, 12.6, 13.5, 12.0 | 27.9, 18.2, 15.9, 12.2, 19.2 |
| 12 | 46.7, 44.9, 31.2, 37.3 | 70.2, 42.1, 44.1, 36.0, 31.5 |
| 14 | 55.3, 38.8, 35.5, 38.6 | 67.2, 33.3, 50.9, 38.0, 33.3 |
| 16 | 227.6, 79.7, 74.4, 118.9 | 196.2, 116.1, 82.3, 136.0, 84.4 |
| 18 | 179.1, 83.5, 80.3, 129.3 | 221.3, 82.5, 86.9, 140.0, 117.3 |
| 20 | 768.2, 247.9, 317.8, 536.7 | 676.8, 224.6, 300.7, 532.5, 225.0 |

SOURCE. Development: lazy 6/6, rank 6/6, raw 6/6, transfer 6/6. Fresh: lazy 6/6, policy 6/6, rank 6/6, raw 6/6, transfer 6/6. On the two cohorts separately, 6 paired completions; rank 507.4 ms, raw 1291.3 ms; rank faster in 6; 6 paired completions; rank 516.7 ms, raw 1259.6 ms; rank faster in 6. All supplemental measurements are equal-arm comparisons with the same preprocessor; do not combine them with the unpreprocessed panel. At the narrow end, millisecond-scale variation makes the first crossover unstable. The replicated wide-range conclusion is captured by the paired table, with substantial state, replay and resident-memory savings toward t=16–20.

### Largest kept single degree profile, supplemental
SOURCE. Each cell gives raw, rank, transfer, lazy, policy for the indicated pool, not sum across profiles or closing branches. The guard is independently recomputed in replay. A4 certified selected small t only; the remaining caps are theorem values (RANK-BRIDGE.md).

| t | H_t GF(2) cap | Development | Fresh |
|---:|---:|---|---|
| 10 | 16 | 9, 4, 4, 9, — | 9, 4, 4, 9, 4 |
| 12 | 32 | 27, 8, 8, 27, — | 27, 8, 8, 27, 8 |
| 14 | 64 | 27, 8, 8, 27, — | 27, 8, 8, 27, 8 |
| 16 | 128 | 81, 16, 16, 54, — | 81, 16, 16, 54, 16 |
| 18 | 256 | 81, 16, 16, 54, — | 81, 16, 16, 54, 16 |
| 20 | 512 | 243, 32, 32, 54, — | 243, 32, 32, 54, 32 |

SOURCE. No reduced profile or bag exceeded the relevant H_t/W_k cap. Each duplicate, row-reduced or bound drop at a completed stage had replay evidence, and prefix replay did not report an optimum. The supplemental omitted skips are verified original-support degree-two obligations. Pinned float-guard suite passed with four exact modules materialized into a scratch repository; mutations and independent small permutation and full matrix controls are labelled in their logs. Runs are author evidence only.

INFERENCE. The important predictor is the number of distinct matching descriptors *within a degree profile*, not bag width alone. On grid/cylinder prefixes many candidates occur across profiles before rank has leverage. Add cheap future-degree feasibility and representation-aware decomposition before scaling larger general strips, then retest whole solve-plus-replay cost.
