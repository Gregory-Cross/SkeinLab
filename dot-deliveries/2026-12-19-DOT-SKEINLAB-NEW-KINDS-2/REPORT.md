# Card 0071 · Four cost-only kinds on the same development bench

**SEALED · SOURCE. Landscape is the only added kind that clears the frozen bar.** The old catalogue scores **0.90551** mean per-graph AP. Fixed-budget local-search landscape statistics raise it to **0.95796**: **+0.05245** AP, **55.5%** of available headroom, paired 95% band **[+0.04294, +0.06193]**. Proximity, symmetry and distance-to-class did not clear the bar. All 70 emitted columns together scored **0.95747**. This is development-only advice about the order of proof attempts, not a new safe-deletion rule or out-of-family result.

## Frozen evidence and fair comparison

**SOURCE.** Independently regenerated the public 0025 cost-only roster: **6,360** graphs and **375,180** canonical edge rows. All case keys/ranges and the frozen graph-level split matched the sealed 0070 shared W0 bench; the original 1,000-column array and targets matched the historical published SHA-256. The main comparison uses 6,240 graphs at n=8,10,12,14; 120 n=16/18 stretch graphs supply feature time/coverage only. Of the main frozen split, 2,576 fit graphs (57,058 open rows) and **607 comparison graphs (13,660 open rows, 4,934 E)** have both outcome classes. Closed-by-cheap-screen rows and one-class graphs do not count in that AP. Nothing is scored on a held-out pool. Cost-only statistics were sealed before admitting any truth into a separate scoring process.

**SOURCE.** Identical weighted-squared ridge (lambda 0.01), graph-equal weighting, train-only conditioning and old-first exact aliases per arm. Mean per-graph AP uses true tie groups, not pooled edge ranking. The 10%-of-headroom bar means **+0.00945** raw AP with a positive lower bound. Estimates below use 2,000 paired, graph-stratified bootstrap resamples on one development split, with fits held fixed. These are descriptive intervals, not simultaneous tests or external validation. An all-tied score receives within-graph prevalence; the fixed label shuffle gives **0.429** on old and **0.430** on old + landscape, not the real AP.

## Incremental performance against the old catalogue

**SOURCE.** Each arm below adds the named kind or family to the same old baseline. No selection or refitting in response to comparison outcomes. “Pass” refers to the fixed development gate, not soundness. See SCORES.csv for unrounded values, all shuffles and model checks.

| Addition | AP | Δ AP | 95% paired Δ band | Headroom | Pass? |
|---|---:|---:|---:|---:|:---:|
| Old 1,000 (reference) | 0.90551 | +0.00000 | [+0.00000, +0.00000] | +0.0% | reference |
| Kind: proximity | 0.90419 | -0.00133 | [-0.00343, +0.00079] | -1.4% | no |
| Kind: landscape | 0.95796 | +0.05245 | [+0.04294, +0.06193] | +55.5% | yes |
| Kind: symmetry | 0.90507 | -0.00044 | [-0.00199, +0.00120] | -0.5% | no |
| Kind: distance to class | 0.90351 | -0.00200 | [-0.00481, +0.00055] | -2.1% | no |
| proximity.rng | 0.90463 | -0.00088 | [-0.00220, +0.00026] | -0.9% | no |
| proximity.gabriel | 0.90447 | -0.00104 | [-0.00277, +0.00058] | -1.1% | no |
| proximity.beta15 | 0.90470 | -0.00081 | [-0.00219, +0.00040] | -0.9% | no |
| proximity.mknn2 | 0.90555 | +0.00004 | [-0.00026, +0.00033] | +0.0% | no |
| proximity.mknn4 | 0.90481 | -0.00070 | [-0.00144, +0.00004] | -0.7% | no |
| landscape.two | 0.94635 | +0.04084 | [+0.03259, +0.04977] | +43.2% | yes |
| landscape.or1 | 0.93545 | +0.02993 | [+0.02239, +0.03717] | +31.7% | yes |
| landscape.or2 | 0.91279 | +0.00728 | [+0.00320, +0.01144] | +7.7% | no |
| landscape.mixed | 0.95590 | +0.05039 | [+0.04097, +0.06001] | +53.3% | yes |
| symmetry.vertex orbit | 0.90505 | -0.00046 | [-0.00162, +0.00076] | -0.5% | no |
| symmetry.edge orbit | 0.90538 | -0.00013 | [-0.00094, +0.00083] | -0.1% | no |
| symmetry.twins | 0.90555 | +0.00004 | [-0.00125, +0.00158] | +0.0% | no |
| symmetry.wl cells | 0.90506 | -0.00046 | [-0.00164, +0.00080] | -0.5% | no |
| distance to class.kalmanson | 0.90555 | +0.00004 | [-0.00152, +0.00155] | +0.0% | no |
| distance to class.demidenko | 0.90544 | -0.00007 | [-0.00062, +0.00049] | -0.1% | no |
| distance to class.supnick | 0.90473 | -0.00078 | [-0.00246, +0.00086] | -0.8% | no |
| distance to class.vanderveen | 0.90536 | -0.00015 | [-0.00048, +0.00013] | -0.2% | no |
| All 70 new columns | 0.95747 | +0.05196 | [+0.04285, +0.06125] | +55.0% | yes |

