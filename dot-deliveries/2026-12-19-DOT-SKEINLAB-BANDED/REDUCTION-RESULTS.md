## Frozen panel reduction

**General banded speedup: not established by the frozen rule.**
All-12 common cohort: **4 of 96 cases**. Verified infeasibility, if any, is a completion; a cap is not.

| Order | Nominal w | FR / F completions (out of 12) | All-12 n | FR wins | Median time ratio | Pass |
|---|---|---|---|---|---|---|
| B | 12 | 0 / 0 | 0 | 0 | n/a | no |
| M | 12 | 0 / 0 | 0 | 0 | n/a | no |
| B | 14 | 0 / 0 | 0 | 0 | n/a | no |
| M | 14 | 0 / 0 | 0 | 0 | n/a | no |
| B | 16 | 0 / 0 | 0 | 0 | n/a | no |
| M | 16 | 0 / 0 | 0 | 0 | n/a | no |
| B | 18 | 0 / 0 | 0 | 0 | n/a | no |
| M | 18 | 0 / 0 | 0 | 0 | n/a | no |
| B | 20 | 0 / 0 | 0 | 0 | n/a | no |
| M | 20 | 0 / 0 | 0 | 0 | n/a | no |

Each order and level w≥12 needs FR completions ≥ F, at least six all-12 cases, at least two-thirds strict wins, and median per-case (solve+replay) ratio ≤ 4/5. Identical time is a tie, not a win. Exact ratios, IDs and each bar are retained in CSV. A below-bar common cohort cannot establish a speed claim.

### Convergence by arm

| Arm | Verified | Stage cap | Total cap | Wall cap | Ref cap | Verified offered candidates | Prefix offered candidates | c / p / k / D exits (checked) | Same / rank drops (checked) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| B-raw | 6 | 90 | 0 | 0 | 0 | 954654 | 6936604 | 0 / 0 / 0 / 0 | 1152932 / 0 |
| B-F | 12 | 78 | 6 | 0 | 0 | 1179124 | 7733686 | 442010 / 0 / 152754 / 0 | 1303884 / 0 |
| B-FP | 12 | 78 | 6 | 0 | 0 | 1179124 | 7733686 | 442010 / 0 / 152754 / 0 | 1303884 / 0 |
| B-R | 6 | 84 | 6 | 0 | 0 | 734060 | 11052750 | 0 / 0 / 0 / 0 | 1162095 / 924997 |
| B-FR | 16 | 70 | 10 | 0 | 0 | 1598728 | 10430694 | 456382 / 0 / 204609 / 0 | 1229453 / 804177 |
| B-FPR | 16 | 70 | 10 | 0 | 0 | 1598728 | 10430694 | 456382 / 0 / 204609 / 0 | 1229453 / 804177 |
| M-raw | 4 | 92 | 0 | 0 | 0 | 798364 | 7124094 | 0 / 0 / 0 / 0 | 1059200 / 0 |
| M-F | 8 | 82 | 6 | 0 | 0 | 721060 | 8126480 | 402434 / 0 / 149354 / 0 | 1204058 / 0 |
| M-FP | 8 | 82 | 6 | 0 | 0 | 721060 | 8126480 | 402434 / 0 / 149354 / 0 | 1204058 / 0 |
| M-R | 4 | 88 | 4 | 0 | 0 | 663120 | 10042732 | 0 / 0 / 0 / 0 | 970621 / 781681 |
| M-FR | 8 | 78 | 10 | 0 | 0 | 501444 | 10591405 | 478454 / 0 / 189507 / 0 | 1030013 / 643695 |
| M-FPR | 8 | 78 | 10 | 0 | 0 | 501444 | 10591405 | 478454 / 0 / 189507 / 0 | 1030013 / 643695 |

Candidate counts sum only **closed, independently replayed stages**. For a candidate-capped row the attempted next stage, its event, its candidate lower bound and its reason are in the stop record, not in the checked totals. A wall/reference cap contributes no fabricated candidate count. Exit counts are disjoint dispositions under c → p → k → D → dominance/rank, not counterfactual standalone effects.

