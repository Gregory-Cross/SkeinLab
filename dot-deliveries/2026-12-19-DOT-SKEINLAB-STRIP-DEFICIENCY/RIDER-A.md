# Rider A | What the 512 cylinder witnesses can triangularize

**Verdict.** **No** for the delivered witness-versus-CKN matrix, even with independently chosen row and column permutations. **Yes** for the witness-versus-witness matrix using independent permutations; a short 9-bit ordering realizes it. **No** for the latter under a common row-and-column permutation. These are different matrices, not contradictory answers.

**SOURCE.** Replay opened the [public 0031 cylinder input and four basis shards](https://github.com/Gregory-Cross/SkeinLab/tree/d1e51d930ed5a58335aca705fe63bc21087eb48f/dot-deliveries/2026-12-19-DOT-SKEINLAB-WIDE-BOUNDARY/logs/cylinder-t20), matched their SHA-256 values to the pinned delivery manifest, and recovered the 512 distinct labelled matchings by walking the concrete past-edge paths, not by assuming the recorded matching fields. The active order is [0,20,44,45,…,60,63] at stage 211 after forgetting 62; the reserved edge is (0,20). Call the 512 matchings P[0],…,P[511] in displayed shard order. The symmetric indicator H(P,Q) is one when their alternating union is one spanning cycle; parallel copies from distinct matchings are allowed. The input graph, witnesses and weights (none) were unchanged.

## 1. The delivered projection cannot be triangularized

**SOURCE/COMPUTED.** The independently generated matrix R[i,j] = H(P[i], CKN[j]) matches every delivered projected-row byte and has GF(2) rank 512. It has 54,658 ones, row support sizes range from 10 to 384, and 364 diagonal positions are zero. None of the delivered P[i] is literally one of the 512 standard CKN matchings for this boundary order.

**INFERENCE/PROOF.** An upper unitriangular square 0/1 matrix must have a row with exactly one 1 (its last row); for lower triangular use its first row. Independent permutations preserve the multiset of row support sizes. Here even the smallest row has 10 ones. Consequently **no** pair of row/column renamings, including 9-bit labels, can make this matrix triangular with a nonzero diagonal. This says nothing against ordinary elimination that mixes rows.

**SOURCE/COMPUTED.** A separate support certificate is replayable from the JSON: in the listed full support permutation, rows 0 and 1 use columns 7 and 15. All four entries in this 2×2 minor are one, so switching those two assignments gives a second full support permutation. The JSON contains both 512-entry permutations, the two labelled row and column matchings, and the four alternating cycles. A triangular matrix with nonzero diagonal supports exactly one permutation: its singleton row forces the corresponding diagonal, and induction forces all the rest.

## 2. The self-matrix does have a compact ordering

**SOURCE/COMPUTED.** The companion S[i,j] = H(P[i],P[j]) was computed independently of the stored projected rows: GF(2) rank 512, 5,176 ones, every original diagonal entry zero. Thus no single common permutation can triangularize it with nonzero diagonal.

**SOURCE/COMPUTED.** Define O by running these lists in the indicated order:
`254,253,…,0; 256,511,255; 257,258,…,510`. Give P[O[a]] the 9-bit code a. Replay verified all 262,144 entries:

- H(P[O[a]], P[O[b]]) = 1 when a+b=511.
- H(P[O[a]], P[O[b]]) = 0 when a+b>511.

Hence use O for rows and its reverse for columns; with column code b' = 511−b (the 9-bit complement), all entries below the ordinary diagonal are zero and the diagonal is all ones. The unique support partner in original indices is i xor 256 except for the two swaps 0↔255 and 256↔511. The checker also found a general graph-topological ordering without this compact formula and verified both.

**INFERENCE.** This is a fixed-data complementary code on the *self*-matrix, not a genuine derivation from nine independent geometric decisions and not an all-width theorem. The particular map does not force bitwise subset inclusion: row code 254, transformed column code 256 is a 1 but 254 is not a bitwise subset of 256. A literal Boolean subset-incidence matrix would have 3^9 = 19,683 ones, unlike either matrix here. Full rank alone would not justify these ordering results.

## 3. Exactly which "noncrossing"?

**SOURCE/COMPUTED.** Place vertices on a formal circle in the recorded order `0,20,44,45,…,60,63` (up to rotation or reversal). Draw straight chords for each perfect matching. A crossing is strict interleaving of four distinct endpoint positions, a<c<b<d when pairs are (a,b) and (c,d). The numbers of witnesses with respectively 0, 1, 2, and 3 crossings were **2, 128, 127, 255**. The noncrossing rows were **255 and 511**; the receipt gives their full labelled matchings. This is a count on the 512 delivered witnesses, not on all feasible matchings or on the old 1,200-row search tape.

**SOURCE/COMPUTED.** In the natural concentric-cycle embedding of the original cylinder, ring number is vertex // 20, and vertex % 20 proceeds cyclically in each ring. Face-dart replay in the connected past-edge support gives a maximum of 18 active vertices incident to one face, with or without the reserved edge. The maximizing face includes exactly 44–60 and 63; it includes neither 0 nor 20. The code checks the connected genus-zero Euler count and logs incident endpoints.

**INFERENCE.** The formal chord convention is reproducible, but this embedding provides no single face of the past support containing every boundary vertex. The count 2/512 is not a claim that other witnesses have crossings in the original planar graph, or about cofaciality in every embedding.

## Replay

Use Python standard library and Card 0031's public witness folder in scratch. Strip .txt if this script is delivered as a postimage. Use an authenticated freeze marker whose only text is the published 0034 freeze commit:

```sh
python -B rider_a.py path/to/card0031/logs/cylinder-t20 RIDER-A.json --freeze-marker FREEZE_OK
```

**SOURCE.** The replay checks the full CKN t=20 complement control, triangular/ambiguous support controls (including an alternating cycle of length three after contraction), and crossing/nesting controls. The run log retains the original failed exploratory symmetric assertion and every follow-up; the JSON records UTC boundaries of the final control and witness passes separately. No whole-instance solve, preprocessing, or boundary relabelling in the original support was performed.