**INFERENCE.** The mixed neighbourhood is the strongest individual family in this comparison; 2-opt and Or1 also pass. Or2 is positive here but misses the predeclared magnitude. The joint four-kind arm was not better than landscape alone in this measured split (raw difference under 0.0005, no claim of an ordering). Similar null scores and shared labels make the landscape increment substantive here rather than an artefact of almost-all-E edges. None of the other kinds demonstrated usable marginal hard-E information by the fixed bar. That is not a proof they contain no information.

## Genuine new columns versus overlap

**SOURCE.** The same cheap-open training rows, with train-only mean imputation, define weighted correlations for all comparisons. Report |absol. Pearson| >= .98; the components are connected components of links *incident to a 0071 column*, not claims that every pair inside is that similar. All 70 were nonconstant; there are **21** links in **10** clusters. Five proximity columns are exact old training aliases: RNG membership and mutual 2/4-NN memberships and worse-endpoint ranks. Exact vertex orbits and refinement cells agree for several symmetry statistics on these data; edge-orbit size and refinement edge-cell size correlate about .994. Or2 frequency and its unique-endpoint share correlate about .989. The Demidenko upper bracket correlates about .984 with the derived pyramidal-subclass proxy. No 0071 column reached .98 with a 0070 column on these rows. Pairwise correlation is not a proof about nonlinear or joint redundancy.

| Kind | Emitted | Exact old alias | ≥.98 with old | ≥.98 with 0070 | Below .98 to both |
|---|---:|---:|---:|---:|---:|
| distance to class | 21 | 0 | 0 | 0 | 21 |
| landscape | 16 | 0 | 0 | 0 | 16 |
| proximity | 20 | 5 | 5 | 0 | 15 |
| symmetry | 13 | 0 | 0 | 0 | 13 |

**INFERENCE.** A low exact-alias/correlation count does not establish useful information. On this cohort, only the landscape kind gives a measured incremental signal *after* the full old catalogue. The positive 0070 polyhedral arm was not included in these regressions; an improved jointly trained model combining it with landscape remains untested here.

## Source independence and computation cost

**SOURCE.** The input boundary is cost-matrix-only. Proximity uses exact strict comparisons. Symmetry uses exact weighted orbit search and tied rows are not split across a fold. The distances are exact violation counts and certified brackets over a fixed heuristic bank of orders, **not** exact minima over all orders. Landscapes are sampled strict local optima and not the exact optimum: all four arms execute only the declared eight starts and at most 24 accepted steps each. No new feature process imports an exact TSP solver, opens a label, or receives a proof tape. Numerical scoring was isolated after feature hashing. No cap was reached in either comparison-size or stretch feature runs. **203,520** landscape starts produced endpoints verified stationary in their named neighbourhood; there are still **1,026,347** unobserved landscape cells (of 6,002,880), exactly where a best observed containing stationary tour was unavailable. They are not zeros or false labels. Only **4,896** of 6,360 input matrices satisfy all triangle inequalities, so the Gabriel/lune family is explicitly a formal cost-only convention outside the metric/Euclidean setting. Full definitions, cost bounds and class certificates are in METHOD.md.

