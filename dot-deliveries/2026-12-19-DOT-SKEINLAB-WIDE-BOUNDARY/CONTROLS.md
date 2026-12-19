# Card 0031 controls: exact ranks, no times

**SOURCE: separately disclosed planted controls reach the expected dimensions.**
These 12 fixed-cut tests are not natural samples and are not solves. Each direct enumerated witness set equals its separately constructed seeded/perturbation witness set, before and after feasibility gates. A checked witness is an owned forest of paths with precisely the boundary vertices of degree one, the processed interior vertices of degree two and the other vertices of degree zero. A rank only concerns one fixed degree profile. No result below is extrapolated to a natural support.

| t | CKN cap | Full planted raw = rank | Fixed-two-orientation raw = rank | Inherited 0023 raw, rank before filters | Inherited raw = rank after filters | Inherited connectivity rejections |
|---:|---:|---:|---:|---:|---:|---:|
| 14 | 64 | 64 | 16 | 27, 8 | 8 | 19 |
| 16 | 128 | 128 | 32 | 81, 16 | 16 | 65 |
| 18 | 256 | 256 | 64 | 81, 16 | 16 | 65 |
| 20 | 512 | 512 | 128 | 243, 32 | 32 | 211 |

**SOURCE.** The existing [0023 source final and stress table](https://github.com/Gregory-Cross/SkeinLab/tree/0a6bffb0f049b511fc55241db40e98735b1620c8/dot-deliveries/2026-12-19-DOT-SKEINLAB-BOUNDARY-WIDTH) report the inherited figures in the fifth column, not universal-cap attainment. We reinstantiate the pinned original stress support and take the direct cut after all block interiors and selected spokes, with its actual prescribed suffix edges unprocessed. This is a direct equivalent for those profile numbers, not a rerun of the entire old dynamic program or a claim that card 0023 applied the present filters. All preset spokes are forced by the processed boundary degrees. Each internal K4 requires one of its three perfect matchings; any two-port block contributes one. Connectivity in the present direct-cut replay removes all choices using the local pairing that closes a component alone against the original suffix. The remaining two choices per K4 keep the rank; capacity, static parity and positive-demand parity remove no other control rows.

**INFERENCE.** In the planted support take groups {0}, {1,2}, {3,4}, …, {t−1}; processed edges are exactly the union of complete bipartite edges between consecutive groups. Any perfect matching has odd crossing count at each cut ending in an odd-sized prefix, and at most two edges can cross there because the last group has at most two vertices. Consequently each cut has exactly one crossing edge and each internal group presents one left and one right port. The two port assignments in each of t/2−1 groups are precisely the standard CKN choices. The restricted control forces the first two choices, hence one quarter of the basis. The future support has its own copy of the full chain linked by one spoke to each boundary vertex; for each row the complementary CKN code on that copy gives an explicitly verified Hamilton cycle on this constructed instance. This last check certifies these particular control rows; it does not turn general future screens into sufficient conditions.

**SOURCE.** The field projection uses the standard [Cygan–Kratsch–Nederlof basis](https://arxiv.org/abs/1211.1506), Definition 3.1 and Theorem 3.4 (checked 2026-12-19 UTC), as cited by the pinned 0023 rank bridge. We distinguish connectivity of the union of the two matchings from weights or rational rank. The proposer computes compatibility by alternating two-edge motions; replay independently traverses the union graph, checks every row bit against every column, and verifies XOR witnesses and distinct highest pivot bits. Each dependent raw row is expressed using the corresponding pivot rows; the count of independent pivot rows equals rank on the recorded family. Per-row numbers, edge ownership, witness edges, states, rejection witnesses, and XOR reductions are in the generated JSONL.

**Replay.** Stage the author postimage as `controls31.py` in scratch; obtain the read-only pinned constructor bytes using:

```sh
git show 0a6bffb0f049b511fc55241db40e98735b1620c8:dot-deliveries/2026-12-19-DOT-SKEINLAB-BOUNDARY-WIDTH/postimage/author/instances23.py.txt > instances23.py
python -B controls31.py --freeze /path/to/0031/FREEZE.md --instances23 instances23.py --out /path/to/new/control-replay
sha256sum /path/to/new/control-replay/control-rows.jsonl
```

Verify that the new `control-summary.json` and `control-rows.jsonl` match the seal or regenerated-summary digest. No hidden traces, original benchmark optimum, or exact solver are needed. No timing evidence is produced.
