# Structural-fit feature implementation (author evidence only)

**SOURCE (fits.py):** The API sees only the symmetric nonnegative integer cost matrix, and optional native coordinates from an independently identified generator. No tour, optimum, label, held-out seed or certified elimination is an input. Rows are lexicographically ordered undirected edges. All returned values are finite; missing planar measurements carry an explicit applicability flag and zero placeholders. Float-based fits and learned thresholds are advisory, never certificates. Original endpoint ties and MST comparisons use integer ordering.

**SOURCE (fits.py):** Common feature groups use distances normalized by the positive raw edge median (fallback 1), predicted distance, signed/absolute residual, and graph-relative stress as appropriate. Each distance fit also includes fitted ranks and changes from raw ranks at both endpoints (strictly shorter incident edges, with numerical near-tie tolerance 10^-12 times max(1, largest fitted distance)). Endpoint summaries use unordered min/max. Angles use each endpoint's nearest original neighbor(s), excluding the other endpoint; all nearest ties are averaged. A validity fraction reports collapsed directions. This computed endpoint geometry is not an inference about optimal tours.

| Group | Construction and features | Cost per n-city instance |
|---|---|---|
| base | Original edge, exact incident rank/tie fractions, nearest-neighbor overlap, min/mean/max/SD endpoint summaries and size/scale/edge dispersion | O(n³) pair-rank broadcast; O(n³) transient booleans |
| mds | Full classical double-centered squared-distance eigensolve, positive-spectrum truncation in dimensions 1,2,3,4; negative energy, stress, edge residual and endpoint-angle summaries | O(n³), one eigensolve; O(n³) transient angle arrays |
| sphere | Cosine Gram matrix on a sphere for three radii (0.36,0.50,0.80 times max normalized extent); positive rank-3 truncation, unit-normalized rows, choose least observed geodesic stress; tangent endpoint cosines | 3 O(n³) eigensolves + O(n³) angle sweep |
| hyperbolic | Hyperboloid (two spatial plus one time coordinate). For three radii (0.35,0.70,1.40 times max extent), use two most-negative eigendirections of cosh Gram as the spatial coordinates, project onto positive time sheet; choose least geodesic stress; Lorentz tangent cosines | 3 O(n³) eigensolves + O(n³) angle sweep |
| additive_tree | Neighbor joining proposes the unrooted topology; SciPy NNLS fits all nonnegative edge lengths to the pair–path matrix, with reported clipped least-squares fallback if solver hits its iteration cap | O(n³) topology/design; O(n⁴) dense normal products worst-shape before active-set iterations; O(n³) design memory |
| mst | Deterministically tie-broken integer Kruskal; normalized path length, hops/direct-edge status, stress and residual | O(n² log n) sorting plus O(n²) tree walks |
| ultrametric | MST bottleneck gives single-link ultrametric; separate average-link cophenetic merge heights, stress and residuals for both | O(n²) bottlenecks shared with MST; O(n³) naive average-link scan |
| spectral | Dense positive Gaussian affinity (exponent clipped), normalized adjacency eigenvectors for up to three nonstationary two-step diffusion coordinates, graph Laplacian eigensolve for resistance, affinity/degree/gap; positive scalar fit to raw costs for each distance | 2 O(n³) eigensolves |
| planar | Native coordinates if supplied; otherwise noncollinear/no-duplicates 2D MDS surrogate only if relative RMSE ≤0.12 and no truncation eigenspace tie. Open-disk Gabriel margin and membership; one Qhull Delaunay triangulation and applicability flags | O(n³) Gabriel comparisons; typical O(n log n) geometric triangulation, not promised for degenerate input |

**INFERENCE:** MDS is a classical strain solution, not globally optimal raw-distance stress. Sphere/hyperboloid methods give concrete valid finite-domain geometric realizations but only radius-grid spectral approximations, not globally optimal fits. Neighbor joining fixes the topology; NNLS minimizes squared residuals only on that topology. Resistance/diffusion are weighted-graph proxies, not Euclidean geometry of the input. A cocircular Delaunay result gives one triangulation (not a unique graph without a tie convention); an MDS-surrogate edge is not evidence about coordinates the generator never disclosed. Degenerate eigenspaces and MST/NJ ties can depend on canonical city order, so predictive findings are restricted to the frozen representation. Applicability flags, stratified summaries and per-family elapsed nanoseconds are needed rather than treating unavailable values as a failed fit.

**SOURCE (timings argument):** elapsed nanoseconds accumulate separately for all nine groups. They include feature assembly, do not include LP/1-tree controls or learners, and charge unavailable planar guards to the planar bucket. They are wall-time measurements, not operation counts.

## Measured fit costs

**SOURCE (census logs).** Nanosecond clocks converted to seconds. Costs include feature assembly and are not elapsed end-to-end runtime. 157 fit/base columns, in addition to 16 fixed control columns.

| Block | Public | Concealed | Constructed |
|---|---:|---:|---:|
| additive_tree | 1.801 | 0.453 | 0.169 |
| base | 0.914 | 0.239 | 0.101 |
| hyperbolic | 0.734 | 0.183 | 0.083 |
| mds | 2.024 | 0.513 | 0.222 |
| mst | 0.463 | 0.118 | 0.047 |
| planar | 0.392 | 0.123 | 0.040 |
| spectral | 0.717 | 0.172 | 0.082 |
| sphere | 0.904 | 0.225 | 0.104 |
| ultrametric | 1.007 | 0.258 | 0.110 |
