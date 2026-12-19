# T2 | finite hypotheses found; no exclusion theorem

**Verdict: ENGINE PASS.** One legacy and five expanded multi-fit hypotheses triggered without false exclusions on the named small finite panels; none is ready to remove an edge. The strongest expanded development rule was refuted by an exact optional edge.

**SOURCE.** The synthetic planted conjunction was found and the one-protected-edge mutation was refused. The full regenerated development bench has 6,360 cases and 375,180 edges; 26,506 are hard E. Base and expanded multi-fit shortlists name 283 and 310 hard edges; expanded vs base observed development headroom change **9/8741 = +0.00103**, case wins/ties/losses **222/6,057/81**. 13 distinct expanded shortlist rules use a new emitter. No exclusion follows from the model or rule alone.

**SOURCE.** The exact pinned 6,360-case bench includes 1,560 graphs each at n=8,10,12,14, plus 60 each at n=16,18. The latter 120 are not in `DIRECTION.md`’s prose n=8–14. Both arms used the same full pinned bench. There were no O/R triggers in the original development firing masks.

**SOURCE.** Of the nine unique base rules, six were vacuous on the fixed tiny/random corpora: the evaluation and adversarial attempts ran, but the rule triggered no edge on the fixed corpora. Of 13 expanded rules, three were vacuous by the same definition. Vaguely restricting attention to nonempty masks would make the “not refuted” count misleading.

**SOURCE.** Across separately locked shortlists, base killed/survived 2/1 and expanded killed/survived 1/9. After finite falsification, multi-fit unions name 31 vs 190 development hard-E edges. Within each arm, duplicate rules across the all-rule and multi-fit lists are counted only once. The two killed legacy rules share the same exact five-city witness. The frozen forecast of at most two finite survivors was wrong. Small-panel survival, especially among rare conditions, is weak evidence: the main development support is only approximately 1% even before falsification.

**SOURCE.** On 30 named representative development rule-case entries (3 for each of the 10 finite survivors across both arms), independent checks accepted forced subtour LP exclusions in 30/30, the existing conditional 2-exchange in 0/30, and the existing conditional 3-exchange in 2/30. Some rule-case entries can name the same edge. No universal reduction was found, and no measured survivor trigger required inventing a new certificate.

**SOURCE / LIMIT.** The legacy survivor `multi-07` includes `wheel_graph_opt_tour`. Pinned `fit19.py` lines 638–655 choose the cheapest hub insertion in a fixed fitted wheel, not the optimum of the original complete graph or its exact edge labels. When present, the 0025 emitter uses native coordinates to order that wheel; otherwise it uses its cost-derived surrogate. The 31 legacy development hits mix that convention, and the small tests only exercise the cost-derived branch. Do not treat that survivor as a pure cost-only invariant over both regimes. None of the expanded multi-fit shortlist uses the wheel feature.

**INFERENCE.** No general exclusion theorem was established. The checked output is a reproducible, bounded hypothesis search with exact false-trigger disposal against separate enumerated labels. Comparable development counts do not establish a held-out increase or prove that the expanded catalogue exhausts the plausible rules.

## Base catalogue
**SOURCE.** 440 columns passed the finite source-invariance gate; 53 constant and 224 exact-duplicate columns removed; 164 further confirmed near-duplicates removed. 381 other representatives were ineligible or failed the admission gate; 178 representatives remained before bounded search.

**SOURCE.** 9 distinct rules across both shortlists: 2 killed, 1 finite survivor(s), 6 inconclusive or inapplicable. Development hard-E coverage: multi-fit **283/26,506 (1.068%)**, any-fit/control **283/26,506 (1.068%)**. After falsification, surviving multi-fit union: 31/26,506 (0.117%) of those same development edges. This is not a held-out estimate.

