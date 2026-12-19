# Certified error floors for fixed observations

**INFERENCE.** For multiclass fibre C, every deterministic rule is wrong on at least |C|−max_y count(C,y) of its points. Summing gives the sharp finite empirical lower bound; no hypothetical generalization and no need to choose a regression algorithm. The point census counts each labelled matrix–marked-edge occurrence; isomorphic labels repeat under that declared measure. Exact observations use verified rational tuples, never a tolerance.

| n and scope | Observations | V0 minimum errors | V1 minimum errors |
|---|---:|---:|---:|
| 4 / all | 60 | 0 | 0 |
| 4 / cheap | 48 | 0 | 0 |
| 5 / all | 2,180 | 120 | 16 |
| 5 / cheap | 1,510 | 120 | 16 |
| 6 / all | 151,170 | 15,960 | 9,848 |
| 6 / cheap | 94,695 | 15,960 | 9,848 |
| Total / all | 153,410 | 16,080 (10.482%) | 9,864 (6.430%) |
| Total / cheap | 96,253 | 16,080 (16.706%) | 9,864 (10.248%) |

**SOURCE.** In this restricted atlas LP+fixed 1-tree discard every cost-two edge against U=n, and discard no cost-one edge under strict comparison. Thus the cheap column is the exact cheap-open cohort for those chosen bounds. It is not the 0018/0019 measured holdout cohort.

## Observed errors on a matched fresh small-n evaluation

| Vocabulary | Held-back edges | Exact unavoidable errors | Fixed logistic errors | Fixed shallow tree errors |
|---|---:|---:|---:|---:|
| V0 | 651 | 11 | 13 | 20 |
| V1 | 651 | 2 | 13 | 20 |

**SOURCE.** 179 training and 86 held-back small matrices, grouped by a conservative relabelling-invariant fingerprint before fitting; same labelled cost-one test population of 651 edges in every column. These actual errors are not the n4–6 exhaustive floor and are not comparable to card 0018's AP. Exact collision grouping on the test rows intentionally uses the known labels only to calculate the lower bound; those labels are not fit data.

## Same-census held-back regression comparison

**SOURCE (logs/census-floor.json).** Separately, prehashed labelled matrix thinning and conservative fingerprint grouping of the exhaustive census gave 479 training matrices, 128 evaluation matrices and 1,920 all-edge evaluation points. V0: floor 118 errors, logistic 162, shallow tree 292. V1: floor 42, logistic 175, shallow tree 308. The lower information ceiling in V1 is not a guarantee that a fitted model improves.

## Secondary ceiling for safe exclusion

**INFERENCE.** A zero-false-exclusion F-only rule on a fully labelled finite cohort must abstain on every fibre containing an optional or required edge. The optimistic empirical upper bound on recall is the number of true excluded points in all-E fibres divided by all true excluded points. Opposite labels O/R alone do not obstruct binary exclusion, and the fraction confers no safety beyond these verified points.

**SOURCE.** On the full census: V0 64,618/71,938 = 89.825%, V1 66,487/71,938 = 92.423%. On cheap-open points: V0 7,461/14,781 = 50.477%, V1 9,330/14,781 = 63.122%. Incomplete labels cannot demonstrate a pure fibre. These are upper bounds for the cohort's exact V0/V1, not theorem guarantees for pruning new inputs.
