# 0021 results

**VERDICT: CLOSE THE LEAD.** No held-out pool reached the frozen lift bar against the matched controls. Zero unknown labels on all admitted graphs. The conditional symbolic and family-deletion tiers were not run.

| Pool | Admitted graphs | Matched control AP | Full AP | Fit ΔAP [95%] | Frozen bar |
|---|---:|---:|---:|---|---|
| id | 715 | 0.99735 | 0.99726 | -0.00008 [-0.00052, +0.00042] | NO |
| spokes | 707 | 0.99363 | 0.99318 | -0.00044 [-0.00153, +0.00055] | NO |
| new | 680 | 0.99605 | 0.95965 | -0.03640 [-0.04249, -0.03073] | NO |

**SOURCE.** ID, spokes, and second-novel are fresh constructions, not the previously revealed large pools. The fixed tie-count control lifts over plain 0019 controls by 0.01933, 0.03035 and 0.03519 AP respectively. In contrast, adding the fits does not help the matched control in ID or spokes, and worsens performance on the new twin/ring family. Fit-over-V1 by itself is a separate ablation, not a replacement for the matched control; see STATS.md.

**INFERENCE.** In this constructed small-n setting, a cheap enumeration of good tied candidate tours is the more useful control. It can be very near the AP ceiling even when it is not exact. This closes the **specified study lead**, not every possible use of fits at larger sizes or under a harder tie-count budget. The earlier 0019 lift used a different cohort and baseline; this is a strengthened comparison, not a byte-identical reproduction.

**SOURCE.** The same primary comparison for all three pools was fixed before test reveal. All original edges on these finite instances have exact labels. Per-pool size and construction, duplicate attrition, literal V1 domain coverage, exact-fibre classification floors, AP ceiling and uncertainty are in DATA.md and STATS.md. No project reserved holdout, integration, gate, exact-module edit, or result claim beyond this author study.