| Search stage | Count |
|---|---:|
| atom thresholds below minimum | 30 |
| atom thresholds generated | 5,067 |
| atoms in conjunction queue | 240 |
| columns considered | 178 |
| columns in search | 78 |
| duplicate proposals | 41 |
| guided prefix atoms | 36 |
| joined safe | 126 |
| pair anti monotone pruned | 1,156 |
| pair intersections | 28,680 |
| pair seeds | 24 |
| pairs entering beam | 48 |
| pairs passing coverage | 27,524 |
| safe multi family one kind | 23 |
| safe multi fit and kind | 97 |
| score specs | 356 |
| singleton safe thresholds | 1 |
| structured queue population | 1,918 |
| triple anti monotone pruned | 1,714 |
| triple intersections | 11,219 |

List of all unique locked rules, with their strongest bounded conclusions:

- **SOURCE, any-02, killed.** `self(c17__additive_tree__nj_nnls_rank_shift_min) − self(c17__base__knn_rank_max) <= -3648`. 1 fit family/families (additive_tree); 1 kind(s) (tree); development hard-E hits 38.
  **SOURCE.** First counterexample: tiny 3483df0cd9f209375dfcfd5a83e04030759bc44aeebcaf9203b60c0ea1016e6f, n=5, edge (0,1); optional by independent tour enumeration (6/12 optimal tours use it, optimum 9).
- **SOURCE, multi-01, vacuous-fixed-corpora.** `self(c18__curvature__degree_max) − self(c19__halin19__wheel_graph_opt_tour) >= 2503` ∧ `self(c18__spectralgraph__weight) <= 930`. 3 fit family/families (curvature, halin, spectralgraph); 3 kind(s) (graph_spectral, transport, tree); development hard-E hits 55.
  **SOURCE.** The tiny/random trial ran but found no triggering edge. Adversary ran; no meaningful fixed-corpus survivor claim.
- **SOURCE, multi-02, vacuous-fixed-corpora.** `cheapest_2_partner_all(c18__curvature__knn_edge) >= 1319` ∧ `self(c17__additive_tree__nj_nnls_rank_shift_min) − self(c18__additive_tree__hops) <= -1366` ∧ `both_end_exists(c17__spectral__resistance_absres) − self(c18__ultrametric__single_link_absres) <= 1365`. 4 fit family/families (additive_tree, curvature, spectral, ultrametric); 3 kind(s) (graph_spectral, transport, tree); development hard-E hits 97.
  **SOURCE.** The tiny/random trial ran but found no triggering edge. Adversary ran; no meaningful fixed-corpus survivor claim.
- **SOURCE, multi-03, killed.** `self(c17__additive_tree__nj_nnls_rank_shift_min) − self(c17__base__knn_rank_max) <= -3648` ∧ `self(c18__spectralgraph__weight) <= 1386`. 2 fit family/families (additive_tree, spectralgraph); 2 kind(s) (graph_spectral, tree); development hard-E hits 38.
  **SOURCE.** First counterexample: tiny 3483df0cd9f209375dfcfd5a83e04030759bc44aeebcaf9203b60c0ea1016e6f, n=5, edge (0,1); optional by independent tour enumeration (6/12 optimal tours use it, optimum 9).
- **SOURCE, multi-04, vacuous-fixed-corpora.** `self(c18__curvature__degree_max) − self(c19__halin19__wheel_graph_opt_tour) >= 2503` ∧ `self(c17__base__knn_rank_min) − self(c19__halin19__wheel_graph_opt_tour) >= 1954` ∧ `self(c17__hyperbolic__geodesic_rank_min) >= 2821`. 3 fit family/families (curvature, halin, hyperbolic); 3 kind(s) (geometric_embedding, transport, tree); development hard-E hits 45.
  **SOURCE.** The tiny/random trial ran but found no triggering edge. Adversary ran; no meaningful fixed-corpus survivor claim.
- **SOURCE, multi-05, vacuous-fixed-corpora.** `both_end_exists(c18__curvature__degree_max) − self(c19__halin19__wheel_graph_opt_tour) >= 3549` ∧ `self(c17__additive_tree__nj_nnls_rank_shift_max) − self(c17__ultrametric__single_link_absres) <= -819` ∧ `both_end_exists(c17__spectral__affinity) >= 3959`. 5 fit family/families (additive_tree, curvature, halin, spectral, ultrametric); 3 kind(s) (graph_spectral, transport, tree); development hard-E hits 32.
  **SOURCE.** The tiny/random trial ran but found no triggering edge. Adversary ran; no meaningful fixed-corpus survivor claim.
