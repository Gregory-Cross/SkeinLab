# Backward search, 0024 Part B

**Verdict: 14 checked near-miss records, no sound-family refutation.** The frozen seven-anchor neighborhood admitted 488 one-cost edits, 140 protected and 348 excluded at the marked arcs. Inapplicable bounded subroutines are not counted as scored. All positive offers were checked; no protected edge was cut. Scores compare only within a family. For exact margins, zero means the strict condition ties. For repair codes the numbers are ordinal, not amounts of cost.

| Family | Arms scored | Protected scored | Checked cuts on excluded cases | Best protected score | Anchor and edit | Forced / avoid |
|---|---:|---:|---:|---:|---|---|
| B13 | 488 | 140 | 143 | -1 | 0017-direction_gap_D c(1,2) +1 | 9 / 9 |
| G15-degree | 488 | 140 | 208 | 0 | 0013-B-only c(0,1) -1 | 20 / 20 |
| H16-cold-1tree | 488 | 140 | 208 | 0 | 0013-B-only c(0,1) -1 | 20 / 20 |
| L16-conditioned-root | 488 | 140 | 121 | 0 | 0013-B-only c(0,1) -1 | 20 / 20 |
| O17 | 488 | 140 | 161 | 0 | 0013-B-only c(0,1) -1 | 20 / 20 |
| P15-restricted-parity | 488 | 140 | 231 | 0 | 0013-B-only c(0,1) -1 | 20 / 20 |
| Q13-cut | 481 | 140 | 1 | -1 | 0013-B-only c(0,1) -1 | 20 / 20 |
| Q13-leaf | 487 | 140 | 7 | -1 | 0012-shortcut-75 c(0,1) +2 | 23 / 23 |
| Q13-reach | 488 | 140 | 8 | 0 | 0012-shortcut-75 c(0,1) +2 | 23 / 23 |
| RB14 | 345 | 140 | 33 | -1 | 0017-direction_gap_D c(0,1) -1 | 8 / 8 |
| RD14 | 480 | 140 | 81 | -1 | 0012-shortcut-75 c(0,1) +2 | 23 / 23 |
| S15-subtour | 488 | 140 | 208 | 0 | 0013-B-only c(0,1) -1 | 20 / 20 |
| T15-zero-1tree | 488 | 140 | 43 | 0 | 0015-parity-prism c(0,4) -1 | 4 / 4 |
| X12 | 488 | 140 | 2 | 0 | 0012-shortcut-75 c(0,1) +2 | 23 / 23 |

**SOURCE — exactness and selection.** Each kept row has the edited original matrix, targeted undirected edge, exact forced/avoid values plus repriced witnesses, and independent library replay. The incumbent is independently proved optimal for this diagnostic; it was not handed to a claimed label-blind pipeline. The forced LP duals and weighted forced 1-trees were verified even when a bound tied or was too weak. The F16 exhaustive fallback comparator is the exact forced optimum itself; its protected threshold is forced=OPT by these labels, and any previously checked tie trap remains a trap.

**INFERENCE — limited scope.** A positive certificate on an excluded edge is a valid witness, not a refutation. The nearest witnesses reported are selected across exactly the documented perturbations, not across arbitrary matrices or wider proof grammars. The 0014 repair ordinals reflect the pinned proposer rather than completeness of every possible repair. The conditional-root dual and zero/cold 1-trees are recomputed on edited costs rather than carrying archived penalties or seed cuts. No full 0016 ordered pipeline benchmark, no unrestricted comb search, and no held-out study was run here.

**SOURCE — boundary and caps.** Fourteen family-specific records represent five distinct matrix/target points. All are optional targets at exact forced=avoid, not fourteen independent phenomena. The five searched rational optimization variants (degree, subtour, restricted parity, root-dual donor and cold 1-tree) returned their native optimal status on all 488 cases; no pivot, subtour, parity, or tree budget stopped a run. 'Optimal' on restricted parity means no move found by that named separator, not the full parity/comb relaxation.
