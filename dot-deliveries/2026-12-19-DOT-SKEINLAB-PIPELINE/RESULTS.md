# PASS: 10,213 of 10,214 exclusions certified by the primary pipeline

**SOURCE.** On all 660 symmetric public B1 instances, the label-blind worker found an incumbent that the separate exact scorer judged optimal. The common checker replayed **10,213/10,214** exact exclusions (**99.990%**); **zero** of 3,052 optional or 3,432 required edges were excluded. **659/660** instances have every exact exclusion proved (includes 40 with none to prove); 620 have at least one checked exclusion. A separate original-matrix exact forced-search certificate closes the last miss, but it is **not** part of the primary numerator. No fresh data, integrated gate, or solver-performance claim.

## Incumbents and cost

| Feasible incumbent | Optimum matches (of 660) | Total cost gap | Max cost gap |
|---|---:|---:|---:|
| Nearest-neighbor multistart | 424 | 1,570 | 77 |
| After bounded 2-opt / Or-opt | 649 | 44 | 13 |
| After prefix MST branch-and-bound | 660 | 0 | 0 |

**SOURCE.** Local moves improved 231 instance incumbents; bounded search improved 11 more. One search reached the 25,000-prefix cap but its incumbent was nevertheless found optimal by the scorer. No optimum assertion follows from that cap or is used by the exclusion checker. Pipeline time mean **58.4 ms**, median **18.7 ms**, p95 **242.5 ms** per instance, recorded once on Linux CPython 3.13.5 under 1 GiB. Timings include search and checking in primary worker; exclude boot, projection, independent replay/scoring and separate cold HK control. [Per-instance records](logs/instances.tsv) include gaps, time, candidate moves and nodes.

## Size and serial first credit

| n | Instances | Proved / excluded | Fraction | Mean pipeline time |
|---|---:|---:|---:|---:|
| 4 | 65 | 108 / 108 | 100% | 3.5 ms |
| 5 | 82 | 295 / 295 | 100% | 7.9 ms |
| 6 | 204 | 1070 / 1070 | 100% | 14.7 ms |
| 7 | 56 | 726 / 726 | 100% | 23.8 ms |
| 8 | 56 | 1017 / 1017 | 100% | 41.9 ms |
| 9 | 56 | 1406 / 1407 | 99.929% | 70.7 ms |
| 10 | 56 | 1788 / 1788 | 100% | 119.2 ms |
| 11 | 42 | 1682 / 1682 | 100% | 184.1 ms |
| 12 | 43 | 2121 / 2121 | 100% | 293.5 ms |

| Stage | Additional edges | Instances receiving at least one at stage |
|---|---:|---:|
| cheap-lp | 6,297 | 538 |
| cheap-tree | 936 | 359 |
| rerun-lp | 2,137 | 235 |
| rerun-tree | 551 | 172 |
| G | 202 | 102 |
| S/H-opt | 80 | 55 |
| P | 10 | 8 |
| Residual exchanges 0012–0014 | 0 | 0 |

**INFERENCE.** At the new incumbents, repricing the same cheap bounds alone added **2,688** exclusions, and the optimized bound ladder added **292** after the two cheap passes. The exchange stage supplied no new exclusions under this order and spent 9.33 s on the residual inputs. This does **not** erase its verified earlier coverage with weaker incumbents or prove stand-alone subsumption. Coverage on this dataset leaves little room to improve that metric with fits; cost-to-first-certificate or time-to-better-incumbent under equal work are sharper diagnostics. These are related cases within public discovery, not independent accuracy trials. No random baseline or one-hit ranking recommendation.

## Fully optimized forced 1-tree vs S

**SOURCE.** Exact S optimized on 6,575 remaining edges; all 6,575 root-0 minimum forced prices from projected S potentials matched their exact S value. For the 80 strict passes first certified there, the checker accepted the tree envelope. Zero G/S/P caps on their executed targets. Full justification is in [NOVELTY.md](NOVELTY.md): the forced 1-tree hull intersected with degree two equals the forced subtour polytope, and the projected potentials attain the checked S lower bound. For other rungs, no H was credited as a new independent gain. Extraction and independent tree checking took 1.485 s over this group; **obtaining** those potentials also used 4.741 s of S work (plus prior G work). Extraction is cheap conditional on already solving S, not a cheaper independent route.

**SOURCE.** On [nine separately frozen cold controls](logs/hk-controls.tsv), one per size n and target (0,1), the independent exact tree-row master terminated at the exact S optimum every time, without S-derived potential initialization. Median cold master **4.83 ms** vs median S solver **2.39 ms**, sums 307.0 ms vs 21.1 ms; projection added 2.19 ms to the S total. Cold was faster in **1/9**. The cold cost includes minimum-tree check and all separation/master restarts; S includes its degree setup and exact optimality checks; projection timing is separate. Not general performance or tuning evidence. A fixed unoptimized T certificate is cheap but generally weaker.

## The previous misses

**SOURCE.** The 0015 edge (4,9) with old threshold shortfall 1 closes in primary S/H-opt after the label-blind feasible tour improves **234→225**; S is 230 (even the old stronger bound 233 already beats 225). The edge (1,3) with shortfall ½ keeps incumbent **303**, exact P=302½, so rounding only ties 303. No primary family certified it. The separate label-blind forced continuation DP computes a checked bound **304**, beating 303 and agreeing with both stored optima after proof. [Targeted records](logs/focus.json) show the valid tour and sole fallback certificate. The exact DP used here derives the bound from the original matrix, not archived labels or the earlier value.

**INFERENCE (addendum A).** An earlier unique uncovered B neighbor pattern or D bottleneck occurs in every hypothetical optimum through the edge. Proving that pattern impossible in an optimum is therefore equivalent to the original exclusion, not a nearly completed proof. Here a strict lower-bound certificate supplies a different sufficient route; using an exact forced optimum and exact incumbent makes strict comparison equivalent. Optional and required genuinely differ and are never grouped as “not chosen.”

## Custody and controls

**SOURCE.** Protocol `592792dd07f8fc5c405833d16bc915b6b9bd0759` committed first. Exact active checker/worker `b3396093b64f99f1faa2e923968638ba7b3c70c7` committed before projected-data run. Only hash-checked census and stored LP and 1-tree proof inputs enter worker stdin. No optimum, prior completed edge claim, gap rows or earlier ledger enters it. The worker's audit hook refused a canary file open. Its projected input and raw cert output were SHA-bound on completion. Separate scorer replayed every certificate before opening exact public labels. Its totals JSON serialization initially rejected Fraction objects after writing/replaying the same four tables. Report-only commit `055f45d0e7543e0759807298a311940efccb62a5` serializes exact values; worker was not run again and all four table hashes matched across the scorer retry. Git shows ancestry and sealed bytes; times are local receipts. [Run log](logs/run.txt), [blind seal](logs/blind-seal.json), and [receipt index](logs/receipt-parts.json) permit replay.

**SOURCE.** Targeted Linux suite: 47 passed, one out-of-scope built claims-index scan skipped. Original source-binding and module walkers passed; unified checker closure has delegated checker modules only, no proposer. All 10 named envelope refusal deletions altered behavior and failed a targeted test, 6 deliberate weakenings also caught; no generic crashes. Reviewed predecessor checkers are preserved exactly as delivered, pending project integration. This turn did not edit code/gates on main, run the full suite, or use asymmetric or held-out instances.
