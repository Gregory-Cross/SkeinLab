# Card 0025A: power and AP headroom

**SOURCE.** Same primary full_h4 vs matched_h4 comparison, five fixed salts, and three frozen pools. Only graphs with both observed target classes enter these paired AP means. The cube and exact original aggregate files matched the independent replay receipt; control, fit and paired means agree with the frozen scores. No model, split, bootstrap confidence interval or screen was changed. The complete per-salt numbers are in power-headroom25a.tsv.

**INFERENCE: sensitivity.** 45/45 cells have nonzero observed conditional paired variance. At a true +.01 AP lift, 25/45 are nominally at least 80% powered for a positive 95% lower limit alone. The full point-plus-interval screen cannot have 80% nominal power at exactly +.01 under the centered Normal approximation: the point hurdle alone caps nominal power at one half. 15/45 planning MDEs exceed the observed AP headroom; this is a ceiling diagnostic, not a hypothesis test.

**SOURCE: intervals, separate from power.** 20/45 original cellwise 95% upper bounds lie below +.01. This count does not convert the original intervals into simultaneous bounds. MDE is not a confidence upper bound.

## Worst planning MDE among the five salts in each cell

| Pool | Target | Both-class n | Worst salt | Fixed-gate MDE80 | 95% interval for measured Δ at that salt | Nominal significance-only power at true +.01 | Estimated total both-class n for significance-only 80% | Signed headroom fraction range over five salts |
|---|---|---:|---:|---:|---|---:|---:|---|
| id | excluded | 612 | 25001 | 0.0146 | [0.0368, 0.0557] | 48.4% | 1,304 | +28.6% to +31.1% |
| id | difficulty | 1199 | 25003 | 0.0102 | [0.0017, 0.0026] | 100.0% | 7 | +18.1% to +26.7% |
| id | optional | 354 | 25002 | 0.0125 | [0.0200, 0.0310] | 92.8% | 238 | +36.2% to +40.2% |
| annulus | excluded | 140 | 25005 | 0.0182 | [0.0162, 0.0389] | 33.8% | 463 | +52.8% to +57.7% |
| annulus | difficulty | 600 | 25001 | 0.0102 | [0.0001, 0.0010] | 100.0% | 4 | +9.6% to +17.1% |
| annulus | optional | 41 | 25001 | 0.0362 | [0.0535, 0.1057] | 11.8% | 537 | +51.0% to +54.9% |
| checkerboard | excluded | 483 | 25004 | 0.0218 | [-0.0200, 0.0087] | 24.9% | 2,301 | -6.0% to -2.9% |
| checkerboard | difficulty | 600 | 25002 | 0.0104 | [-0.0008, 0.0008] | 100.0% | 9 | -26.1% to -0.1% |
| checkerboard | optional | 323 | 25002 | 0.0129 | [0.0028, 0.0157] | 81.9% | 308 | +10.5% to +14.5% |

**Planning calculation.** With family×size fixed, the analytic conditional variance of the paired empirical bootstrap is the total within-stratum sum of squared AP differences about their stratum means divided by the square of the eligible graph count. Nominal Normal fixed-gate MDE80 = max(.01, z97.5×SE)+z80×SE. For significance-only sample-size planning the strata shares and within-stratum variability are held fixed; n counts graphs having both labels, not edge rows or total attempts. Zero empirical variance does not calibrate the population. Salts share test graphs, so these are cellwise diagnostics, not composite-screen power. The largest MDE is not an upper bound on an effect.

**Headroom.** Δ/(1−control AP) is evaluated on exactly the paired cohort in each salt, preserving negative values. A control AP of one leaves a zero denominator and the ratio is undefined. The ranges above summarize five dependent estimates, not confidence intervals.
