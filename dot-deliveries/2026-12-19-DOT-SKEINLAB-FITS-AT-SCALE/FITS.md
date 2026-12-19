# Fit catalogue and measured costs

Full definitions: [metric/manifold fits](METHOD-GEOMETRY.md), [proximity, topology and graph fits](METHOD-GRAPH.md), [solvable cones and trees](METHOD-STRUCT.md), [relaxation controls](METHOD-BOUNDS.md). All fit calculations are advisory and floating point. No fit artifacts entered SkeinLab exact modules.

**SOURCE.** Fixed columns by model block: additive_tree: 10, control: 24, curvature: 9, cylinder: 8, demidenko: 15, hyperbolic: 24, hyperdelta: 5, isomap: 41, kalmanson: 15, l1: 18, linf: 18, mds: 47, mst: 11, product: 15, proximity: 27, rips: 17, spectralgraph: 9, sphere: 24, supnick: 15, torus: 8, ultrametric: 18.

Median wall-clock milliseconds per instance with parallel workers; includes computation and column construction. Do not interpret these as serial benchmark speedups.

| Block | n=50 | n=100 | n=150 | n=200 |
|---|---:|---:|---:|---:|
| additive_tree | 17.07 | 34.81 | 67.71 | 111.78 |
| curvature | 3.47 | 6.46 | 9.36 | 13.62 |
| cylinder | 1.53 | 4.72 | 9.84 | 16.65 |
| demidenko | 199.59 | 8.17 | 11.31 | 18.82 |
| hyperbolic | 3.99 | 10.82 | 21.45 | 37.61 |
| hyperdelta | 2.22 | 7.80 | 14.28 | 26.44 |
| isomap | 4.95 | 13.66 | 27.38 | 45.47 |
| kalmanson | 85.69 | 3.53 | 6.18 | 9.23 |
| l1 | 2.71 | 7.49 | 14.62 | 25.70 |
| linf | 1.56 | 4.20 | 8.44 | 13.64 |
| mds | 7.01 | 18.70 | 35.30 | 63.81 |
| mst | 4.05 | 14.52 | 24.00 | 42.71 |
| ordered_cones_ordering | 0.33 | 0.28 | 0.31 | 0.33 |
| product | 1.74 | 4.63 | 9.28 | 16.10 |
| proximity | 13.04 | 91.14 | 263.40 | 645.81 |
| rips | 5.60 | 27.18 | 62.13 | 123.98 |
| spectralgraph | 1.63 | 4.72 | 10.12 | 18.29 |
| sphere | 4.30 | 10.97 | 21.80 | 36.56 |
| supnick | 108.33 | 3.69 | 6.30 | 10.20 |
| torus | 3.04 | 9.91 | 21.31 | 37.21 |
| ultrametric | 1.85 | 3.59 | 5.90 | 8.29 |

| Guard / completion | n=50 | n=100 | n=150 | n=200 |
|---|---:|---:|---:|---:|
| demidenko__lp_success | 40/40 | 0/37 | 0/40 | 0/35 |
| kalmanson__lp_success | 40/40 | 0/37 | 0/40 | 0/35 |
| proximity__planar_available | 24/40 | 23/37 | 24/40 | 23/35 |
| rips__h1_complete | 40/40 | 37/37 | 32/40 | 23/35 |
| supnick__lp_success | 40/40 | 0/37 | 0/40 | 0/35 |

**SOURCE.** Full fixed-order cone projection is capped at n≤64; its certified feasible reduced-basis alternative runs at all larger sizes, without claiming nearest projection. Rips H1 is right-censored when the deterministic stage/operation cap fires. Geometric proxies are disabled with explicit flags where applicability fails. All unused fits/diagnostics remain inert and separately described.
