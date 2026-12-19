# Verdict: all 1,764 quotient entries match after reindexing; the rank matches

**SOURCE.** Before looking, the independent quotient and nine ranks were published in the immutable [numerical seal](https://github.com/Gregory-Cross/SkeinLab/commit/8347fdeaa9564284db63e5139aa834df58f32606). The branch tip was verified at that seal, then the pinned public certificate and handoff were opened. There was no substantive disagreement: the unaligned arrays differ at 1,483 cells solely because their coordinate order differs. All 42 orbit sizes and all 1,764 entries match after a simultaneous row and column permutation. No transposition or rescaling is needed.

**SOURCE and INFERENCE.** The [project's definition at the pinned commit](https://github.com/Gregory-Cross/SkeinLab/blob/c1f8031ceb42396965c754ee2143e68753c7bb83/handoffs/KRQ-LEMMAS.md) writes parts increasing and counts target-orbit matchings against a representative, with no normalization. We write parts decreasing and sort those tuples lexicographically. Let p be the permutation obtained by sorting our zero-based partition indices on the **reversed** tuples, also lexicographically. Then `Q_project[i,j] = Q_sealed[p[i],p[j]]` and `v_project[i] = v_sealed[p[i]]`:

```text
p = [0,1,6,2,14,7,23,3,15,10,30,8,24,18,35,4,16,11,31,26,21,
     38,9,25,19,36,13,33,28,40,5,17,12,32,27,22,39,20,37,34,29,41]
```

**SOURCE.** Reindexed compact JSON (matrix rows only, no spaces or final newline) has the same SHA-256 as the sealed matrix. See [the exact comparison receipt](logs/postseal-comparison.json). The original [certificate JSON](https://github.com/Gregory-Cross/SkeinLab/blob/c1f8031ceb42396965c754ee2143e68753c7bb83/results/a6a/matchings-orbit-rank-t20.json) and [KRQ.md](https://github.com/Gregory-Cross/SkeinLab/blob/c1f8031ceb42396965c754ee2143e68753c7bb83/handoffs/KRQ.md) are data and report sources; none of their referenced runtime code or tests was opened or run. Both report rank **224,617,107** at t=20, and the handoff matches all nine sealed widths.

**SOURCE.** [Curticapean–Lindzey–Nederlof, Theorem 4.4](https://arxiv.org/pdf/1709.02311), accessed 2026-12-19 UTC, gives the sum of the dimensions of the doubled shapes not containing (2,2,2). In the post-seal comparison we evaluated exactly that criterion with factorial/Vandermonde tableau dimensions (not the producer's hook loop); all nine values match.

Recompute this receipt with `python -B compare.py RESULTS-SEALED.json project-t20.json KRQ.md` after retrieving only the two pinned comparison sources above. The exact original SHA-256 digests, seal, scope, and checked paths are in [INPUT_BINDINGS.json](INPUT_BINDINGS.json).
