# T4 results: checked min-plus separator joins

**SOURCE — Verdict.** On the frozen eligible prefix, 96 complete case certificates replayed. Fixed-complement gluing proved 48 new exclusions and strict same-state comparison proved 48. The complete fixed-piece join, which may change both forests, proved 53. All arms protected all 781 labelled O/R edges. This is a scoped weighted dynamic-programming experiment, not a new rank theorem or a general speedup.

## Applicability and held-fixed comparison

**SOURCE.** The scan inspected 96 cases from a pool of 6,360, in the original pinned order and stopped at the frozen 96-eligible cap.
Skip counts: n cap 0, combined edge cap 0, no allowed cut meeting all constraints 0. In the eligible cohort there were 53 hard E, 26 O and 755 R.
Cases where the fixed-complement arm improved the screen: 13/96; fixed-complement wins vs same-state: 0, ties 96, losses 0. The complete fixed-piece reference won against the fixed-complement arm on 1 of 96 cases.
Additional coverage in the eligible hard-E headroom: fixed-complement 48/53 (90.6%); same-state 48/53 (90.6%); complete fixed-piece reference 53/53 (100.0%). No corpus applicability rate was measured: every inspected case qualified, but the rest of the pool was not screened for separators by T4.
Of the complete fixed-piece exclusions, 24 edge attempts had no residual feasible tour through the edge, rather than merely a higher-cost tour. This counts edges, not instances.
Predicted no cut on complete support (synthetic controls confirm); predicted some cuts on screened support (96 found).

| k | cases | hard E | same-state | fixed complement | fixed piece |
|---:|---:|---:|---:|---:|---:|
| 2 | 95 | 48 | 48 | 48 | 48 |
| 3 | 1 | 5 | 0 | 0 | 5 |

| Family | cases | hard E | same-state | fixed complement | fixed piece |
|---|---:|---:|---:|---:|---:|
| uniform | 96 | 53 | 48 | 48 | 53 |

**SOURCE — Exact separation.** The complete fixed-piece reference alone closed these edges; the universal pointwise test failed for at least one compatible right state:
- `f4d97ffdb95ad55e730908f441b63dc3a11808afb2e03928ae84b08bf515d167`: edge 0–6 (avoid 666, force 673); edge 1–5 (avoid 666, force 673); edge 2–5 (avoid 666, force 699); edge 3–4 (avoid 666, force 673); edge 6–7 (avoid 666, force 673).

**SOURCE — Cost and replay.** T4 proposal total was 11.870 ms; independent boundary replay 10.118 ms; inherited cheap-screen replay 34.697 ms. The sum of these is 56.685 ms. Timing excludes cohort selection, scoring, disk, serialized standalone replay, and Python startup; no runtime baseline or speed claim. The original and residual optimum and every residual conditional force/avoid minimum were independently checked by enumerating tours for 12 tiny eligible cases. Every other completed case also checked all E/O/R labels and the original optimum against the pinned exact development scorer. All cases, named by matrix ID, and every evaluated residual edge are in `logs/cases.csv` and `logs/edges-*.csv`. 

## Does tropical rank explain closures?

| (minor, factor) rank | cases | hard E | same-state | fixed complement | fixed piece |
|---|---:|---:|---:|---:|---:|
| 1, 1 | 95 | 48 | 48 | 48 | 48 |
| 3, 3 | 1 | 5 | 0 | 0 | 5 |

**INFERENCE.** Descriptor-sample rank is structural and omits the cost of competing alternatives. Our fixed-support tie/strict control kept rank (1,1) while exclusions changed from 0 to 2.
**SOURCE.** Even the eligible development sample varied within rank 1, 1: bf08d93c5415a83faca1515bd160b10aed14b565024d4c183b0ae915e764598e had 0 complete fixed-piece exclusions while 26b81fd865a270d89c1e498915ed7f79cab8932bf7533ba92fc813c57eb95857 had 6. This is a separating example, not a broad statistical correlation estimate.

**PROPOSED.** Treat gluing as an after-screen, only-if-a-cut-exists proof arm. To learn anything beyond replay fidelity, compare certificate cost and availability on an independently frozen family-matched panel and isolate cases where fixed complement materially outperforms cheap same-state checks. Do not substitute field ranks or use this exact scorer as a fit feature.
