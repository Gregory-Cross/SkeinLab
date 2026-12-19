# Card 0044: one suffix is not one dimension

**SOURCE · Finite result.** In the inherited selected four-column grid cuts, the proposed support spans the whole necessary-filter CKN right kernel at both new widths. In the cylinder, one actual suffix does not force exact-completable CKN rank one: the first counterexample in the panel is already at frontier 6. Actual compatibility and CKN projection answer different questions.

## Frozen width-6 and width-8 census

| Support | Frontier | All stages | Both-side capacity admits | Suffix descriptors per stage, with frequencies | Exact-complete CKN ranks, with frequencies |
|---|---:|---:|---:|---|---|
| Grid | 6 | 14 | 2 | 0 × 8; 1 × 2; 2 × 4 | 0 × 12; 1 × 2 |
| Grid | 8 | 14 | 2 | 0 × 8; 1 × 2; 5 × 4 | 0 × 12; 1 × 2 |
| Cylinder | 6 | 26 | 6 | 0 × 15; 1 × 3; 2 × 8 | 0 × 20; 1 × 3; 3 × 3 |
| Cylinder | 8 | 23 | 6 | 0 × 12; 1 × 3; 5 × 8 | 0 × 17; 1 × 3; 4 × 3 |

Every side at every stage exhausted under the frozen 10 million decision-node cap. All graphs had width-matching stages. Each stage is named by graph, frontier, reserved edge and zero-based event index. All 77 manifests and ranks are in the four width-6/8 JSON files, including stages where one or both degree bounds failed. We enumerated both sides there too, because absence of a prefix cannot by itself establish the suffix count.

On the historical selected grids, the triples (degree-legal forest, necessary-filter, exact-completable CKN rank) are 4/3/1 at event 64 for frontier 6 and 8/7/1 at event 84 for frontier 8. The corresponding selected cylinders have ranks 4/4/3 at event 71 and 8/8/4 at event 91. In particular the grid's one-dimensional loss under the necessary filters is not invariant under adding the wrap edges. The selected cuts have different boundary geometries, so this is a result about the inherited selection procedure on these families, not a controlled one-edge intervention on a fixed cut.

**SOURCE · Separating case.** Cylinder 6, reserved (0,1), event 71, boundary (0,1,16,17,18,21): one suffix, four completable prefix descriptors, and exact-completable CKN rows 0x2, 0x3, 0x7, 0x6, spanning three dimensions. The unique suffix is (01)(25)(34) in ascending port indices. Its concrete edges are (0,1),(16,22),(17,23),(18,23),(21,22). Exact compatibility has a single column with four ones, hence rank one. Conversely on the same cylinder at event 7 with reserved (0,1), actual incidence has rank one with two suffix descriptors. Actual incidence with one suffix always has rank at most one by column count; its converse fails, and the CKN counterpart is false.

## Wider inherited selected grid cuts

| Frontier | Event | Prefix decision nodes / covers | Raw / necessary / complete descriptors | Suffix descriptors | CKN ranks | CKN deficiencies | Actual rank |
|---:|---:|---|---|---:|---|---|---:|
| 16 | 164 | 344,108 / 68,713 | 610 / 377 / 1 | 1 | 128 / 127 / 1 | 0 / 1 / 127 | 1 |
| 18 | 184 | 1,496,901 / 299,948 | 1,597 / 987 / 1 | 1 | 256 / 255 / 1 | 0 / 1 / 255 | 1 |

Only the necessary possible-connectivity check rejects among the raw descriptors: 233 and 610 respectively. Both side searches exhausted. In GF(2), bit i refers to CKN orientation i using the sorted ports and 0034's bit convention. At width 16 the candidate support is {63,95,111,119,123,125,126,127}; at width 18 it is {127,191,223,239,247,251,253,254}. The candidate is nonzero, orthogonal to every necessary row on each panel, and independent rank checks give codimension one; therefore it spans the entire right kernel of each specified necessary CKN matrix. This is a finite proof for the two frozen cuts, not an assertion for larger t, other cuts, exact-complete rows, or physical suffix columns.

## Replay and checks

Freeze: c2763092c5d9a3ba3ec19904dcdfcd4ffc366cbf. The census reuses the pinned Card 0034 side enumerator and necessary filters from 39c49d82009fb2755a13a5d1962a3d5a25ea10f8. The wrapper independently regenerates events; the separate 0031 selector excerpt at d1e51d930ed5a58335aca705fe63bc21087eb48f verifies total and capacity-admitted stage counts plus each selected event, close, boundary, interior, past and score in all six measured geometries and two historical controls.

Each side enumerates exact boundary degree one, interior degree two, and no cyclic component. The reserved edge belongs to the suffix. A side's paths partition that side's required vertices; contraction yields a perfect matching on the ports. Combining the two sides gives a full tour exactly when their two colored matchings form one alternating cycle. The independent check follows the composition of the second mate after the first mate starting at port 0: for a single alternating cycle the orbit length is half the boundary size. This agrees on every comparison with 0034's multigraph connectivity, preserving multiplicity of coincident pairing edges. Both methods compared all CKN and actual incidence rows in the census, and ascending/descending elimination checked every rank. Completableness was checked to imply passage through the necessary filters in every computed row.

    python -B run44.py c2763092c5d9a3ba3ec19904dcdfcd4ffc366cbf
    python -B check31.py

The two wider JSON receipts bind the necessary-row streams by SHA-256 and include a full completion witness and geometry. No universal law, independent team review, or mainline installation is claimed.

**INFERENCE.** No unconditional “deficiency = 1” follows from a nonforced suffix. On this sweep the exact layer can have rank 0 with multiple suffix descriptors, and the selected necessary-layer one-dimensional kernel on grids vanishes on cylinders. To pursue an all-width identity, one needs a characterization of the parity imposed by the possible-connectivity filter at the selected grid cuts plus a family of independent surviving rows of codimension one. Neither a uniform identity nor this rank lower bound was established beyond the reported cuts.
