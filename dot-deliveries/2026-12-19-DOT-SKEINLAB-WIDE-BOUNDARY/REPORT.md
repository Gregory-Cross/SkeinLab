# Card 0031 | Direct wide-boundary witnesses

**Verdict: YES. The unmodified historical cylindrical strip reaches the full GF(2) cap at every tested width, including 512/512 at t=20 (stage 211, after forgetting vertex 62, closing edge (0,20)); stop this line for SkeinRev review.**

## Checked panel

**SOURCE.** The remote [freeze](FREEZE.md) was fixed before running the controls and panel. The 40 named cuts use fixed all-ones endpoint profiles and no weights. Each entry shows distinct passing pairing descriptors found (**raw**) and their independently checked **kept / cap**. A star marks the single exhausted direct enumeration. Every other arm was capped. An observed full rank is conclusive even on a capped list; sub-cap results generally are only lower bounds.

| Family | t | Enumerated raw | Enumerated kept / cap | Seeded raw | Seeded kept / cap |
|---|---:|---:|---:|---:|---:|
| line | 14 | 1200 | 32/64 | 1200 | 32/64 |
| chords | 14 | 1200 | 32/64 | 1200 | 32/64 |
| circle | 14 | 933 | 16/64 | 1193 | 38/64 |
| thinned | 14 | 1200 | 32/64 | 1200 | 54/64 |
| relabelled | 14 | 1200 | 32/64 | 1200 | 32/64 |
| staggered | 14 | 1200 | 32/64 | 1200 | 41/64 |
| strip-grid | 14 | 144* | 63/64 | 51 | 41/64 |
| strip-cylinder | 14 | 386 | 64/64 | 53 | 45/64 |
| random-circle | 14 | 1200 | 32/64 | 1200 | 42/64 |
| random-staggered | 14 | 1200 | 32/64 | 1200 | 38/64 |
| line | 16 | 1200 | 32/128 | 1200 | 29/128 |
| chords | 16 | 1200 | 32/128 | 1200 | 29/128 |
| circle | 16 | 945 | 16/128 | 1200 | 44/128 |
| thinned | 16 | 1200 | 32/128 | 1200 | 54/128 |
| relabelled | 16 | 1200 | 32/128 | 1200 | 29/128 |
| staggered | 16 | 0 | 0/128 | 1200 | 44/128 |
| strip-grid | 16 | 322 | 127/128 | 73 | 59/128 |
| strip-cylinder | 16 | 694 | 128/128 | 0 | 0/128 |
| random-circle | 16 | 945 | 16/128 | 1200 | 44/128 |
| random-staggered | 16 | 943 | 16/128 | 1200 | 44/128 |
| line | 18 | 1200 | 32/256 | 1200 | 37/256 |
| chords | 18 | 1200 | 32/256 | 1200 | 37/256 |
| circle | 18 | 945 | 16/256 | 1200 | 37/256 |
| thinned | 18 | 1200 | 32/256 | 1200 | 58/256 |
| relabelled | 18 | 1200 | 32/256 | 1200 | 37/256 |
| staggered | 18 | 0 | 0/256 | 1200 | 43/256 |
| strip-grid | 18 | 531 | 255/256 | 87 | 72/256 |
| strip-cylinder | 18 | 1091 | 256/256 | 0 | 0/256 |
| random-circle | 18 | 1200 | 32/256 | 1200 | 43/256 |
| random-staggered | 18 | 1200 | 32/256 | 1200 | 37/256 |
| line | 20 | 1200 | 32/512 | 1200 | 46/512 |
| chords | 20 | 1200 | 32/512 | 1200 | 46/512 |
| circle | 20 | 945 | 16/512 | 1200 | 46/512 |
| thinned | 20 | 1200 | 32/512 | 1200 | 74/512 |
| relabelled | 20 | 1200 | 32/512 | 1200 | 46/512 |
| staggered | 20 | 1200 | 32/512 | 1200 | 46/512 |
| strip-grid | 20 | 1044 | 511/512 | 101 | 88/512 |
| strip-cylinder | 20 | 1200 | 512/512 | 0 | 0/512 |
| random-circle | 20 | 1200 | 32/512 | 1200 | 46/512 |
| random-staggered | 20 | 1200 | 32/512 | 1200 | 46/512 |

**SOURCE.** For the width-20 witness, the original cylinder has 80 vertices and 140 edges. Its active boundary is {0,20,44–60,63}, with 44 retired vertices. Direct enumeration certified 1,200 distinct rows. The [public basis file set](logs/cylinder-t20/) keeps 512 concrete independent witnesses; an independent checker recalculates the original stage, each edge set and pairing, each compatibility bit, and the rank. The plain strip is one below the cap at all four widths in the observed enumeration (63, 127, 255, 511). That is an exact statement on the observed rows; only the t=14 direct grid enumeration exhausted.

**INFERENCE.** The positive cylinder result settles this card's reach-and-near-cap question without relying on enumeration exhaustion, a completed tour, an optimum, or a speed comparison. The support itself was not modified. It is the first such cap attainment in this fixed-cut measurement, not a claim of overall novelty. Seeded two-edge moves did not rediscover most of the cylinder's direct witnesses, and did not find a passing seed at the three largest cylinder cuts within budget. The evidence identifies a search-method dependency, not a weaker mathematical cap.

## Controls and agreement

**SOURCE.** The 12 [controls](CONTROLS.md) passed. The planted CKN family reaches the entire cap at all four widths; fixing its first two orientations gives exactly cap/4. The original chained-K4 support reproduces 0023's (raw, rank) = (27,8), (81,16), (81,16), (243,32) at the four widths. It is a wide-state positive control, **not** a cap control as misstated in the card background. The openly separate CKN case supplies the cap control. The seeded and enumerated control witness sets agree on all 12.

**SOURCE.** Independently replayed 78,626 concrete per-method witnesses on 80 receipts, including every supplied projected row. The 35 cuts reached by both methods had different observed descriptor sets under their different censoring; their common witnesses and ranks on common sets verify. In the one exhausted direct cut, the seeded set is a verified subset (51 of the 144 raw rows at grid t=14). The methods are **not** interchangeable estimates of the same raw count or rank when their searches are capped; no stronger agreement claim is made. A separate implementation also independently selected all 40 stages (10,213 matching-width candidates, 6,794 admitted by the preliminary capacities) and verified all 1,200 recorded t=20 cylinder witnesses in a separate spot replay.

## Censoring and replay

**SOURCE.** 79 arms reached a frozen cap: 56 descriptor, 17 search-node, 5 move, and 1 visited-cover. The specific case, method, observed count and reason are in [PANEL.csv](logs/PANEL.csv); exact intersection and union counts and ranks are in [CHECKED.json](logs/CHECKED.json). The direct staggered arms at t=16,18 and seeded cylinder arms at t=16,18,20 had zero witnesses **within their caps**, not demonstrated infeasible cuts. No natural topology was removed from the result after its measurement.

**SOURCE.** Full witness and control tapes are in the owner-private archive named in [ARCHIVE.json](logs/ARCHIVE.json), with member SHA-256 values. The certified width-20 cylinder basis can be replayed from the public files alone. The rank bound is the standard [Cygan–Kratsch–Nederlof matching basis](https://arxiv.org/abs/1211.1506), Definition 3.1 / Theorem 3.4 (accessed 2026-12-19 UTC), applied to one fixed degree profile. The code contains no new exact-tour optimizer. This is author-side evidence and is not SkeinRev's review.
