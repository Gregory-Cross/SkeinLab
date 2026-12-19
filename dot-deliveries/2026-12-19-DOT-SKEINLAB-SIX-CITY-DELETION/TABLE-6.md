# Six-city marked prism: complete direct-deletion table

SOURCE · Replay from verify55.py.txt. The nonzero prism entries are ones at 03,14,25 and halves on 012 and 345. Only the unit spoke orbit (3 edges) can be a mark; the half-triangle and absent orbits cannot satisfy the forced row. Mark 03 represents the unit orbit. Tours start at 0, then 3, and close at 0. Each gain column removes mark 03 and one of the three possible disjoint tour edges; the stated move is strict only when its gain is positive. The control is the weaker 0038 metric.

| Marked tour | Gain 1 (>0) | Gain 2 (>0) | Gain 3 (>0) | 0038 control best direct gain |
|---|---|---|---|---:|
| 031245 | c03 + c12 − c01 − c23 | c03 + c24 − c02 − c34 | c03 + c45 − c04 − c35 | 1 |
| 031254 | c03 + c12 − c01 − c23 | c03 + c25 − c02 − c35 | c03 + c45 − c05 − c34 | -5 |
| 031425 | c03 + c14 − c01 − c34 | c03 + c24 − c04 − c23 | c03 + c25 − c02 − c35 | -7 |
| 031452 | c03 + c14 − c01 − c34 | c03 + c45 − c04 − c35 | c03 + c25 − c05 − c23 | -5 |
| 031524 | c03 + c15 − c01 − c35 | c03 + c25 − c05 − c23 | c03 + c24 − c02 − c34 | 1 |
| 031542 | c03 + c15 − c01 − c35 | c03 + c45 − c05 − c34 | c03 + c24 − c04 − c23 | 1 |
| 032145 | c03 + c12 − c02 − c13 | c03 + c14 − c01 − c34 | c03 + c45 − c04 − c35 | -5 |
| 032154 | c03 + c12 − c02 − c13 | c03 + c15 − c01 − c35 | c03 + c45 − c05 − c34 | 1 |
| 032415 | c03 + c24 − c02 − c34 | c03 + c14 − c04 − c13 | c03 + c15 − c01 − c35 | 1 |
| 032451 | c03 + c24 − c02 − c34 | c03 + c45 − c04 − c35 | c03 + c15 − c05 − c13 | 1 |
| 032514 | c03 + c25 − c02 − c35 | c03 + c15 − c05 − c13 | c03 + c14 − c01 − c34 | -7 |
| 032541 | c03 + c25 − c02 − c35 | c03 + c45 − c05 − c34 | c03 + c14 − c04 − c13 | -5 |
| 034125 | c03 + c14 − c04 − c13 | c03 + c12 − c01 − c23 | c03 + c25 − c02 − c35 | -5 |
| 034152 | c03 + c14 − c04 − c13 | c03 + c15 − c01 − c35 | c03 + c25 − c05 − c23 | 1 |
| 034215 | c03 + c24 − c04 − c23 | c03 + c12 − c02 − c13 | c03 + c15 − c01 − c35 | 1 |
| 034251 | c03 + c24 − c04 − c23 | c03 + c25 − c02 − c35 | c03 + c15 − c05 − c13 | -7 |
| 034512 | c03 + c45 − c04 − c35 | c03 + c15 − c05 − c13 | c03 + c12 − c01 − c23 | -5 |
| 034521 | c03 + c45 − c04 − c35 | c03 + c25 − c05 − c23 | c03 + c12 − c02 − c13 | -5 |
| 035124 | c03 + c15 − c05 − c13 | c03 + c12 − c01 − c23 | c03 + c24 − c02 − c34 | 1 |
| 035142 | c03 + c15 − c05 − c13 | c03 + c14 − c01 − c34 | c03 + c24 − c04 − c23 | -7 |
| 035214 | c03 + c25 − c05 − c23 | c03 + c12 − c02 − c13 | c03 + c14 − c01 − c34 | -5 |
| 035241 | c03 + c25 − c05 − c23 | c03 + c24 − c02 − c34 | c03 + c14 − c04 − c13 | 1 |
| 035412 | c03 + c45 − c05 − c34 | c03 + c14 − c04 − c13 | c03 + c12 − c01 − c23 | -5 |
| 035421 | c03 + c45 − c05 − c34 | c03 + c24 − c04 − c23 | c03 + c12 − c02 − c13 | -5 |