- **SOURCE, multi-06, vacuous-fixed-corpora.** `cheapest_2_partner_all(c18__curvature__knn_edge) >= 1319` ∧ `both_end_exists(c17__spectral__resistance_absres) − self(c18__ultrametric__single_link_absres) <= 1001` ∧ `self(c17__spectral__resistance_rank_shift_min) <= 136`. 3 fit family/families (curvature, spectral, ultrametric); 3 kind(s) (graph_spectral, transport, tree); development hard-E hits 46.
  **SOURCE.** The tiny/random trial ran but found no triggering edge. Adversary ran; no meaningful fixed-corpus survivor claim.
- **SOURCE, multi-07, finite-survivor.** `both_end_exists(c18__isomap__d1_rank_shift_min) − self(c19__halin19__wheel_graph_opt_tour) >= 3822` ∧ `self(c17__base__knn_rank_min) − self(c18__isomap__d1_rank_shift_min) >= 2821`. 2 fit family/families (halin, isomap); 2 kind(s) (geometric_embedding, tree); development hard-E hits 31.
  **SOURCE.** No false trigger in random: 512/512 applicable, 62 edge triggers; tiny: 948/948 applicable, 0 edge triggers; adversary 128 proposals. T1/local explainer checks on up to three additional named development graphs: 3/3 forced-subtour, 0/3 2-exchange, 0/3 3-exchange. **INFERENCE.** No rule-to-certificate implication proved.
- **SOURCE, multi-08, vacuous-fixed-corpora.** `cheapest_2_partner_all(c18__curvature__knn_edge) >= 1319` ∧ `self(c17__spectral__resistance_res) >= 3003` ∧ `both_end_exists(c17__spectral__resistance_absres) − self(c18__ultrametric__single_link_absres) <= 1365`. 3 fit family/families (curvature, spectral, ultrametric); 3 kind(s) (graph_spectral, transport, tree); development hard-E hits 32.
  **SOURCE.** The tiny/random trial ran but found no triggering edge. Adversary ran; no meaningful fixed-corpus survivor claim.

## Expanded catalogue
**SOURCE.** 468 columns passed the finite source-invariance gate; 53 constant and 225 exact-duplicate columns removed; 166 further confirmed near-duplicates removed. 408 other representatives were ineligible or failed the admission gate; 204 representatives remained before bounded search.

**SOURCE.** 13 distinct rules across both shortlists: 1 killed, 9 finite survivor(s), 3 inconclusive or inapplicable. Development hard-E coverage: multi-fit **310/26,506 (1.170%)**, any-fit/control **317/26,506 (1.196%)**. After falsification, surviving multi-fit union: 190/26,506 (0.717%) of those same development edges. This is not a held-out estimate.

| Search stage | Count |
|---|---:|
| atom thresholds below minimum | 32 |
| atom thresholds generated | 5,737 |
| atoms in conjunction queue | 240 |
| columns considered | 204 |
| columns in search | 96 |
| duplicate proposals | 222 |
| guided prefix atoms | 36 |
| joined safe | 101 |
| pair anti monotone pruned | 772 |
| pair intersections | 28,680 |
| pair seeds | 24 |
| pairs entering beam | 48 |
| pairs passing coverage | 27,908 |
| safe multi family one kind | 11 |
| safe multi fit and kind | 85 |
| score specs | 426 |
| singleton safe thresholds | 3 |
| structured queue population | 2,251 |
| triple intersections | 11,132 |

List of all unique locked rules, with their strongest bounded conclusions:

- **SOURCE, any-02, vacuous-fixed-corpora.** `self(mixed_best_endpoint_basin_fraction) − self(two_opt_edge_frequency) <= -3610`. 2 fit family/families (allstart_2opt, allstart_mixed); 1 kind(s) (landscape); development hard-E hits 54.
  **SOURCE.** The tiny/random trial ran but found no triggering edge. Adversary ran; no meaningful fixed-corpus survivor claim.