| Family or shared step | Median µs, main | 95th pct µs, main | Median µs, stretch |
|---|---:|---:|---:|
| Symmetry: twins | 71.97 | 183.52 | 152.78 |
| Symmetry: weighted refinement | 133.26 | 294.91 | 276.33 |
| Symmetry: vertex + edge orbits (joint) | 170.28 | 390.74 | 352.38 |
| Class orders (shared once) | 149.90 | 315.81 | 406.80 |
| Landscape: 2-opt | 13.24 | 27.19 | 44.08 |
| Landscape: Or1 | 47.04 | 123.57 | 179.55 |
| Landscape: Or2 | 39.83 | 94.25 | 154.15 |
| Landscape: mixed | 83.04 | 198.04 | 344.90 |
| Proximity: RNG | 3.33 | 6.29 | 11.58 |
| Proximity: Gabriel | 3.30 | 6.64 | 12.11 |
| Proximity: beta 3/2 | 7.12 | 12.62 | 22.82 |
| Proximity: mutual 2-NN | 2.55 | 4.88 | 9.09 |
| Proximity: mutual 4-NN | 2.65 | 5.00 | 8.63 |
| Distance: Kalmanson | 134.09 | 280.68 | 258.37 |
| Distance: Demidenko | 200.80 | 493.44 | 1461.49 |
| Distance: Supnick | 100.89 | 229.14 | 283.79 |
| Distance: Van der Veen | 189.59 | 471.98 | 877.14 |

**SOURCE.** These are measured author-side feature times; output, solver-free matrix generation, labels and training are separate. Bank and orbit timings are shared, not charged twice. The proxy is just a min of four existing upper bounds. See RUN.log for actual clocks. Exact feature bytes, every numerical prediction, threshold verdict, and correlation cluster matched a fresh replay; author evidence only, not SkeinRev's independent sign-off.

## Why the landscape result needs a stronger control

**SOURCE · Post-score diagnostic, not part of the gate.** We re-ran the unchanged cost-only kernel with endpoint logging; its feature bytes still matched. On the 303 scored graphs where exact labels identify one optimum, **1,969 of 2,424** mixed starts found that tour, and at least one start did so in **301 of 303** graphs. This conclusion follows from all n endpoint edges being required on a graph that has exactly n required edges, not from matching a reported floating tour length. Yet on all 607 scored graphs **846 of 4,856** mixed endpoints used at least one provably excluded edge. A locally optimal sample is therefore neither an exact optimum nor an exclusion certificate. The high recovery rate in these small cases explains why the landscape is such a strong signal; it is not evidence of a new structure theorem. The supplementary diagnostic did not select or tune arms.

**PROPOSED.** Carry landscape frequencies forward as an inexpensive *advisory* ordering signal, paired with a fixed exact proof checker. Before calling this a representation breakthrough, compare at equal move/check budgets to simple incumbent quality and count correct exact closures beyond those cases where a sampled tour already happens to be optimal. Then test joint polyhedral × landscape features with a preregistered proper comparison. Keep proximity aliases merged; keep exact symmetry as a grouping safeguard rather than promoting it on its present scores. Retain class-distance brackets as explanatory statistics where an actual cone is relevant, not as extra predictors by default. Finite seeded/ordered features require a separate relabelling check before use as W2 rule atoms.

**SOURCE.** TABLE-MANIFEST.json binds the extended statistic layer, cost-only matrices, row keys and schema. No changes to a live checkout, test, decision gate or held-out log. No claim is made that using richer fits by themselves proves a tour impossible.
