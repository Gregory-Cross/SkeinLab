# Card 0025 fit catalogue

**SOURCE.** No main-effect screening. Every full model takes all 1000 input columns; legacy duplicate or constant values stay present with documented conditioning. Stable 1000-column names are in SCHEMA.json.

| Block | Main columns | Definition and cap |
|---|---:|---|
| 0017 | 157 | Native emitter, not just the 155 ranked candidates. Older MDS, sphere/hyperboloid, additive/MST and ultrametric, raw/tie and proximity. |
| 0018 geometry | 203 | Metric/manifold MDS, Isomap, ℓ1/∞, sphere, hyperboloid, periodic/product fits, observed residuals, guards. |
| 0018 graph | 67 | Topology, rank, proximity and graph quantities (with caps). |
| 0018 structure | 84 | Feasible labelled-order cone fits, additive-tree, MST and link-tree descriptions. |
| 0019 | 404 | Pinned maximal native emitter, full 0019 method set including explicit 1–16 dimensions, topology, OT/Steiner/matroid and selected graph summaries. |
| Controls | 20 | Pinned checked LP/1-tree and numerical relaxation summaries, original costs and ranks. No incumbent-derived edge-level margin. |
| Whole graph | 65 | Distribution, triangle slacks, dimension estimates, MDS distortion, normalized Laplacian, kNN closure, global or sampled Gromov δ, hull, verified UB-to-LB gaps, true screen rate, NN and near-tour heuristic counts, full H0 and landmark H1/H2. Handled unavailable quantities are flagged. |

**SOURCE (prior scope correction).** 0017's ranker uses up to 24 of 155 eligible fits and 12 interactions. 0018's full_boost and full_ridge see all 378 input mains (354 fits +24 controls); only its explicit interaction search is separately capped. 0019 likewise includes all-main variants. No claim that the 0017 main-effect cap affected those full-main arms.

**SOURCE.** Exact mathematical inputs: integer costs, exact subset-DP labels and independently certified cheap bound replay. Geometry, fit numerics and regression are author-side floating-point advice only. Verified incumbent gaps use a feasible cost, never the exact optimum; near-tour count is distinct outputs within the short capped heuristic search's own 1% band. It is not an optimum count. Whole graph summary costs include collection and numerical front-end; they do not count label DP. Code names give exact boundaries and raw timing breakdown.

**SOURCE.** Full rank-4 model covers 499,500 pairwise products and 60,775 extra graph×edge products without a univariate cap, via the fixed low-rank interaction program; rank 8 is a declared sensitivity. Main ridge slopes are locked and structurally nonzero (explicit small anchor for exact zeros); gating attenuates weak-parent interactions, not elimination. This is not a claim of an unrestricted optimal hierarchical lasso or free coefficient per pair.

Median costs by every measured pool/family/n and timed feature block: [FEATURE-COSTS.csv](logs/FEATURE-COSTS.csv). Times include shared-machine load and are not serial complexity claims. Constraint, eigenspace and cardinality caps were not tuned against labels.

[MODEL-DIAGNOSTICS.csv](logs/MODEL-DIAGNOSTICS.csv) gives actual model costs and optimizer convergence flags. A capped fit is an evaluated fixed-budget model, not evidence that that model class was globally optimized.
SOURCE. The full family×n feature-block costs are retained in the private addendum replay. They are author timings, not exact invariants.
