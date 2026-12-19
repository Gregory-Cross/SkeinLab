# Frozen candidates and predictions

**SOURCE — Freeze before counterexample replay or secret seed reveal.** The numeric formulae, scopes, thresholds, subtraining denominators and per-1,000 predictions are in FROZEN-RULES.json. Hashes of the discovery code and retained training matrix/label artefact below identify this one fit. No training replay, adverse suite or secret pool was used to pick these candidates. Subtraining exceptions are visible and already incompatible with any exact authority; replay does not rehabilitate them.

| Rule | Frozen formula | Subtrain support | Subtrain protected | Predicted protected per 1,000 firings |
|---|---|---:|---:|---:|
| r01 | `e.control__rc > 0.0` | 474 | 106 | 224.2 |
| r02 | `e.control__alpha > 0.0` | 2443 | 1605 | 656.9 |
| r03 | `e.ultrametric__single_link_absres > 0.0` | 5848 | 5032 | 860.4 |
| r04 | `e.planar__gabriel > 0.0 and e.control__rc > 0.0` | 16 | 1 | 88.2 |
| r05 | `e.ultrametric__single_link_absres > 0.0 and e.control__rc > 0.0` | 411 | 79 | 193.0 |
| r06 | `e.ultrametric__single_link_res > 0.0 and e.control__rc > 0.0` | 411 | 79 | 193.0 |
| r07 | `exists w outside {u,v}: w.exchange_coverage > 0.1111111111111111` | 11205 | 10004 | 892.8 |
| r08 | `exists w outside {u,v}: w.gain_best > 0.02666666666666667` | 12324 | 11085 | 899.4 |
| r09 | `exists w outside {u,v}: w.exchange_coverage > 0.0` | 12988 | 11734 | 903.4 |
| r10 | `exists w outside {u,v}: w.endpoint_radius > 1.472356935014549 and w.gain_best > 0.02666666666666667` | 3385 | 2838 | 838.3 |
| r11 | `exists w outside {u,v}: w.rank_worst > 0.8181818181818182 and w.gain_best > 0.02666666666666667` | 4348 | 3676 | 845.4 |
| r12 | `exists w outside {u,v}: w.endpoint_radius > 1.472356935014549 and w.exchange_coverage > 0.1111111111111111` | 2563 | 2170 | 846.5 |
| r13 | `exists w outside {u,v}: e.control__rc > 0.0 and w.gain_worst > -0.7286853404211817` | 300 | 64 | 214.3 |
| r14 | `exists w outside {u,v}: e.control__rc > 0.0 and w.exchange_coverage <= 0.1111111111111111` | 437 | 94 | 215.8 |
| r15 | `exists w outside {u,v}: e.control__rc > 0.0 and w.rank_worst <= 0.45454545454545453` | 448 | 98 | 219.4 |
| r16 | `exists w outside {u,v}: w.exchange_coverage > 0.7499999999999999` | 374 | 256 | 684.0 |
| r17 | `exists w outside {u,v}: w.gain_best > 0.0` | 12988 | 11734 | 903.4 |
| r18 | `exists w outside {u,v}: w.full_exchange(original integer costs)` | 22 | 0 | 0.0 |

**PROPOSED.** Run all guards independently on the entire public training pool, then the committed blind pool and the constructed adversarial family. All scopes are complete symmetric costs, not a promise that the learned formula has external validity. Report no data-derived authority. Independently test the orientation sharpening and existing rule as proof controls; see PROOFS.md. The obstacle-potential hypothesis is a structural interpretation of relaxed witness features, not a claim that the fitted model itself provided the proof.

**PROPOSED — Named adversarial controls.** Exact enumeration on the five-point Euclidean Hoey non-Delaunay case, a line with a diameter closing edge, an all-tie graph, and a five-city directed-vs-undirected obstruction. Also fixed equal/near-equal and quantized/perturbed public-generator matrices in data.py. Predictions: distance/extremeness and native non-Delaunay flags alone will not prove exclusion; the oriented exact rule has no protected falsifier.

