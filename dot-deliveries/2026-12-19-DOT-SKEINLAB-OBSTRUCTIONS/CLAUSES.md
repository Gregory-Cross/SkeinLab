# Collision clauses for prospective feature sets

**INFERENCE.** For a stored opposing-label pair, at least one added coordinate must differ, otherwise any rule using old and new coordinates still returns one label twice. Conjunction across witnesses is necessary, not sufficient. A globally constant-per-instance statistic cannot split either of the same-matrix witnesses, regardless of precision.

| Witness | Does cheap common-neighbor count separate? | Does endpoint cheap-neighbor degree profile separate? | Does cheap 4-cycle support separate? |
|---|---|---|---|
| V0-OR | yes | yes | yes |
| V1-OR | no | yes | no |
| V0-EO | yes | no | yes |
| V0-ER | yes | yes | yes |
| V1-EO | no | yes | yes |
| V1-ER | no | yes | yes |

**PROPOSED next discriminator.** Archive masked oriented compatibility or conditional component/path constraints on the marked edge rather than only whole-instance fits. Recompute an exact signed separating companion on an original witness before accepting it as resolving the clause. This tests separability, not whether a classifier trained elsewhere actually uses the information. Quotient or coarsening variants that merge any checked pair inherit the obstruction. The V2 condition additionally requires a separation large enough for the nominated score margin and Lipschitz bound.