### Matched speed: all 12 arms verified

| Order | Nominal w | Pair | n | Wins / losses / ties | Candidate / baseline sum (ns) | Median ratio |
| --- | --- | --- | --- | --- | --- | --- |
| B | 6 | FR vs F | 4 | 2 / 2 / 0 | 1616805709 / 1726561508 | 0.973 |
| B | 6 | FPR vs FP | 4 | 3 / 1 / 0 | 1851074715 / 2093311093 | 0.881 |
| B | 6 | R vs raw | 4 | 3 / 1 / 0 | 5056910929 / 5576138923 | 0.917 |
| M | 6 | FR vs F | 4 | 2 / 2 / 0 | 1767151777 / 1847125934 | 1.006 |
| M | 6 | FPR vs FP | 4 | 3 / 1 / 0 | 2028856208 / 2305885780 | 0.915 |
| M | 6 | R vs raw | 4 | 4 / 0 / 0 | 14250320548 / 16579945652 | 0.868 |
| B | 8 | FR vs F | 0 | 0 / 0 / 0 | n/a | n/a |
| B | 8 | FPR vs FP | 0 | 0 / 0 / 0 | n/a | n/a |
| B | 8 | R vs raw | 0 | 0 / 0 / 0 | n/a | n/a |
| M | 8 | FR vs F | 0 | 0 / 0 / 0 | n/a | n/a |
| M | 8 | FPR vs FP | 0 | 0 / 0 / 0 | n/a | n/a |
| M | 8 | R vs raw | 0 | 0 / 0 / 0 | n/a | n/a |
| B | 10 | FR vs F | 0 | 0 / 0 / 0 | n/a | n/a |
| B | 10 | FPR vs FP | 0 | 0 / 0 / 0 | n/a | n/a |
| B | 10 | R vs raw | 0 | 0 / 0 / 0 | n/a | n/a |
| M | 10 | FR vs F | 0 | 0 / 0 / 0 | n/a | n/a |
| M | 10 | FPR vs FP | 0 | 0 / 0 / 0 | n/a | n/a |
| M | 10 | R vs raw | 0 | 0 / 0 / 0 | n/a | n/a |
| B | 12 | FR vs F | 0 | 0 / 0 / 0 | n/a | n/a |
| B | 12 | FPR vs FP | 0 | 0 / 0 / 0 | n/a | n/a |
| B | 12 | R vs raw | 0 | 0 / 0 / 0 | n/a | n/a |
| M | 12 | FR vs F | 0 | 0 / 0 / 0 | n/a | n/a |
| M | 12 | FPR vs FP | 0 | 0 / 0 / 0 | n/a | n/a |
| M | 12 | R vs raw | 0 | 0 / 0 / 0 | n/a | n/a |
| B | 14 | FR vs F | 0 | 0 / 0 / 0 | n/a | n/a |
| B | 14 | FPR vs FP | 0 | 0 / 0 / 0 | n/a | n/a |
| B | 14 | R vs raw | 0 | 0 / 0 / 0 | n/a | n/a |
| M | 14 | FR vs F | 0 | 0 / 0 / 0 | n/a | n/a |
| M | 14 | FPR vs FP | 0 | 0 / 0 / 0 | n/a | n/a |
| M | 14 | R vs raw | 0 | 0 / 0 / 0 | n/a | n/a |
| B | 16 | FR vs F | 0 | 0 / 0 / 0 | n/a | n/a |
| B | 16 | FPR vs FP | 0 | 0 / 0 / 0 | n/a | n/a |
| B | 16 | R vs raw | 0 | 0 / 0 / 0 | n/a | n/a |
| M | 16 | FR vs F | 0 | 0 / 0 / 0 | n/a | n/a |
| M | 16 | FPR vs FP | 0 | 0 / 0 / 0 | n/a | n/a |
| M | 16 | R vs raw | 0 | 0 / 0 / 0 | n/a | n/a |
| B | 18 | FR vs F | 0 | 0 / 0 / 0 | n/a | n/a |
| B | 18 | FPR vs FP | 0 | 0 / 0 / 0 | n/a | n/a |
| B | 18 | R vs raw | 0 | 0 / 0 / 0 | n/a | n/a |
| M | 18 | FR vs F | 0 | 0 / 0 / 0 | n/a | n/a |
| M | 18 | FPR vs FP | 0 | 0 / 0 / 0 | n/a | n/a |
| M | 18 | R vs raw | 0 | 0 / 0 / 0 | n/a | n/a |
| B | 20 | FR vs F | 0 | 0 / 0 / 0 | n/a | n/a |
| B | 20 | FPR vs FP | 0 | 0 / 0 / 0 | n/a | n/a |
| B | 20 | R vs raw | 0 | 0 / 0 / 0 | n/a | n/a |
| M | 20 | FR vs F | 0 | 0 / 0 / 0 | n/a | n/a |
| M | 20 | FPR vs FP | 0 | 0 / 0 / 0 | n/a | n/a |
| M | 20 | R vs raw | 0 | 0 / 0 / 0 | n/a | n/a |

