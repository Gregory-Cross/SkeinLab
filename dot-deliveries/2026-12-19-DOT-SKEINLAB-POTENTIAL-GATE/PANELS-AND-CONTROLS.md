# Independent original-panel and paired-control replay

**SOURCE.** Card 0030 is pinned to `28dab15174caa3fd73d207a4192d1d9b1e5a2f46`. Its T0 `METHOD.md`, `postimage/author/bench30.py.txt` and public `logs/{TINY,RANDOM}-CENSUS-*.csv` bind the original small instance order, original cost generator, IDs and independent-label counts. The frozen tiny quotient is 792 five-city representatives over costs 1–3 and 156 six-city representatives over costs 1–2. Tiny `draw` is the little-endian radix code of the quotient representative. For each n=7,8, one `Random(30000+n)` generates 128 iid matrices over costs 1–3 followed by 128 over 1–20. The zero-based lex edge order is used throughout.

**SOURCE.** `build_panels36.py.txt` exactly recovered all 1,460 cost vectors, verified every named case's SHA-256 over its original symmetric matrix representation, matched public order/offsets, and re-enumerated every undirected tour to check the objective, optimum-tour count and exact E/O/R incidence mass in each case. The output carries actual per-edge labels and optimal-tour incidence counts, not only census totals. Tiny: 948 cases, 10,260 edges, E/O/R 3,103/4,386/2,771. Random: 512 cases, 12,544 edges, E/O/R 7,492/2,225/2,827. See `panels.utc.log` for independent source hashes, after-freeze timestamps and totals. No held-out input was opened.

**SOURCE.** The original T2 rule files are sealed before examining these tiny/random labels. Each 0030 arm locks at most eight unrestricted-any and eight multi-fit rules. Deduplicating by complete canonical atom list within an arm leaves 9 base and 13 expanded identities. These 22 are arm-tagged: e.g. base/multi-08 is not expanded/multi-08. `public_arms36.py.txt` verified the lock-file SHA and all public firing incidences, then independently compared distinct hard-E unions:

| Original scope | Unrestricted any-fit | Multi-fit |
|---|---:|---:|
| Base, all locked | 283 | 283 |
| Expanded, all locked | **317** | **310** |
| Base, old finite survivors | 31 | 31 |
| Expanded, old finite survivors | **201** | **190** |

The denominator for those original-development counts is 26,506 hard E across 6,360 named graphs (375,180 edge rows). The any-fit control covers more in the expanded arm; these are not proof counts or new-gate survivors. SHA and per-rule control records are in `public-arms.json`.

**SOURCE.** `proposal_baseline36.py.txt` re-emitted the pinned original columns for each small graph at zero shift, took the exact integer context predicates from the 0030 source, and logged conditional scope. This is a numerical applicability replay only, not a new exact kill procedure. All 9 base rules apply on all tiny and random graphs. Expanded any-03 and any-05 apply on all graphs. Each of the remaining 11 has the **same** applicability set: 302/948 tiny and 494/512 random. `applicability.json` names the 646 tiny and 18 random IDs on which these 11 abstain, with hashed IDs in original publication order. The original 0030 fixed tests were permitted to stop at first kill; our full zero-shift scopes may contain further advisory triggers past that stopping point.

**SOURCE / INFERENCE.** The pinned `graph18.py` curvature routine's neighbour count is `min(8,n-1)`. Thus for n≤9 it selects every other city, so the symmetrized k-nearest graph is complete. Both `curvature__knn_edge` and the normalized `curvature__degree_max` are consequently constant, exactly 1, across all within-instance edges. The measured zero-shift tape verifies this for all 1,460 cases. Expanded multi-08's remaining fit is landscape; the apparent second curvature family supplies no variation on this corpus. Cost controls do not restore a second fit family.

**SOURCE.** The hook for a full rerun belongs downstream of the original column gate, threshold generation, pair/triple queue and candidate fingerprint, but upstream of both final greedy shortlists. Preserve the same candidate queue, thresholds and intersection limits, and verify unfiltered arm results against the 0030 locks before admitting updated candidates. An exact checker-proven counterexample kills; a missing exact feature or a refusal is unresolved; a finite complete clear is only a bounded result. Second genuine-family variation changes eligibility for the multi-fit shortlist, not for the unrestricted-any control.
