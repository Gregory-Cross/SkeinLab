# Verdict: no material incremental fit gain cleared the frozen gate

**SOURCE.** Neither primary target passed in any of the five common salts on both ID and Annulus. No symbolic rules were opened, proposed from fresh data or tried. The independent replay checked 75 fitted arms, 13,014 fresh graphs, 748,465 exact edge rows, 152,649 aggregate statistics and 2,928,150 per-instance score fields.

**SOURCE.** The primary estimand is the mean of within-graph AP over both-class graphs. The confirmatory contrast is CTSF minus CTS: fitted structures added to the same controls, tie features and inexpensive structural features.

| Gate pool and target | Median gain | Largest salt-specific 95% upper bound | Headroom at CTS |
|---|---:|---:|---:|
| ID exclusion | +.00136 | +.00572 | .03029–.03256 |
| ID optional vs required | +.00006 | +.00134 | .00651–.00673 |
| Annulus exclusion | +.00079 | +.00157 | .00572–.00599 |
| Annulus optional vs required | −.00001 | +.00114 | .00722–.00758 |

These are separate per-salt intervals, not simultaneous intervals. All gains are absolute AP. The additive +.01 hurdle was reachable on ID exclusion and was not met; it was unreachable on the three other rows at the observed baseline AP. This is not a claim that smaller effects are absent.

**SOURCE.** On ID exclusion, CT scored .96393 median graph AP; adding F alone (CTF) gave .96746, adding cheap S alone (CTS) .96803, and adding both (CTSF) .96956. These arm medians need not subtract to the median of the paired contrast. Exact-duplicate matching changed neither gating result; all differences from full were at most .00051 for the two targets on both gating pools. At most three fit slots had an exact trained alias in another block; there were none to S or T. This rules out a simple exact-copy explanation for the full result, not redundancy between nonidentical features.

**SOURCE.** Descriptive ripple gains were small and positive across salts (+.00275 median exclusion, +.00245 optional/required); neither reached +.01. Checkerboard did not replicate either contrast, and its X interval leaves some +.01 effects unresolved. Annulus optional/required pooled AP improved by +.00584 to +.00834 although the primary within-graph ranking barely changed. Proof difficulty was secondary and did not materially improve. Shuffled targets, every arm, both AP estimands, per-instance AP, and the size/family comparisons are in [STATS](STATS.md) and [the replay guide](REPLAY.md).

**INFERENCE.** Close the broad attribution lead for this locked finite-budget learner and these pools. Card 0025 used a different learner and none of these arms switches T off. This result does not identify which features caused 0025's gains or settle whether another optimizer or nonlinear learner would extract useful fit signal. All 30 full/duplicate full refits hit the frozen iteration cap; the comparison is between reproducible algorithms under that budget, not converged ridge optima.

**SOURCE.** Vertex potentials left all tour labels invariant but did not leave the original feature- or screen behavior invariant. The shifted response is the full model versus CT, not incremental F after S; see [SHIFT](SHIFT.md). All 154,965 protected edges stayed protected in both cheap screens.
