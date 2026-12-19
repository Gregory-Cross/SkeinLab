# Card 0018: fits at scale

**VERDICT: No fit lift met the prespecified bar on either target.** Symbolic proof search was not triggered. The inexact side study is reported separately; it makes no deletion claim.

**SOURCE (DATA.md, TOOLS.md).** Concorde + QSopt_ex from source; generated 50–200-city complete symmetric costs. The same independently replayed exact certificates produced exclusion labels; a reported optimum gives a feasible incumbent and positive membership labels for its edges only. Unproved edges are unknown, not predicted negatives. Data and model commits precede seed reveal.

| Pool | n | Retained / exact solved | Total edges solved | Certified excluded | In reference optimum | Unknown | Unknown share | Cheap open |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| dev | 50 | 30 / 30 | 36,750 | 33,261 | 1,500 | 1,989 | 5.41% | 3,575 |
| dev | 100 | 30 / 27 | 133,650 | 124,888 | 2,700 | 6,062 | 4.54% | 8,864 |
| dev | 150 | 30 / 30 | 335,250 | 316,856 | 4,500 | 13,894 | 4.14% | 18,510 |
| dev | 200 | 30 / 26 | 517,400 | 486,476 | 5,200 | 25,724 | 4.97% | 31,026 |
| secret | 50 | 10 / 10 | 12,250 | 11,182 | 500 | 568 | 4.64% | 1,089 |
| secret | 100 | 10 / 10 | 49,500 | 45,974 | 1,000 | 2,526 | 5.10% | 3,563 |
| secret | 150 | 10 / 10 | 111,750 | 104,078 | 1,500 | 6,172 | 5.52% | 7,711 |
| secret | 200 | 10 / 9 | 179,100 | 168,564 | 1,800 | 8,736 | 4.88% | 10,572 |

**SOURCE.** Across exactly solved instances, 1,291,279 checked exclusions, 18,700 edges in one reported optimum and 65,671 unknown. First-credit checker rungs: cheap_hk 534, cheap_lp 1,290,206, forced_g 10, forced_hk 40, forced_p 25, forced_s 464.
**SOURCE: Unlabelled instances.** 8 retentions not solved to a verified optimum. See the per-instance archive for reasons; they are absent from model evaluation and cutoff denominators.

**SOURCE: Defensive audit.** 8 recorded fatal abort diagnostics. No affected full problem supplied any labels. Independently tight root LP/1-tree certificates prove 10 Concorde incumbents optimal without trusting search. Alternative DFS audit for multi-node successful solves is listed separately (same solver build).

## What the data does and does not show

**INFERENCE.** Proof difficulty here means failure of a specified cheap certificate, not inherent TSP difficulty. The features omit the incumbent and its threshold, so the metric compares prediction without proof authority. Very high exclusion AP can coexist with poor knowledge on the cheap-open edges: easy certified edges dominate the labelled sample. The cheap-open sensitivity gives that denominator explicitly.

**INFERENCE.** This discovery holdout is reproducibly hash-bound, not independently custodied. Unknown-label selection and varied fit approximations limit generalization. A fit is not a proof, and a reduced-graph run can only reveal what survived the heuristic deletion.

**SOURCE: Inexact.** At k=6, an optimum is known to survive on 32/39 (model), 31/39 (alpha), 10/39 (nearest). See INEXACT.md for k=12 and 24, retained edge counts, and finite gaps. High conditional exclusion AP is not a guarantee of optimum preservation at a sparse cutoff.

The eight unsolved full problems account for 114,350 additional wholly unlabelled edges (no scoring use). Including these yields 180,021 unclassified edges across the 160 scheduled problems; the table above separates genuinely unresolved edges from wholly unsolved problems.