| Bound artefact | SHA-256 |
|---|---|
| out/train/data.npz | `f99b7b2a6e42526b77e98b1254b85360b413d103cbd3e0282973c9fd25bb14bc` |
| out/stats.json | `902a5ca321e0868706335a5e1ed7f40c50eee1f19a273221cd03a838e593de6d` |
| out/abduction.jsonl | `cdddc882ff872d34181f54b39d18f518205f5b2a976e7099de0931171060a62a` |
| data.py | `e9e775ed33cfb9cd3449c92e3dd698c8ede6df12f87b34eab2cb5c5bd1e1b089` |
| fits.py | `7b649f6b244b353705fe5a59524d27a6bb4943ea159e11a39d45fba2106e24b6` |
| stats.py | `a3ccc58eadac046ad667673941a2ad30ecbf446c2905f080c7b82eb9a2ae713e` |
| rules.py | `51ce46bafc18fe644b0ccc1777a5d891ac996d11e1d974b3d1c386499130fd3e` |
| oriented_check.py | `0672efdc128ee2b7e73f37998b2c940f6eeab62dbffa1832ae9408d9f176ffdb` |
| oriented_propose.py | `1da6d3ed5acbdf931b44becae9e653e8ec57c117fbe70ca5749f87eec4dacb39` |
| oriented_study.py | `f6ca7ef47f51035f17b2745da21f52ac33e66c74561745a057c3179e1bfb97d0` |
| adversaries.py | `5ed31958af520f8f65c83d519d368ddff80a1eaa6b54b1186d926cce5fe97bf2` |

## After the freeze: measured fates

**SOURCE.** Each cell is firings / protected counterexamples. The protected label is exact: optional or required. “Dead” is global even if a later column found none.

| Frozen rule | Public | Concealed | Constructed | Fate |
|---|---:|---:|---:|---|
| r01 | 564 / 123 | 158 / 29 | 55 / 5 | Dead |
| r02 | 2,940 / 1,923 | 607 / 306 | 289 / 202 | Dead |
| r03 | 7,233 / 6,229 | 1,742 / 1,436 | 720 / 608 | Dead |
| r04 | 16 / 1 | 4 / 0 | 2 / 1 | Dead |
| r05 | 496 / 94 | 135 / 26 | 54 / 4 | Dead |
| r06 | 496 / 94 | 135 / 26 | 54 / 4 | Dead |
| r07 | 13,904 / 12,424 | 3,493 / 3,047 | 1,740 / 1,580 | Dead |
| r08 | 15,281 / 13,746 | 3,816 / 3,350 | 1,702 / 1,546 | Dead |
| r09 | 16,111 / 14,557 | 4,012 / 3,544 | 1,740 / 1,580 | Dead |
| r10 | 4,149 / 3,486 | 985 / 788 | 291 / 255 | Dead |
| r11 | 5,396 / 4,570 | 1,368 / 1,107 | 407 / 359 | Dead |
| r12 | 3,119 / 2,660 | 701 / 569 | 312 / 273 | Dead |
| r13 | 350 / 72 | 87 / 21 | 51 / 4 | Dead |
| r14 | 523 / 110 | 141 / 21 | 45 / 5 | Dead |
| r15 | 536 / 115 | 145 / 24 | 54 / 5 | Dead |
| r16 | 447 / 306 | 107 / 66 | 48 / 21 | Dead |
| r17 | 16,111 / 14,557 | 4,012 / 3,544 | 1,740 / 1,580 | Dead |
| r18 | 25 / 0 | 4 / 0 | 12 / 0 | Existing proof, 0012 |
| Low-support abduction | 7 / 0 | 6 / 0 | 0 / 0 | Dead on one separately targeted optional edge |

**SOURCE.** Exact first-counterexample matrices and both conditional minima are in logs/*-counterexamples.json. For the separately targeted abduction refutation see logs/targeted.json and logs/targeted-detail.json. The exact existing proof and the oriented comparator are in PROOFS.md.
