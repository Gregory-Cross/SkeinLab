# Card 0019 fit implementation and scope

**Status: author feature library complete; not a certificate checker.** The only fit inputs are the original complete, symmetric, nonnegative integer cost matrix (supported n = 4–400, costs below 2^50), optional native 2D coordinates, and the indices to return. It cannot read edge labels, optimal tours, bound outcomes, partition data, or study files. Exported columns are finite float32 at lexicographic unordered edge indices or the requested subset in caller order; internal stages use integer and floating-point calculations as specified below. Three pinned code bodies from 0018 are imported. Every fit is a descriptive signal and **not** authority to remove an edge.

## Features and exactness

| Blocks | Construction and limitations |
|---|---|
| MDS, Isomap | Positive-spectrum classical MDS on the median-positive-cost scaled matrix (d=1–16), signed residuals per dimension, stresses at d=1,4,8,16, negative spectral mass, nearest-direction angle checks. Isomap uses the tie-inclusive 8-nearest-neighbour union with deterministic MST completion, weighted shortest paths and classical MDS with fitted scalar. This is neither stress-global-optimal MDS nor all Isomap neighbourhoods. |
| ℓ1, ℓ∞ | d=1–16 on two restricted coordinate systems: the MDS axes and distances to farthest-first landmarks. Ridge-stabilized nonnegative coordinate weights for ℓ1, scalar scaling for ℓ∞; compare the two candidates at each d and keep the least stress. No claim about optimal free coordinates. |
| Sphere, hyperboloid | d=1–16, radius in {0.35,0.55,0.85,1.30} times max(1, max scaled distance). Positive-spectral cosine Gram projection and row normalization for the sphere; negative eigencoordinates of cosh Gram and future-sheet unit norm for the hyperboloid. Select minimum residual stress within the grid; no global radius/coordinate optimum. |
| Torus, cylinder, products | Torus: 1–8 wrapped axes, flat ℓ2 distances. Cylinder: d=1–16 with up to eight periodic axes and linear remaining axes. Mixed products: d=1–16, up to eight one/two-axis factors alternating linear ℓ1 and periodic ℓ1 submetrics, combined with an ℓ2 product. All use one MDS chart, four period multipliers (0.85, 1.15, 1.55, 2.10) relative to coordinate ranges and a single least-squares distance scale. This does not exhaust products or partitions of coordinates. |
| Proximity, curvature, spectral graph, Gromov samples | From pinned card 0018 code: cost ranks, proximity supports including planar/geometric support where applicable, curvature surrogates, resistance/commute/diffusion and sampled four-point hyperbolicity. These are features of the admitted support or chart, not ambient graph equations or exact global hyperbolicity. |
| Uniform local transport | Two uniform supports: endpoint plus its first 4 or 8 nearest distinct neighbours (or every available neighbour at small n). The fixed-size assignment solves the finite transport model, normalized floating-point arithmetic; W1 if the supplied cost is a metric, assignment cost otherwise. Not arbitrary neighborhood weights, regularized/global OT or an exact-rational certificate. |
| Full and landmark topology | Full H0 comes from the exact cost filtration; full H1 produces observed/censored/unreached flags and n≤200 search flags, capped at 120,000 triangle/240,000 XOR work. Larger n has no full H1. Explicit farthest-first subcomplexes of up to 12/16 landmarks use exact F2 persistence through H2 (tetrahedra retained to kill H2); intervals are [birth,death), vertices begin at zero, ties face-first/lexicographic, and zero-duration pairs are not output. Landmark H2 is not full-instance H2. |
| Discrete collapse, Mapper | At three landmark filtration quantiles, exact counts for free edge–triangle then leaf vertex–edge collapses of the truncated 2-skeleton. Not a minimal Morse matching or a statement about the full complex. Mapper uses 4/6 overlapping intervals of the mean-cost lens, connected components of restricted kNN support, and nerve 1-skeleton summaries. Nerve graph cycle rank is not full-nerve H1. |
| Line and planar dual spectra | Weighted symmetric kNN incidence Gram BᵀB via BBᵀ = weighted degree + weighted adjacency, with an explicitly marked nonedge embedding extension. Not unweighted line graph Laplacian. Native planar Delaunay triangles form an interior face dual, with no exterior vertex; collinear/duplicate/missing geometry is marked unavailable, and the eigensummaries are numerical. |
| Exact small Steiner and cycle summaries | Floyd–Warshall integer shortest distances L on the original graph. For each target uv choose w minimizing L(u,w)+L(v,w), breaking ties lexicographically; report min over vertices z of L(u,z)+L(v,z)+L(w,z). This is the optimal original-graph three-terminal tree cost: any optimal tree has a terminal or internal branching point, and the union of the three shortest paths yields a connected subgraph costing no more than their sum. Terminal-MST slack compares two finite quantities. The exact Karp mean is only on a fixed cyclic-successor landmark digraph with unit denominator per arc; another feature checks minimum mean over triangles through uv. Neither is the unconstrained original ratio-cycle problem. Exact computation at source, rounded to float32 for scoring. |
| Matroid, submodular rank, base fit | Graphic and partition matroid marginal ranks and cardinalities computed exactly at the 25/50/75th cost thresholds; including an already-present edge leaves rank unchanged. Partition blocks are endpoint-pairs of four MDS axis-index bins with fixed local caps. Work on the graphic base polytope uses 12 Frank–Wolfe steps, exact discrete spanning tree oracle for ordered supplied numerical weights and a floating gradient. The feasible convex-combination distance and gap-derived lower estimate are numerical, not verified rational intervals. This is not optimization over arbitrary polymatroids. |
| Ordered cones and trees | Pinned 0018 Kalmanson, Supnick, Demidenko candidate matrices: fixed-order floating ℓ∞ LP at n≤64 with 4,000 pivots per fit, verified integer cone membership after rounding/repair; larger/capped fits use bounded feasible templates. Approximations are not best over permutations, and exact membership is not exact nearest-fit distance. MST path, single-link, average-link, and neighbour-joining/FISTA additive-tree candidates retained. |
| Van der Veen and pyramidal | Independently compute the fixed-order exact max violation r, lower bound r/4 on ℓ∞ error, and a feasible candidate (minimum error of constant off-diagonal and integer repair). Adding s·abs(i−j) to the (i,j) entry decreases each defining inequality violation by 2s, so s=⌈r/2⌉ suffices; integer membership is asserted. Exact pyramidal DP is used on this fit and separately to find the best **pyramidal** tour of the original in the chosen order. Lower/upper bounds for ordered VdV and a least feasible upper across explicit solved subclasses do not solve nearest arbitrary matrix admitting an optimal pyramidal tour. |
| Halin | One deterministic wheel candidate: min row-sum hub; geometric or MDS-angle order of the rim. A wheel is a Halin subfamily. Exact graph-restricted optimum chooses the least cost replacement of a rim edge by two hub spokes; integer shortest-path closure and its residual are separate. Not a nearest arbitrary Halin graph or metric closure TSP optimum. |
| Random projection and kernel controls | Gaussian projections of centered distance-row vectors at d=1,4,8,16, plus fixed 32-feature sinusoidal random Fourier map; seeded as 190231+n. Comparators, not nested tuning on test outcomes. |

