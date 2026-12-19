# R1 | Two rule hypotheses, complete development-firing audit

**Verdict: MEASURED RATE, no exclusion theorem.** The unchanged T1 exact verifier certified **96/100 published firings**, or **92/96 distinct graph–edge pairs**, across 81 original development instances. Each of the four exceptions is named below. A firing by itself never licenses deletion.

| Frozen, expanded rule | Verified strict certificates / published firings | Original 0030 any-fit comparison |
|---|---:|---|
| `multi-06`, landscape × proximity | **36/39** (92.3%) | Expanded any-fit shortlist 317 hard-E edges vs multi-fit shortlist 310; not a certificate-rate comparison |
| `multi-07`, landscape × tree | **60/61** (98.4%) | Same expanded control, not re-run for certificates |
| Combined | **96/100** (distinct rate **92/96**, 95.8%) | Base any-fit 283 vs multi-fit 283; expanded any-fit covers **seven more** |

**SOURCE.** The original comparison pool had 26,506 hard-E edges. These two rules are the expanded-arm versions, not the identically numbered base-arm rules. The multi-fit restriction is a hypothesis-quality constraint; it did not improve development coverage against the unrestricted any-fit control. The previous 0030 sample, 30/30 checked firing entries, represented 19 distinct graph–edge pairs. In this run, six pairs overlapped those earlier checks for these two rules and all six matched. Four target pairs fire under both rules; every target firing has its own row in `logs/FIRINGS.csv`. No new feature fit or held-out evaluation was made.

## Every exception

**SOURCE.** `LB` is from the exact T1 checker, `U` is the cost of the original label-blind feasible incumbent, and `OPT` is the exact oracle value, consulted after all candidate proof attempts. City identifiers are zero-based.

| Rule | Case SHA-256, family/draw, edge | Why it did not certify |
|---|---|---|
| multi-06 | `7a5397020e6e7ecfd0f990d57551dfb28f0a8fbdec858fdd09fb9b4bc5f09c9c`, metric n=14 draw 25, (9,11) | `LB=U=94`. Full forced LP optimum verified. Exact `OPT=91`. |
| multi-06 | `9f2fb75d17d454b48f456d5f706001c6b5888b537c7278516be2c446cbdce6f8`, metric n=14 draw 37, (8,10) | `LB=U=73`. Full forced LP optimum verified. Exact `OPT=72`. |
| multi-06 | `e871d59f2af5c64c5e617ecf151764bce6de62e177e29ace75834cf21e632a58`, metric n=16 draw 2, (4,10) | `COST_DOMAIN`: original T1 verifier admits 4 ≤ n ≤ 14. The proposer emitted an unverified candidate bound 74 against `U=72` after two LP solves; **not a certificate**, no guard widened. Exact `OPT=72`. |
| multi-07 | `27d9df9b6349a4e68b0196de983b2aa678dbde82c843009f4b152cc1454762c8`, tie-rich n=14 draw 81, (5,11) | `LB=U=17`. Full forced LP optimum verified. Exact `OPT=16`. |

**INFERENCE.** All three ties are incumbent-limited at the verified forced LP optimum, not failures to solve that LP. For each, a better feasible tour exists by the scoring oracle, but no better tour was fed to the measured run. There were no timeouts or numerical aborts. All 96 distinct pairs were called through T1; on 95 it verified a full exact LP optimum, on one it refused the cost domain.

## Negative controls

**SOURCE.** The retained n=5 witness `3483df0cd9f209375dfcfd5a83e04030759bc44aeebcaf9203b60c0ea1016e6f`, edge (0,1), is in **6 of 12** optimal tours of cost 9. The retained n=8 witness `e69b5cbf63311fcc521a79e3d668bd74f13c2c51d27147bfcc73535a2254253e`, edge (0,2), is in **1 of 13** optimal tours of cost 10. Pinned canonical enumeration reproduced both and the replay verifies explicit optimal tours containing and omitting each edge. The forced LP check returns equality, respectively 9 and 10, so neither optional edge is excluded. These are controls from already-killed rules, not counterexamples to the two rules in this card.

## Evidence and scope

**SOURCE.** Parent commit `28dab15174caa3fd73d207a4192d1d9b1e5a2f46`; prospective remote freeze `5f992bdecb3ce72f5ad0e776e745a68b0d308699`. Author run **11:06:54Z–11:06:56Z, 2026-12-19**; verifier-only replay **11:07:21Z–11:07:22Z**. See `INPUT-SOURCES.json` and `REPLAY.md` for paths and hashes. Each raw development matrix was regenerated for a named firing-group only, from its case's published family, size and draw, then byte-bound by the original matrix ID. The T1 proposer and independent exact checker are unchanged; start cuts come from the independently verified original cheap screen, matching T2's earlier sampled replay. Cases with several target edges share only their incumbent and original cut seed. Labels are checked afterward; all 96 target pairs are E, none protected. Public replay records keep exact certificate data but not raw development matrices. Those matrices can be regenerated from the pinned public sources or checked against the separately bound cost tape. The two previously published control matrices are included.

**INFERENCE.** This is a finite description of the proof budget and source ledger, not a claim that either fit rule predicts exclusion, causes a certificate or beats any-fit. The logical saturation and boundary dominance corrections concern T3/T4, not these original-context firing masks or their per-edge LP verifications; do not read this as a residual-context result.
