# Card 0065 finite-check freeze

**SOURCE.** Work and freeze clocks are in `START.utc` and `FREEZE.utc`. This is the fixed close-(0,1), four-ring family of Card 0059 at c20ca78e80d922fc1e6cec784f9c115fe9d08cfd, never a rerun of a cut selector. The strict universe is exactly the prefix edge subsets that join the forced suffix to a Hamiltonian cycle. No inexact intermediary is permitted.

**PROPOSED before the runs.** Implement a new row-by-row degree census of completed edge sets with mandatory and forbidden suffix bits, followed by a connectedness check. A pair of distinct accepted masks is a neighbor if and only if its symmetric difference is a simple alternating cycle of winding number ±1. First reproduce 0059 at six and eight ports as controls. The only new finite widths are 12 and 14.

**PROPOSED frozen budgets per width.** Cap the degree census at 2,000,000 entered row states and the move graph at 50,000,000 opposite-parity pair inspections. If either cap is reached before exhausting its search, report CAPPED with its stage and partial work, never a component count for that incomplete stage. No escalation of either cap. Use one deterministic serial run. A finite positive result is exact only at its completed width and is not a proof of the all-width claim.

**PROPOSED prediction.** Both widths connect, and their shortest sufficient maximum toggle lengths grow with the circumference. A disconnection would be an exact counterexample only if the entire cover and pair census exhausts. An all-width theorem needs a separate proof, not extrapolation. The established parity obstruction does not require the positive connectivity statement.