Lexicographic city tie breaks, finite-grid selection and numerical eigenspaces are deterministic in the recorded software/thread configuration; a degeneracy may nevertheless change under vertex relabelling or another BLAS. Features built using global unlabelled geometry may depend on unselected edges; random features are independent of study labels, not permutation-invariant nulls. Residual sign is observed − fitted unless the descriptive feature name says otherwise. Timing bins measure author computation, not solver-grade complexity certificates; the timings parameter stores ns.

## Synthetic checks and resource smoke

test_fit19.py checks row projections/shape, finite equal and zero costs, input refusal, known square H1 and octahedron H2 bars, independent finite simple-cycle census for a Karp sample, and independent enumeration of Van der Veen violations. fit19-tests.log records the run. fit19-scale-smoke.log reports one synthetic deterministic rounded-Euclidean instance per size with up to 1,024 returned edges and one OpenBLAS thread. This is not benchmark evidence: n=50/100/200/300/400 wall times were 0.46/0.34/0.96/1.77/3.41 s, ending at cumulative process peak 279,524 KiB. Fit cost per benchmark family should come from subsequent measured runs, including dependence on selected-edge count.

## Primary mathematical sources

Sources accessed 2026-12-19 UTC. These support the underlying methods, not claims of predictive success here.

- Isomap: [Tenenbaum, de Silva and Langford, Science (2000)](https://pubmed.ncbi.nlm.nih.gov/11125149/).
- Persistence: [Edelsbrunner, Letscher and Zomorodian, Discrete & Computational Geometry (2002)](https://doi.org/10.1007/s00454-002-2885-2).
- Mapper: [Singh, Mémoli and Carlsson (2007)](https://diglib.eg.org/items/d4e204e8-5dd2-4b5d-bccd-5da3c4a1e925).
- Minimum mean cycle: [Karp, Discrete Mathematics 23 (1978), 309–311](https://www.sciencedirect.com/science/article/pii/0012365X78900110).
- Van der Veen defining inequality and pyramidal DP: [Deineko, Klinz and Woeginger, Operations Research Letters 55 (2024), §2](https://publications.rwth-aachen.de/record/991727/files/991727.pdf#page=3).
- Frank–Wolfe and its gap: [Jaggi, ICML (2013)](https://proceedings.mlr.press/v28/jaggi13.html).
- Random Fourier features: [Rahimi and Recht, NeurIPS (2007)](https://proceedings.neurips.cc/paper_files/paper/2007/file/013a006f03dbc5392effeb8f18fda755-Paper.pdf).

## Measured per-fit median wall time (milliseconds)

Cases with timings: n=50: 628, n=75: 30, n=100: 28, n=150: 30, n=200: 28, n=250: 23, n=300: 26, n=350: 20, n=400: 19.

Timing covers emitted columns, not every mathematical variant; computation may be skipped at a named cap. Workers share the machine. Comparisons across sizes also change family mix.

| Fit block | 50 | 75 | 100 | 150 | 200 | 250 | 300 | 350 | 400 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `additive_tree` | 16.42 (628) | 23.04 (30) | 36.31 (28) | 67.57 (30) | 118.18 (28) | 192.01 (23) | 268.39 (26) | 376.11 (20) | 512.79 (19) |
| `curvature` | 3.39 (628) | 4.84 (30) | 6.88 (28) | 9.53 (30) | 16.02 (28) | 22.37 (23) | 28.28 (26) | 36.31 (20) | 40.74 (19) |
| `cylinder19` | 3.67 (628) | 6.30 (30) | 11.55 (28) | 26.39 (30) | 47.83 (28) | 78.46 (23) | 108.34 (26) | 148.91 (20) | 193.00 (19) |
| `demidenko` | 138.42 (628) | 5.51 (30) | 8.51 (28) | 12.73 (30) | 23.90 (28) | 35.69 (23) | 45.01 (26) | 51.92 (20) | 78.65 (19) |
| `dual19` | 0.04 (628) | 0.03 (30) | 0.04 (28) | 0.04 (30) | 0.04 (28) | 0.04 (23) | 0.04 (26) | 0.04 (20) | 0.04 (19) |
| `halin19` | 0.55 (628) | 0.92 (30) | 1.61 (28) | 3.75 (30) | 9.12 (28) | 16.99 (23) | 28.18 (26) | 43.61 (20) | 63.12 (19) |
| `hyperbolic19` | 3.94 (628) | 6.40 (30) | 10.91 (28) | 22.16 (30) | 38.48 (28) | 59.71 (23) | 85.40 (26) | 111.46 (20) | 153.93 (19) |
| `hyperdelta` | 2.18 (628) | 4.57 (30) | 8.45 (28) | 17.27 (30) | 38.50 (28) | 65.53 (23) | 96.60 (26) | 133.29 (20) | 181.52 (19) |
| `isomap19` | 1.87 (628) | 3.19 (30) | 5.20 (28) | 11.17 (30) | 20.65 (28) | 39.76 (23) | 54.75 (26) | 78.14 (20) | 106.50 (19) |
| `kalmanson` | 66.44 (628) | 2.47 (30) | 3.65 (28) | 5.74 (30) | 10.17 (28) | 14.66 (23) | 19.20 (26) | 25.40 (20) | 31.29 (19) |
| `l1_19` | 1.68 (628) | 2.09 (30) | 3.13 (28) | 5.21 (30) | 9.31 (28) | 19.56 (23) | 19.36 (26) | 23.75 (20) | 30.47 (19) |
| `landmark_rips19` | 16.83 (628) | 16.47 (30) | 17.11 (28) | 16.84 (30) | 17.17 (28) | 17.64 (23) | 17.67 (26) | 13.29 (20) | 18.39 (19) |
| `line19` | 0.66 (628) | 0.89 (30) | 1.12 (28) | 1.73 (30) | 2.49 (28) | 3.50 (23) | 4.58 (26) | 5.93 (20) | 7.68 (19) |
| `linf19` | 0.79 (628) | 1.23 (30) | 1.95 (28) | 4.07 (30) | 7.25 (28) | 12.84 (23) | 17.71 (26) | 27.23 (20) | 40.67 (19) |
| `mapper19` | 1.86 (628) | 2.46 (30) | 2.94 (28) | 3.67 (30) | 4.63 (28) | 5.63 (23) | 6.66 (26) | 7.78 (20) | 8.48 (19) |
| `matroid19` | 4.61 (628) | 8.86 (30) | 16.70 (28) | 32.44 (30) | 59.75 (28) | 89.30 (23) | 132.01 (26) | 178.07 (20) | 231.06 (19) |
| `mds19` | 2.43 (628) | 3.51 (30) | 5.28 (28) | 8.74 (30) | 15.25 (28) | 24.52 (23) | 32.58 (26) | 50.39 (20) | 58.10 (19) |
| `morse19` | 1.98 (628) | 1.97 (30) | 2.03 (28) | 1.94 (30) | 1.96 (28) | 2.06 (23) | 2.03 (26) | 1.91 (20) | 1.96 (19) |
| `mst` | 3.94 (628) | 7.89 (30) | 13.84 (28) | 24.55 (30) | 56.81 (28) | 85.62 (23) | 110.14 (26) | 132.62 (20) | 215.12 (19) |
| `ordered_cones_ordering` | 0.40 (628) | 0.66 (30) | 1.03 (28) | 1.99 (30) | 3.64 (28) | 5.88 (23) | 7.19 (26) | 10.63 (20) | 15.30 (19) |
| `product19` | 7.94 (628) | 14.80 (30) | 26.31 (28) | 59.21 (30) | 102.27 (28) | 161.77 (23) | 236.70 (26) | 332.64 (20) | 436.27 (19) |
| `proximity` | 13.21 (628) | 21.42 (30) | 30.07 (28) | 42.18 (30) | 36.76 (28) | 18.36 (23) | 26.01 (26) | 95.81 (20) | 136.77 (19) |
| `pyramidal19` | 0.64 (628) | 1.02 (30) | 2.11 (28) | 3.27 (30) | 7.63 (28) | 11.88 (23) | 16.48 (26) | 22.26 (20) | 22.14 (19) |
| `random19_kernel19` | 0.77 (628) | 1.23 (30) | 2.91 (28) | 6.00 (30) | 11.55 (28) | 17.85 (23) | 22.39 (26) | 30.32 (20) | 42.28 (19) |
| `ratio19` | 0.54 (628) | 0.50 (30) | 0.55 (28) | 0.50 (30) | 0.56 (28) | 0.59 (23) | 0.64 (26) | 0.65 (20) | 0.69 (19) |
| `rips` | 5.23 (628) | 12.48 (30) | 26.00 (28) | 62.95 (30) | 96.05 (28) | 24.11 (23) | 32.60 (26) | 49.06 (20) | 58.00 (19) |
| `spectralgraph` | 1.61 (628) | 2.88 (30) | 4.93 (28) | 10.17 (30) | 20.22 (28) | 34.36 (23) | 53.42 (26) | 80.84 (20) | 125.61 (19) |
| `sphere19` | 7.39 (628) | 11.53 (30) | 19.68 (28) | 39.99 (30) | 78.23 (28) | 115.85 (23) | 147.55 (26) | 199.70 (20) | 275.22 (19) |
| `steiner19` | 1.21 (628) | 2.00 (30) | 3.07 (28) | 6.02 (30) | 11.00 (28) | 19.06 (23) | 31.09 (26) | 46.86 (20) | 66.86 (19) |
| `supnick` | 83.78 (628) | 2.56 (30) | 3.96 (28) | 6.53 (30) | 11.58 (28) | 16.78 (23) | 21.98 (26) | 26.69 (20) | 35.38 (19) |
| `torus19` | 2.62 (628) | 5.33 (30) | 9.89 (28) | 22.10 (30) | 43.14 (28) | 71.17 (23) | 92.20 (26) | 121.37 (20) | 166.70 (19) |
| `transport19` | 20.89 (628) | 26.15 (30) | 26.28 (28) | 26.17 (30) | 26.96 (28) | 27.14 (23) | 27.10 (26) | 28.40 (20) | 27.74 (19) |
| `ultrametric` | 1.83 (628) | 2.63 (30) | 3.63 (28) | 5.45 (30) | 9.42 (28) | 13.72 (23) | 19.07 (26) | 24.19 (20) | 28.20 (19) |
| `vanderveen19` | 1.99 (628) | 3.02 (30) | 5.15 (28) | 9.49 (30) | 18.39 (28) | 29.42 (23) | 41.21 (26) | 55.15 (20) | 70.77 (19) |

Cells show median and case count. The source table above distinguishes exact subproblems, capped computations, and proxies for unrestricted fits.