- **SOURCE, any-03, finite-survivor.** `all_incident(b2a_trop_path_r2_signed) >= 1386`. 1 fit family/families (tropical_pivot); 1 kind(s) (tropical); development hard-E hits 52.
  **SOURCE.** No false trigger in random: 512/512 applicable, 23 edge triggers; tiny: 948/948 applicable, 3 edge triggers; adversary 128 proposals. T1/local explainer checks on up to three additional named development graphs: 3/3 forced-subtour, 0/3 2-exchange, 0/3 3-exchange. **INFERENCE.** No rule-to-certificate implication proved.
- **SOURCE, any-05, finite-survivor.** `all_incident(b2a_trop_path_r4_signed) >= 1323`. 1 fit family/families (tropical_pivot); 1 kind(s) (tropical); development hard-E hits 44.
  **SOURCE.** No false trigger in random: 512/512 applicable, 18 edge triggers; tiny: 948/948 applicable, 51 edge triggers; adversary 128 proposals. T1/local explainer checks on up to three additional named development graphs: 3/3 forced-subtour, 0/3 2-exchange, 0/3 3-exchange. **INFERENCE.** No rule-to-certificate implication proved.
- **SOURCE, any-06, finite-survivor.** `both_end_exists(c17__base__knn_rank_max) − self(mixed_best_start_frequency) >= 3537` ∧ `self(c17__base__d) >= 3717`. 1 fit family/families (allstart_mixed); 1 kind(s) (landscape); development hard-E hits 52.
  **SOURCE.** No false trigger in random: 494/512 applicable, 7 edge triggers; tiny: 302/948 applicable, 0 edge triggers; adversary 128 proposals. T1/local explainer checks on up to three additional named development graphs: 3/3 forced-subtour, 0/3 2-exchange, 1/3 3-exchange. **INFERENCE.** No rule-to-certificate implication proved.
- **SOURCE, any-08, finite-survivor.** `both_end_exists(c17__base__knn_rank_max) − self(mixed_best_start_frequency) >= 3591` ∧ `self(b2a_rng_margin) >= 3686`. 2 fit family/families (allstart_mixed, lune_proximity); 2 kind(s) (landscape, metric_proximity); development hard-E hits 37.
  **SOURCE.** No false trigger in random: 494/512 applicable, 31 edge triggers; tiny: 302/948 applicable, 1 edge triggers; adversary 128 proposals. T1/local explainer checks on up to three additional named development graphs: 3/3 forced-subtour, 0/3 2-exchange, 0/3 3-exchange. **INFERENCE.** No rule-to-certificate implication proved.
- **SOURCE, multi-01, killed.** `self(nn_multistart_edge_frequency) − self(two_opt_edge_frequency) >= 2685` ∧ `self(c17__mds__d3_rank_min) >= 3640`. 3 fit family/families (allstart_2opt, allstart_nn, mds); 2 kind(s) (geometric_embedding, landscape); development hard-E hits 74.
  **SOURCE.** First counterexample: random e69b5cbf63311fcc521a79e3d668bd74f13c2c51d27147bfcc73535a2254253e, n=8, edge (0,2); optional by independent tour enumeration (1/13 optimal tours use it, optimum 10).
- **SOURCE, multi-02, finite-survivor.** `self(mixed_best_start_frequency) <= 0` ∧ `all_incident(b2a_trop_path_r2_signed) >= 1386`. 2 fit family/families (allstart_mixed, tropical_pivot); 2 kind(s) (landscape, tropical); development hard-E hits 52.
  **SOURCE.** No false trigger in random: 494/512 applicable, 23 edge triggers; tiny: 302/948 applicable, 1 edge triggers; adversary 128 proposals. T1/local explainer checks on up to three additional named development graphs: 3/3 forced-subtour, 0/3 2-exchange, 0/3 3-exchange. **INFERENCE.** No rule-to-certificate implication proved.
- **SOURCE, multi-03, vacuous-fixed-corpora.** `self(b2a_gabriel_fraction) − self(mixed_best_start_frequency) >= 0` ∧ `self(mixed_best_endpoint_basin_fraction) − self(two_opt_edge_frequency) <= -3610`. 3 fit family/families (allstart_2opt, allstart_mixed, lune_proximity); 2 kind(s) (landscape, metric_proximity); development hard-E hits 54.
  **SOURCE.** The tiny/random trial ran but found no triggering edge. Adversary ran; no meaningful fixed-corpus survivor claim.