The same IDs enter each side of every sum. The median uses each case's own ratio, not the ratio of the sums. Order-inclusive and pairwise-only sensitivities and comparisons within matching observed max-endpoint t are in the CSV.

### Rank cap peaks by matching endpoints

**Verified runs.**

No finalized rank profiles observed at t≥12 (no high-t cap conclusion).

| t | Kept / cap | Case | Arm | Bag size (order / stage) | Close / stage | Ones / twos masks |
| --- | --- | --- | --- | --- | --- | --- |
| 0 | 1 / 1 | chords-w06-tied | B-FPR | 10 / 3 | 0 / 0 | 0 / 0 |
| 2 | 1 / 1 | chords-w06-tied | B-FPR | 10 / 3 | 0 / 1 | 5 / 0 |
| 4 | 2 / 2 | chords-w06-tied | B-FPR | 10 / 4 | 0 / 5 | 15 / 0 |
| 6 | 4 / 4 | chords-w06-tied | B-FPR | 10 / 6 | 0 / 14 | 63 / 0 |
| 8 | 8 / 8 | chords-w06-tied | B-FPR | 10 / 8 | 0 / 27 | 255 / 0 |
| 10 | 11 / 16 | thinned-w06-tied | M-R | 10 / 10 | 1 / 26 | 1535 / 0 |

**Replayed prefixes only.**

No observed finalized rank profile at t≥12 reached 3/4.

| t | Kept / cap | Case | Arm | Bag size (order / stage) | Close / stage | Ones / twos masks |
| --- | --- | --- | --- | --- | --- | --- |
| 0 | 1 / 1 | chords-w06-tied | B-R | 10 / 3 | 0 / 0 | 0 / 0 |
| 2 | 1 / 1 | chords-w06-tied | B-R | 10 / 3 | 0 / 1 | 5 / 0 |
| 4 | 2 / 2 | chords-w06-tied | B-R | 10 / 4 | 0 / 5 | 15 / 0 |
| 6 | 4 / 4 | chords-w06-tied | B-R | 10 / 6 | 0 / 14 | 63 / 0 |
| 8 | 8 / 8 | chords-w06-tied | B-R | 10 / 8 | 0 / 27 | 255 / 0 |
| 10 | 16 / 16 | chords-w06-tied | M-FPR | 11 / 10 | 0 / 38 | 2559 / 0 |
| 12 | 21 / 32 | staggered-w06-tied | M-FPR | 12 / 12 | 0 / 35 | 4095 / 0 |

The cap applies inside one finalized degree profile in rank arms, not to raw profiles, the total bag, or the unfinalized cap boundary. The maximum cap ratio at t is chosen from a single actual profile. Bag size counts active vertices (path width is one less). This and matching endpoint count t are distinct from w.
