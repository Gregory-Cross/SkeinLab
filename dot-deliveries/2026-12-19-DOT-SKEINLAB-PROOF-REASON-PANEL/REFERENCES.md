# Sources checked · Card 0073

## SkeinLab pins

**SOURCE** (accessed 2026-12-19; project report standing, no broader adoption implied):

- [0069, explanation and proof-reason proposal](https://github.com/Gregory-Cross/SkeinLab/blob/2c7ba457a57a5cb5d3c59b174c0ba50880b81a92/dot-deliveries/2026-12-19-DOT-SKEINLAB-OWNER-EXPLAINER/EXPLAINER.md). The proposed direction in the final “what is planned” recommendations.
- [0068, pinned strict local rules](https://github.com/Gregory-Cross/SkeinLab/blob/8c1880fc2d771b98f40e579aba27e17b5fdcca0d/dot-deliveries/2026-12-19-DOT-SKEINLAB-SAFE-LOCAL-RULE/REPORT.md); actual separately coded `star68.py.txt` and `check68.py.txt` beside it. JV and MAX3 precede this card.
- [0070, frozen public cost-only emitter](https://github.com/Gregory-Cross/SkeinLab/blob/db5b82a0cbcdc44622a45ee04a2e676cfe34a9ed/dot-deliveries/2026-12-19-DOT-SKEINLAB-NEW-KINDS-1/postimage/kinds70.py.txt). The exact same public runtime source emits all 33 additional columns. This study allocates polyhedral columns to its LP control before asking what tropical/algebraic add. It does not reuse any outcomes or row-level statistics table; all matrices are generated for Card 0073.
- [0071 done receipt](https://github.com/Gregory-Cross/SkeinLab/blob/dot/queue-receipts/queue-receipts/0071-new-kinds-2.done.json) was checked only for timing: 22:20:13 UTC, after the Card 0073 freeze and primary training. No features read from that branch.
- [0033, B2 round 2](https://github.com/Gregory-Cross/SkeinLab/blob/e9b2c88c583195f3ed526226c0f27a002175d35a/dot-deliveries/2026-12-19-DOT-SKEINLAB-B2-ROUND-2/REPORT.md). Prior forced-subtour checker and distinction between an empirical proposal and a checked exclusion.
- [0038, marked eight-city exact counterexample](https://github.com/Gregory-Cross/SkeinLab/blob/4860e4d650c31fb4b6d933124545caed54433b4e/dot-deliveries/2026-12-19-DOT-SKEINLAB-TWO-OPT-LP/PROOF.md#eight-city-integer-metric-witness). The historical metric, LP value and strict 2-opt covering proof. The new literal control replay adds a measured comb result on this same one graph.
- [0052, phase-B2 status map](https://github.com/Gregory-Cross/SkeinLab/blob/4a9753f7517fa2d93dedb6a5081a377482b04b87/dot-deliveries/2026-12-19-DOT-SKEINLAB-B2-STATUS-MAP/REPORT.md). This report is an evidence-map successor only in the area examined; it does not reread unrelated withheld data.

See [SOURCE_BINDINGS.json](SOURCE_BINDINGS.json) for pinned file-level Git blobs and exact byte digests for the three code dependencies.

## Primary methods

**SOURCE** (accessed 2026-12-19):

1. Michael Held and Richard M. Karp, 1970, *The Traveling-Salesman Problem and Minimum Spanning Trees*, Operations Research 18(6), pp. 1138–1162, [publisher and abstract](https://pubsonline.informs.org/doi/10.1287/opre.18.6.1138). Tours are degree-two 1-trees; reweighting by endpoint potentials preserves relative tour costs but changes the 1-tree relaxation. The fixed root/penalty pool here is much narrower than their optimized lower bound.
2. David Applegate, Robert Bixby, Vašek Chvátal and William Cook, 2003, *Implementing the Dantzig-Fulkerson-Johnson algorithm for large traveling salesman problems*, Mathematical Programming 97, 91–153, [author copy](https://www.math.uwaterloo.ca/~bico/papers/dfj_mathprog.pdf), subtour inequalities in §2, comb inequality (7), and reduced-cost pricing in §8. Original modern comb reference: Martin Grötschel and Manfred Padberg, 1979, *On the symmetric travelling salesman problem I: inequalities*, [author copy](https://www.zib.de/userpage/groetschel/pubnew/paper/groetschelpadberg1978.pdf). The three-tooth check here uses degree cuts and the standard disjoint crossing teeth, not a new class of inequalities.
3. William Cook, Keld Helsgaun, Stefan Hougardy, and Rasmus T. Schroeder, 2024, *Local elimination in the traveling salesman problem*, [publisher §1.1](https://link.springer.com/article/10.1007/s12532-024-00262-y). It describes the earlier Jonker–Volgenant logic: a marked tour must contain at least one covered witness edge and any such tour has a cheaper move. Here the literal small-panel X2/X3 and the inherited JV check differ from their larger elimination engine, and no general speed or novelty result is implied.