- **SOURCE, multi-04, vacuous-fixed-corpora.** `self(c17__additive_tree__nj_nnls_rank_shift_min) − self(c17__base__knn_rank_min) <= -3024` ∧ `both_end_exists(mixed_best_endpoint_basin_fraction) − self(two_opt_edge_frequency) >= 3504`. 3 fit family/families (additive_tree, allstart_2opt, allstart_mixed); 2 kind(s) (landscape, tree); development hard-E hits 54.
  **SOURCE.** The tiny/random trial ran but found no triggering edge. Adversary ran; no meaningful fixed-corpus survivor claim.
- **SOURCE, multi-05, finite-survivor.** `self(mixed_best_start_frequency) <= 0` ∧ `all_incident(b2a_trop_path_r4_signed) >= 1323`. 2 fit family/families (allstart_mixed, tropical_pivot); 2 kind(s) (landscape, tropical); development hard-E hits 43.
  **SOURCE.** No false trigger in random: 494/512 applicable, 18 edge triggers; tiny: 302/948 applicable, 15 edge triggers; adversary 128 proposals. T1/local explainer checks on up to three additional named development graphs: 3/3 forced-subtour, 0/3 2-exchange, 0/3 3-exchange. **INFERENCE.** No rule-to-certificate implication proved.
- **SOURCE, multi-06, finite-survivor.** `both_end_exists(c17__base__knn_rank_max) − self(mixed_best_start_frequency) >= 3591` ∧ `self(b2a_gabriel_margin) >= 3723`. 2 fit family/families (allstart_mixed, lune_proximity); 2 kind(s) (landscape, metric_proximity); development hard-E hits 39.
  **SOURCE.** No false trigger in random: 494/512 applicable, 24 edge triggers; tiny: 302/948 applicable, 1 edge triggers; adversary 128 proposals. T1/local explainer checks on up to three additional named development graphs: 3/3 forced-subtour, 0/3 2-exchange, 0/3 3-exchange. **INFERENCE.** No rule-to-certificate implication proved.
- **SOURCE, multi-07, finite-survivor.** `self(c17__additive_tree__nj_nnls_rank_shift_min) − self(c17__base__knn_rank_min) <= -3024` ∧ `self(nn_multistart_edge_frequency) − self(two_opt_edge_frequency) >= 2685`. 3 fit family/families (additive_tree, allstart_2opt, allstart_nn); 2 kind(s) (landscape, tree); development hard-E hits 61.
  **SOURCE.** No false trigger in random: 494/512 applicable, 25 edge triggers; tiny: 302/948 applicable, 41 edge triggers; adversary 128 proposals. T1/local explainer checks on up to three additional named development graphs: 3/3 forced-subtour, 0/3 2-exchange, 0/3 3-exchange. **INFERENCE.** No rule-to-certificate implication proved.
- **SOURCE, multi-08, finite-survivor.** `self(c17__base__knn_rank_min) − self(c18__curvature__knn_edge) >= 3595` ∧ `both_end_exists(c17__base__knn_rank_max) − self(mixed_best_start_frequency) >= 3591`. 2 fit family/families (allstart_mixed, curvature); 2 kind(s) (landscape, transport); development hard-E hits 43.
  **SOURCE.** No false trigger in random: 494/512 applicable, 21 edge triggers; tiny: 302/948 applicable, 0 edge triggers; adversary 128 proposals. T1/local explainer checks on up to three additional named development graphs: 3/3 forced-subtour, 0/3 2-exchange, 1/3 3-exchange. **INFERENCE.** No rule-to-certificate implication proved.

**SOURCE.** See `logs/CASE-COVERAGE.csv`, each arm’s locked rule JSON, trial ledgers, counterexamples, and exact prior-certificate overlap. Rule thresholds are integers representing fractions of 4096, not raw data units; lower/upper comparisons include whole ties.
