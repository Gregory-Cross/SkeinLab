# B1 design: exact answers and proved limits

The design of SkeinLab milestone B1, detailed enough to build. Its place in Track B is `TRACK-B-PLAN.md`, the drop-in for PLAN section 4.

**Labels:**
- **SOURCE:** a repository file or an outside paper, cited with its location; and the measured outputs of the prototype in `PROTO\` (`proto_b1.txt`, `proto_hard.txt`, `proto_hard_m4.txt`).
- **INFERENCE:** my own derivations, including the proofs of section 2.
- **PROPOSED:** everything this design asks the builder to do.

The prototype is pricing evidence, not the build: it was written outside the repository to measure costs and to test the lemmas on data. The build is written on its own card under SkeinLab's rules, for example no `/` operator (section 9).

## 1. Words

- **Instance.** A pair (n, c): the cities V = {0, ..., n−1} with n ≥ 3, and an integer matrix c on V × V with c(v, v) = 0.
  - It is **symmetric** when c(u, v) = c(v, u).
  - It is **metric** when it is symmetric and satisfies the triangle inequality.
  - An instance is identified by the SHA-256 of its canonical JSON: `"tsp:" + sha256({"n", "c", "symmetric"})`. The generator is provenance only. Every claim is about the matrix.
- **Tour.** A cyclic order of V, written as a sequence that starts at city 0.
  - For a symmetric instance, a sequence and its reverse are one tour.
  - The cost c(T) of a tour is the sum of c over its n consecutive pairs, including the return to 0.
  - **OPT** is the least tour cost. A tour is **optimal** if it costs OPT.
  - The **edges** of a symmetric instance are the unordered pairs of cities. The **arcs** of an asymmetric instance are the ordered pairs.
- **Certificate.** A finite object together with a function that a lemma of section 2 proves to be a lower bound on every tour's cost. The function is a small piece of exact code called the **checker**.
  - A **proposer** is any code that produces a certificate or a tour. It is not trusted. Any proposer may be swapped for another without touching a claim, because only checked outputs are claimed.
- **Dynamic program.** A table filled in an order that makes every entry a function of entries already filled. Here it is Held–Karp's table over pairs (subset, last city).
- **Linear program (LP).** Minimise a linear function over the rational points that satisfy finitely many linear equalities and inequalities.
  - The **simplex method** moves between corners of the feasible region. Its **tableau** is the matrix it updates.
  - **Bland's rule** picks the entering and leaving columns by least index. It prevents cycling.
  - **Duals** are the multipliers of the constraints.
  - A **cut** is a constraint added during the solve when a check finds it violated (**separation**).
- **Subgradient method.** Repeatedly move the multipliers in the direction of a violated degree condition, keeping the best bound found.
- **Hash rule.** Integers drawn from the SHA-256 of a canonical string that names the generator, its parameters and the index. It is deterministic and uses no `random` module (SkeinLab's convention).
- **Work counter.** A count of named elementary operations: arcs relaxed, pivots, tours enumerated, moves tried. Claims about cost use work counters. Wall time is an observation of one machine only.
- **Gap.** The gap is U − ⌈L⌉, for a checked tour of cost U and a certified bound L.
  - With integer costs, a gap of 0 proves the tour optimal (L3a).
  - When OPT is known, the gap splits into a **tour gap** U − OPT and a **bound gap** OPT − ⌈L⌉.

## 2. The lemmas behind every certificate (INFERENCE; each with a proof)

Each bound claim rests on one of these lemmas. PROPOSED: Claude A routes one independent review of lemmas L1 to L6 together with the checker code. The lemmas then enter the store as `proof` claims, with the review binding the exact bytes (claims.py lines 24-26 and 79-92), and every bound claim lists its lemma in `rests_on`. Until that review exists, bound claims read unknown and name the missing lemma. That is honest, and it costs one review card.

Under A6-R3 (PLAN section 5, line 107 as of 03:55 on 2026-12-16), a `proof` claim also records the SHA-256 of:
- the review file and the proof file;
- the exact source of the definitions the proof is about, and of everything in the code they use;
- those definitions' values on a finite probe that the claim names.

For B1 these are:
- the checker modules, and everything they import;
- a probe made of the acceptance and mutation cases of section 8.

So a change to a checker reopens its lemma's review by itself, which is what we want.

**L1 (dynamic-program potential).** Fix city 0 as the start, and let V' = V ∖ {0}.
- **Potential.** A potential is an integer g(S, j) for every j ∈ S ⊆ V'. It must satisfy:
  - (i) g({j}, j) ≤ c(0, j) for every j;
  - (ii) g(S ∪ {k}, k) ≤ g(S, j) + c(j, k) for every j ∈ S and k ∈ V' ∖ S.
- **Claim.** With L(g) = min over j of g(V', j) + c(j, 0), every tour costs at least L(g). This holds for symmetric and asymmetric instances alike.
- **Proof.** Take a tour 0, v₁, ..., v_{n−1}, 0.
  - By induction on i, g({v₁, ..., v_i}, v_i) ≤ c(0, v₁) + ... + c(v_{i−1}, v_i). The base case is (i), and each step is (ii).
  - At i = n − 1, add c(v_{n−1}, 0). ∎
- Held–Karp's own table f satisfies (i) and (ii), and L(f) = OPT.
- **Checker.** It tests (n−1) + (n−1)(n−2)·2^(n−3) inequalities and recomputes the minimum. That is 3,932,160 inequalities at n = 17, the prototype's arc count (SOURCE, `proto_b1.txt` section 5).
- The checker never minimises. So a defect in the dynamic program cannot make an invalid bound pass.

**L2 (subtour certificate, symmetric).**
- **Data:**
  - rationals π_v, one for each city;
  - a list 𝒮 of sets with 1 ≤ |S| ≤ n − 1;
  - rationals μ_S ≥ 0.
- **Reduced cost.** For an edge e = uv, r_e = c_e − π_u − π_v − Σ_{S ∈ 𝒮, e crosses S} μ_S.
- **Claim.** Every tour costs at least L = 2Σ_v π_v + 2Σ_S μ_S + Σ_e min(0, r_e).
- **Proof.** Let x be the 0/1 incidence vector of a tour. Then
  c·x = Σ_e r_e x_e + Σ_v π_v x(δ(v)) + Σ_S μ_S x(δ(S)),
  where x(δ(v)) = 2 and x(δ(S)) ≥ 2, because a tour crosses every proper cut at least twice. Since x_e ∈ {0, 1}, r_e x_e ≥ min(0, r_e). Together with μ ≥ 0, this gives c·x ≥ L. ∎
- **Every π and every μ ≥ 0 gives a valid bound.** So the LP solver is only a proposer, and a wrong solver can only weaken the bound.
- The same inequality holds for every point of the subtour polytope, since 0 ≤ x ≤ 1 there. So L ≤ LP value, with equality for optimal duals.
- The empty list 𝒮 gives the **degree bound** (the fractional 2-matching bound).
- Cf. Neumaier and Shcherbina (2004), "Safe bounds in linear and mixed-integer programming", on safe dual bounds with finite variable bounds. Here the bounds 0 ≤ x ≤ 1 hold for every tour.

**L2a (subtour certificate, asymmetric).**
- **Data:**
  - α_v for each city's outgoing arcs;
  - β_v for each city's incoming arcs;
  - sets S with μ_S ≥ 0, for the constraints x(δ⁺(S)) ≥ 1.
- **Claim.** Every tour costs at least L = Σα + Σβ + Σμ + Σ_a min(0, r_a), where r_a = c_a − α_tail − β_head − Σ_{a leaves S} μ_S.
- **Proof.** The same as L2. A directed tour has out-degree 1 and in-degree 1 at every city, and leaves every proper nonempty set at least once. ∎
- The empty list gives the **assignment bound**.

**L3 (derived bounds).**
- **(a) Ceiling.** If c is an integer matrix, every tour cost is an integer. So OPT ≥ ⌈L⌉, and a checked tour of cost ⌈L⌉ is optimal.
- **(b) The 1-tree bound with integer potentials.** Take integers p_v and an integer D ≥ 1, and set c'_e = D·c_e + p_u + p_v.
  - **1-tree.** A 1-tree is a spanning tree on V ∖ {0} together with two edges at 0. Let T(c') be the least 1-tree cost.
  - **Claim.** Every tour costs at least (T(c') − 2Σp) ÷ D.
  - **Proof.** A tour minus city 0 is a Hamiltonian path, so a tour is a 1-tree, and c'(T) ≥ T(c'). Every city has degree 2 in a tour, so c'(T) = D·c(T) + 2Σp. ∎
  - The computation uses integers only. The certificate is (p, D).
  - The checker recomputes T(c') with Kruskal's algorithm. The proposer uses Prim's, so a fault in one is not repeated in the other.
  - The best real p gives the subtour LP value (Held and Karp 1970). Integer p in units of 1/D approach it.
- **(c) Reduced-cost fixing.** Take an L2 certificate with bound L and reduced costs r.
  - **Claim.** Every tour that uses e costs at least L + max(0, r_e). Every tour that avoids e costs at least L + max(0, −r_e).
  - **Proof.** In L2's sum, replace the term min(0, r_e) by r_e (when x_e = 1) or by 0 (when x_e = 0). ∎
  - **Consequences:**
    - a_e ≥ ⌈L + max(0, r_e)⌉ and b_e ≥ ⌈L + max(0, −r_e)⌉ (section 1's labels).
    - Given a checked tour of cost U: if ⌈L + max(0, r_e)⌉ > U, then e is **excluded**. If ⌈L + max(0, −r_e)⌉ > U, then e is **required**.
    - The inequality must be strict. Equality fixes nothing, because an optimal tour that ties may use e.
  - These are one-sided label answers. They are what B1 can say about labels at T3, where exact labels cost too much.

**L4 (changing one edge's cost).** a_e is the least cost of a tour that uses e, and b_e is the least cost of a tour that avoids e.
- **Claim.** For any integer x, the optimum of c + x·1_e is min(a_e + x, b_e). So:
  - min(a_e, b_e) = OPT;
  - e is in every optimal tour if a_e < b_e, in some but not all if a_e = b_e, and in none if a_e > b_e;
  - the status changes exactly at x = b_e − a_e.
- **Proof.** Every tour either uses e, and its cost moves by x, or avoids e, and its cost does not move. ∎
- The lemma holds for any matrix. A changed matrix may leave its family; for example, a metric instance can become non-metric. Its family membership is recomputed and recorded.

**L5 (two-neighbour bound).** For n ≥ 3, every tour costs at least ½ Σ_v (the sum of the two cheapest edges at v).
- **Proof.** Every city has exactly two tour edges at it, and every edge has two ends. ∎
- For an asymmetric instance: max(Σ_v least outgoing arc, Σ_v least incoming arc).

**L6 (the optimal tours, from the table).**
- **Claim.** A tour 0, v₁, ..., v_{n−1}, 0 is optimal if and only if three conditions hold:
  - every prefix is **tight**: f({v₁..v_i}, v_i) equals the prefix's cost;
  - the last city attains OPT, that is, f(V', v_{n−1}) + c(v_{n−1}, 0) = OPT;
  - each step is tight: f(S, j) = f(S ∖ {j}, i) + c(i, j).
- **Proof.** If some prefix were not least, swapping in a cheaper one would give a cheaper tour. The converse follows by adding up the tight steps. ∎
- So walking back over tight steps lists exactly the optimal tours. On symmetric instances each tour is found twice, once in each direction.
- With a cap K the listing either finishes, or stops with "at least K" and its stop recorded.

## 3. Census

**Families** (PROPOSED). Each has an exact hash-rule generator. All values are integers, and city labels are shuffled by the hash rule, so that no family reveals its structure through the order of labels.

| Id | Family | Rule | Metric | Priced in PROTO |
|---|---|---|---|---|
| F1 | euc-ceil | integer points in [0, 100]²; c = ⌈Euclidean distance⌉, computed exactly as `isqrt(s − 1) + 1` for squared distance s > 0 | yes: ⌈a⌉ + ⌈b⌉ ≥ a + b ≥ c' and ⌈c'⌉ is the least integer ≥ c' (INFERENCE). Nearest-integer rounding is not metric | yes |
| F2 | circle | rational points on a circle: x = R(q² − p²)/(q² + p²), y = 2Rpq/(q² + p²), with hash-chosen p and q; rounded to integers exactly (`qdiv` and floor), jitter in [−J, J] by the hash rule, then as F1 | yes | no (same cost as F1) |
| F3 | clustered | 2 to 4 centres in [0, 100]², cities at centre + offset in [−r, r]², then as F1 | yes | no |
| F4 | unif-sym | c(u, v) uniform in [1, 100] | no | yes |
| F5 | band | c(u, v) in [50, 100] | yes: any two weights sum to at least 100, which is at least any one | yes |
| F6 | w12 | c(u, v) ∈ {1, 2} | yes: 1 + 1 ≥ 2 | yes |
| F7 | small-range | c(u, v) in [1, 4] | no | yes |
| F8 | asym | c(u, v) in [1, 100], not symmetric | — | yes |
| H1 | two triangles joined by paths | triangles of weight-2 edges, joined by three paths of m inner cities with unit edges; shortest-path closure; n = 6 + 3m | yes | yes, m ≤ 4 |
| C1 | four-city | D:2373-2383, λ ∈ {0, ..., 4}, and the moved penalty | as given | yes |
| C2 | relabelled copies | a hash-chosen permutation of a T1 instance | as its source | — |

**Why these families** (INFERENCE from the prototype; SOURCE `proto_b1.txt` sections 3b and 4).
- On F1, F4 and F5 the gap after the ceiling is almost always zero. ⌈subtour LP⌉ = OPT on about 95% of instances with n ≤ 14, and on every instance at n = 14 (16 of 16).
- So "the gap is the score" would score nothing at small n on these families alone.
- **H1 (hard for the LP).** It reaches the published maximum ratio of OPT to the LP bound at every size measured:
  - 10/9 at n = 6, 7/6 at n = 9, 6/5 at n = 12, 11/9 at n = 15;
  - and 26/21 at n = 18, the published maximum among half-integral instances there.
  - In every case OPT = 10 + 4m and LP = 9 + 3m (SOURCE `proto_hard.txt` and `proto_hard_m4.txt`).
- **F6 and F7 (many ties).** At n = 9 they give 143 and 97 optional edges over 10 instances. F1, F4 and F5 give 0, 0 and 12 (SOURCE `proto_b1.txt` section 3b).
- **The tiers in T3.** They supply the instances where OPT is unknown and the gap is a real score.

**Tiers** (PROPOSED counts for the full configuration; the quick configuration uses about a quarter):

| Tier | n | Exact methods | Instances per family per n (discovery) |
|---|---|---|---|
| T1 | 4 to 10 | brute force; dynamic program and its certificate; all optimal tours; exact labels a_e and b_e | 12 (F1-F8); C1 in full; C2: 2 per family per n |
| T2 | 11 to 14 | dynamic program and its certificate; all optimal tours up to the cap; exact labels for n ≤ 12 | 8 (F1-F8); H1 for m = 2 and 3 |
| T3 | 20, 30, 40, 60 | no OPT: U, L and the gap; one-sided labels from L3c | 6 (F1-F7); F8 at n = 20 and 30 |

**F6 at small n is a census, not a sample** (PROPOSED).
- Up to relabelling, an F6 instance is the graph of its weight-1 edges. The graphs on n vertices number 11, 34 and 156 for n = 4, 5 and 6 (OEIS A000088; to be cross-checked by a Burnside count, as Track A does).
- So random F6 samples at n ≤ 6 repeat themselves, and repeats are not independent cases.
- B1 enumerates them completely, which gives an `enumerated-with-coverage` claim. Track A's `enumerate_census` refuses k = 0 (census.py line 25), so this needs a k = 0 canonical form. That is a small change, to be priced on the build card.
- Above n = 6, every family is deduplicated up to relabelling. A cheap invariant (sorted rows, then the sorted list of rows) screens candidates, and an exact isomorphism search runs only on collisions.

**The held-out split** (PROPOSED).
- Its specification is frozen in the store before the look: families, sizes, counts and the generator version.
- The instances are generated inside `HeldOut.look`, with a salt that names the split, as A6 does (holdout.py lines 83-94).
- `look` today hashes items as graphs (holdout.py lines 112-115). B1 needs an item encoder for instances; a one-function change.
- **The frozen queries:** the conjectures of section 7 (for example "⌈LP⌉ = OPT on at least 90% of F1 instances at n = 12", "⌈1-tree⌉ = ⌈LP⌉ on every instance", and "H1 gives OPT = 10 + 4m and LP = 9 + 3m").
- **Held-out values of m for H1.** I have already seen m ≤ 4, so H1's held-out case must be m = 5 (n = 21).
  - At n = 21 the dynamic program needs about 20·2^19 ≈ 10⁷ entries. That is feasible only with a compact table: a standard-library `array` of integers, about 80 MB (INFERENCE).
  - Otherwise the case waits for B3's branch-and-bound proof trees.
  - This is risk R7.

## 4. The exact solver

**Brute force** (T1; `enumerated-with-coverage`).
- It enumerates tours with city 0 first. Symmetric instances use v₁ < v_{n−1}, which gives (n−1)!/2 tours. Asymmetric instances give (n−1)! tours.
- The coverage check is the count itself.
- It yields OPT, every optimal tour and the exact labels at once.
- **Cost:** 181,440 tours in 0.16 s at n = 10, and 1,814,400 in 1.9 s at n = 11 (SOURCE `proto_b1.txt` sections 2 and 5b).

**Held–Karp** (T1 and T2; `computed`).
- The table f over (S, j) as in L1, with the optimal tour recovered by walking back.
- All optimal tours by L6, with cap K = 10,000.
- The certificate is the table itself, checked by L1's checker. The checker is a separate module, and a test enforces that it imports no solver (section 8).
- **Cost:**

  | n | arcs | dynamic program | checker | peak traced memory |
  |---|---|---|---|---|
  | 12 | 56,320 | 0.02 s | 0.02 s | |
  | 14 | 319,488 | 0.1-0.7 s | | 1 MB |
  | 16 | 1,720,320 | 3.2 s | 0.8 s | 11 MB |
  | 17 | 3,932,160 | 7.5 s | 2.2 s | 18 MB |

  SOURCE `proto_b1.txt` sections 2 and 5. The prototype stores the table in nested Python lists. A flat `array('q')` would cut memory several times (INFERENCE).

**How optimality is certified.**
- U = the cost of the dynamic program's tour, checked on the matrix. L = L(f), checked by L1. U = L.
- **Storing the certificate.** The table has (n−1)·2^(n−2) entries: 53,248 at n = 14, and 1,048,576 at n = 17. Two cheaper forms (PROPOSED):
  - **(a)** When ⌈LP⌉ = OPT, which is about 95% of T1 and T2, store the LP's dual certificate as the stored proof of OPT. It is n + |𝒮| rationals, about 30 to 50 numbers. Keep the table's SHA-256 and the command that regenerates it.
  - **(b)** Otherwise store the table compressed beside the run outputs, with its hash bound in the claim's evidence.
  - Either way the claim is reproducible from its command.

**How OPT is claimed.**
- **The statement.** "OPT(i) = v" is the statement. Each method adds a piece to that same statement:
  - the dynamic program with its certificate (`computed`);
  - brute force (`enumerated-with-coverage`);
  - the LP, when ⌈L⌉ = v (`computed`).
- **Disagreement.** A method that finds a different value records a piece that gives `no` on it. The status reader then reads conflict (status.py lines 11-12 and 73-74).
- **Why "OPT(i) = v" with pieces from several methods.** Separate statements per method could never conflict.
- **The two halves.** "OPT(i) ≤ U" rests on a tour claim. "OPT(i) ≥ ⌈L⌉" rests on a certificate claim and its lemma.

## 5. Lower bounds: the menu, the certificates and the costs

| Bound | Certificate | Checker | Strength on the census (SOURCE `proto_b1.txt` section 4) | Cost |
|---|---|---|---|---|
| two-neighbour (L5) | none: recomputed | O(n²) | weak: OPT/bound up to 500/317 (F1, n = 10) | O(n²) |
| degree LP (L2, empty 𝒮) | π | L2 checker | weak: 274 against OPT 319 (F1, n = 14) | under 0.2 s at n = 14 |
| 1-tree with integer potentials (L3b) | (p, D = 64) | Kruskal recomputation | ⌈1-tree⌉ = ⌈LP⌉ on every instance measured (n ≤ 20) | 300-400 subgradient steps, each O(n²); 0.5 s at n = 60 |
| subtour LP (L2) | (π, 𝒮, μ), and the primal point x | L2 checker; separately, x's feasibility | equals OPT after the ceiling on about 95% at n ≤ 14; ratios up to 337/334 (F1) and 52/51 (F4) | see below |
| assignment and asymmetric subtour LP (L2a) | (α, β, 𝒮, μ) | L2a checker | 791/6 against OPT 139 (n = 8); assignment 120 | 0.7 s at n = 10 |

**The exact LP solver** (PROPOSED, priced).
- **Method:**
  - a dense two-phase simplex over `fractions.Fraction`, with Bland's rule;
  - artificial variables driven out of the basis at the end of phase 1;
  - duals from solving Bᵀy = c_B exactly by Gauss–Jordan elimination.
- **Separation:**
  - If the support of x is disconnected, each component is a violated cut.
  - Otherwise, an exact global minimum cut by Stoer–Wagner in rationals. A cut of value below 2 is added.
- **Measured** (SOURCE `proto_b1.txt` section 4c; on a single machine; observation only):

  | n | rounds | cuts | pivots | time | result |
  |---|---|---|---|---|---|
  | 12 | 4 | 13 | 396 | 0.5 s | LP 257 = OPT |
  | 16 | 4 | 13 | 709 | 1.2 s | LP 386 = OPT |
  | 20 | 5 | 18 | 1671 | 5.5 s | LP 781/2, against 1-tree 24991/64 = 390.48..., both with ceiling 391 |

  - Enumerating subsets for separation instead took up to 8.1 s and 1890 pivots at n = 14.
  - The largest denominator in any LP point was 4 (n ≤ 14).
- **The primal side.** The claim "LP value = v" also needs x.
  - x must satisfy the degree equalities exactly, and x(δ(S)) ≥ 2 for every S.
  - The second condition is checked by an independent minimum-cut routine: subset enumeration for n ≤ 14, a max-flow based check above that. The checker must not reuse the separation code.
  - The dual certificate gives "every tour costs at least v". The primal x gives "the LP's value is at most v". Together they give the LP value exactly.
- **Cheap improvements** (PROPOSED, optional):
  - add every phase cut of value below 2 from one Stoer–Wagner run, not only the least;
  - warm-start with the dual simplex after adding cuts. The prototype re-solves from scratch each round, at most 9 rounds.

**Is the standard library enough?** Yes, for B1 (INFERENCE from the measurements).
- `fractions.Fraction`, integer arithmetic and `itertools` suffice for every certificate, every checker and the exact LP up to n ≈ 20.
- **No floating point is needed anywhere,** because:
  - any dual is a valid bound (L2), so no floating-point proposer is required;
  - the 1-tree bound uses integer potentials;
  - the test that keeps floating point inside `fits.py` therefore stays as it is.
- **Beyond n ≈ 30,** the dense rational tableau has n(n−1)/2 ≥ 435 columns and slows down. Measured: 5.5 s at n = 20. The n = 30 cost is an estimate, not measured.
- **For T3:**
  - the 1-tree bound, which matched the LP's ceiling on every instance measured;
  - optionally, the exact LP at n = 20 and 30 within a budget. A run stopped at its budget leaves the LP value unknown, and the 1-tree bound stays claimed.
- **Alternatives,** with what would trigger them:
  - **(a) A floating-point LP proposer** (an outside solver such as HiGHS, or a home-made one) feeding exact certificates.
    - Its cost: a dependency, or code that uses floating point. The floating-point code would have to sit in `fits.py`, or the rule would need an owner-approved exception.
    - Trigger: T3 needs n > 60 or comb cuts.
  - **(b) Revised simplex with exact LU updates.** Standard library only, but more code. Trigger: the dense tableau's cost dominates a T3 run.
  - **(c) Comb inequalities** (the next family of cuts after subtour cuts).
    - Take the comb with handle {a1, a2, a3} and the three rungs {a_i, b_i} as teeth. Its inequality x(δ(H)) + Σ x(δ(T_i)) ≥ 10 is violated by H1's LP point at m = 0, which gives 3 + 3·2 = 9. So the comb cuts that point off (INFERENCE). Whether it closes the gap to OPT 10 was not computed.
    - A comb certificate needs a structural check of the comb (handle, teeth, intersections) in addition to the L2 algebra. Deferred to B3, where ruling things out is the subject.

## 6. Tours (upper bounds)

- **Proposers:**
  - nearest neighbour from each start city;
  - 2-opt, first improvement;
  - the dynamic program's tour (T1, T2).
- **Cost.** 2-opt from 10 starts tried 9,720 moves at n = 30 and 59,850 at n = 60, in well under a second (SOURCE `proto_b1.txt` section 4c).
- **Tour checker.** The sequence is a permutation of V that starts at 0, and its cost is recomputed on the instance's own matrix. Nothing else is trusted.
- **Measured T3 gaps,** each with the 1-tree bound and OPT unknown (SOURCE `proto_b1.txt` section 4c):

  | n | U | L | U − ⌈L⌉ | (U − L)/U |
  |---|---|---|---|---|
  | 30 | 481 | 477 | 4 | 4/481 |
  | 60 | 670 | 41725/64 | 18 | 231/8576 |

## 7. The records and claims

**Gap record.** One canonical JSON object per instance and method pair, in `results/b1/gaps.jsonl`; no floating point (PROPOSED).

```
{ "instance": "tsp:<sha256>", "family": "F1", "n": 30, "tier": "T3",
  "tour_method": "2opt-nn10", "tour": [0, ...], "U": 481,
  "bound_method": "one-tree-int", "L": "477", "L_ceil": 477, "certificate_sha256": "<sha256>",
  "checker": "skeinlab.tspcheck.one_tree_bound", "checker_result": "pass",
  "opt": null, "tour_gap": null, "bound_gap": null, "gap": 4, "rel_gap": "4/481",
  "work": {"subgradient_steps": 400, "one_tree_evals": 400, "two_opt_moves": 9720, "checker_edges": 435},
  "budget": {"subgradient_steps": 400, "two_opt_starts": 10},
  "stop": "budget", "trajectory": [[<work>, <U>, "<L>"], ...] }
```

- `trajectory` holds a row each time U or L improves. It is the anytime record that B4 compares methods with.
- **Work counters:**
  - DP arcs relaxed, and checker arcs checked;
  - pivots, rows, columns, cut rounds and the largest denominator's bit length;
  - minimum-cut phases;
  - 1-tree evaluations;
  - 2-opt moves tried;
  - brute-force tours enumerated;
  - label dynamic programs run.
- **Pricing the whole method** (D:2342). The record keeps separate counts for producing a certificate (cold), checking it again (repeated), and recovering and checking a tour.

**Claims** (PROPOSED; formal statements carry the tag field spelled as in Track A, and `scope` is the instance id or the census id):

| Statement | Kind | gives | rests_on, or evidence |
|---|---|---|---|
| instance properties (n, symmetric, metric, family, matrix hash) | computed | yes / no | the generator command; the metric check |
| a tour T costs U | computed | yes | the tour checker |
| every tour of i costs at least L (method m) | computed | yes | the certificate hash, its checker, and the lemma's `proof` claim |
| OPT(i) = v | dynamic program: computed; brute force: enumerated-with-coverage; LP: computed | yes, or no if it disagrees | the tour claim and the bound claim |
| T is optimal | computed | yes if ⌈L⌉ = U; unknown with its stop otherwise | the tour and bound claims |
| the optimal tours of i are exactly the set 𝒯 (or at least K of them) | enumerated-with-coverage, or computed by L6 | yes; unknown at the cap | the brute-force or dynamic-program claim |
| a_e = α and b_e = β | computed; T1: also enumerated-with-coverage | yes | L4's `proof` claim |
| a_e ≥ α' and b_e ≥ β' (one-sided, T3) | computed | yes | the L2 certificate and L3c |
| subtour LP(i) = v | computed | yes | the dual and primal certificates |
| exact counts on a census (for example, ⌈LP⌉ = OPT on 7 of 8 F1 instances at n = 12) | observation | yes | the claims it counts |
| frozen predictions for the held-out look | conjecture | yes once frozen; the look adds an observation | — |

**Conjectures frozen before B1's look** (PROPOSED; each is stated so that the look can refute it):
- (K1) ⌈1-tree with D = 64 and 300 steps⌉ = ⌈subtour LP⌉ on every held-out instance with n ≤ 20.
- (K2) ⌈subtour LP⌉ = OPT on at least 90% of held-out F1, F4 and F5 instances at n = 12.
- (K3) H1 with wt = 2 gives OPT = 10 + 4m and LP = 9 + 3m.
  - This is held out at m = 5, which needs n = 21 (R7).
  - Proving the formula for all m would be a `proof` claim. LP ≤ 9 + 3m is immediate from the point with ½ on the triangle edges and 1 on the paths (INFERENCE). OPT ≥ 10 + 4m needs an argument.
- (K4) On metric families, no held-out OPT/LP ratio exceeds the published maximum for its n.

## 8. Tests and controls (PROPOSED; `tests/test_b1.py`, using `unittest` as Track A does)

**Generators**
- Each family's metric or non-metric property holds on 200 instances. The ⌈Euclidean⌉ triangle inequality is checked exactly.
- The same specification gives the same bytes on two runs.
- No `random` module, no floating point and no `/` operator: the existing guard (test_float_guard.py) already covers new modules, and the build uses `util.qdiv` and `Fraction(a, b)`.

**Tour checker**
- It refuses a repeated city, a missing city and a wrong start.
- It recomputes the cost from the matrix and ignores any cost the proposer reports.

**Exact solvers**
- Brute force equals the dynamic program on every T1 instance.
- The brute-force count equals (n−1)!/2 for symmetric instances and (n−1)! for asymmetric ones.
- L6's listing equals the enumeration's set of optimal tours on T1.

**Certificate checkers: acceptance**
- **L1:** accepts f.
- **L2 and L2a:** accept the LP's duals.

**Certificate checkers: refusals** (the mutation tests)
- **L1:** refuses a raised final entry, a raised middle entry and a missing state.
- **L2 and L2a:** refuse a negative μ, and a set S that is empty or all of V. Above all, they refuse a claimed bound larger than the bound recomputed from the certificate.

**Lemmas on data**
- On T1, random rational π and μ ≥ 0, and random integer p, never give a bound above OPT. This is a direct test of L2 and L3b.

**LP**
- The dual bound equals the primal value.
- The primal x passes the independent minimum-cut check.
- At n ≤ 5, the subtour LP equals OPT (50 of 50 in the prototype; the subtour constraints describe the TSP polytope for n ≤ 5, a standard fact to be cited on the build card).
- On metric families, OPT/LP never exceeds the published maximum, n = 6 to 16 (Cook, Hougardy and Petrich, arXiv:2603.12995, Table 4; Benoit and Boyd, Math. Oper. Res. 33(4), 2008).

**Labels**
- The labels from dynamic programs equal the labels from enumeration on T1.
- min(a_e, b_e) = OPT.
- **Change test for L4.** Add x ∈ {b − a − 1, b − a, b − a + 1} to c_e, recompute OPT with the dynamic program, and check that it equals min(a + x, b).
- **L3c.** A fixing never contradicts the exact labels on T1 and T2.

**Controls**
- **Four-city figures:**
  - tour costs 14 + λ, 16 and 18 + λ;
  - the tie at λ = 2;
  - 17 under a one-tour budget against OPT 16 at λ = 3;
  - the moved penalty giving 17, 19 and 18.
- **H1 at m ≤ 3:** the values in section 3, and the 10/9 control.
- **Relabelling:**
  - OPT, LP, the gap and the multiset of labels are unchanged;
  - the dynamic program's certificate maps through the relabelling.

**Store**
- A planted piece that gives no on "OPT(i) = v" makes the status reader report a conflict.
- A run stopped at its budget makes "T is optimal" read unknown, naming the stop.
- A bound claim reads unknown while its lemma's `proof` claim is missing.

**Independence of the checkers**
- A test reads the abstract syntax tree of every checker module and refuses any import of a solver or proposer module.
- This makes "the checker is separate from the solver" a mechanical fact.

**Held-out protocol**
- There is exactly one look.
- The split does not exist before the look.
- A second look is refused (holdout.py lines 96-101).

**Determinism**
- Two full runs write byte-identical claims and gap records, apart from wall times, which are kept out of claims.

## 9. Build notes (PROPOSED)

**Modules** (`tsp.py` keeps A4's matchings code):

| Module | Holds |
|---|---|
| `tspinst.py` | instances, generators and families |
| `tspexact.py` | brute force, Held–Karp, L6 and labels |
| `lp.py` | exact simplex and Stoer–Wagner, generic over finite choice problems |
| `tspbounds.py` | the proposers |
| `tspcheck.py` | the checkers only |

**Integration.** A B1 section in `run_all.py`, following A1 to A6, with quick and full configurations.

**Estimated cost of a full run** (INFERENCE, from the prototype's rates):

| Part | Estimate |
|---|---|
| T1 | under 2 minutes |
| T2 LPs | about 5-10 minutes |
| T2 labels to n = 12 | about 2 minutes |
| T3 | about 5 minutes |
| Total | about 15-20 minutes |

The quick configuration takes about 1-2 minutes. These are estimates, not claims.

**The prototype is not the build.** It uses `/` on Fractions, `float()` in one display line, and nested lists. The build uses `qdiv`, rationals as strings in records, and flat arrays.

## 10. Done for B1

All of TRACK-B-PLAN's B1 finish check, and:
- every test of section 8 runs and passes, with each selected test listed by name;
- the review of lemmas L1-L6 and the checker code exists, and the `proof` claims bind it;
- two full runs are byte-identical, as section 8 says;
- the held-out look is logged once, with its frozen conjectures K1-K4 and its counts;
- each family and tier has an observation claim giving:
  - its gap counts;
  - its tour and bound gaps separately;
  - its optional-edge counts.

## 11. Mathematical risks (INFERENCE)

- **R1. The score is degenerate on easy families.**
  - Measured: the gap is 0 on about 95% of instances with n ≤ 14 (section 3).
  - Remedy: score bound gaps on H1, tie counts on F6 and F7, and real gaps on T3.
  - B2's signals should be scored against labels and breakpoints, not against "the" gap.
- **R2. The generator leaks.**
  - A fit in the generator's own family recovers the generator. For example, a Euclidean embedding fits F1 exactly, up to the ceiling.
  - Remedy: record each instance's generator; report every fit across families; and use the quarter-turn and moved-penalty controls.
- **R3. Ties.** "The optimal tour" is not defined when ties exist: F6 has up to 62 optimal tours at n = 9.
  - Remedy: score against the set of optimal tours and the labels (required, optional, excluded), never against one tour.
- **R4. Cases that are not independent.** Relabelled copies, and repeats of small F6 and F7 instances, are not independent cases.
  - Remedy: deduplicate up to relabelling, and give F6 a full census at n ≤ 6 (section 3).
- **R5. The scope is the census, not TSP.** "The LP is usually tight" is a statement about these generators.
  - Every observation's scope is the census id, and its text names the families.
- **R6. Trust in the lemmas.**
  - Each certificate is only as good as its lemma and its checker. Hence the `proof` claims and their review (section 2), and the mutation tests.
  - The published maxima are an outside consistency check, not evidence for our claims. If one were exceeded, that would be a bug either here or there, and would be looked into before going on.
- **R7. A held-out case for H1 is expensive.** I have seen m ≤ 4.
  - At m = 5 (n = 21), the dynamic program needs a compact table of about 80 MB, or B3's proof trees.
  - Pricing the compact table is the first step of the build card's H1 work.
- **R8. Conventions about direction.** A symmetric tour is counted once, but the dynamic program finds it twice. Asymmetric labels are on arcs. Every count states its convention.
- **R9. Nudging leaves the family.** Changing one cost can break the metric property or a family's weight range.
  - L4 holds for every matrix, but a nudged instance belongs to a recorded family only if it passes that family's check.
- **R10. Small n does not extrapolate.** The ⌈1-tree⌉ = ⌈LP⌉ coincidence (K1) and the rarity of LP gaps are observations at n ≤ 20. Held–Karp's theorem guarantees equality only for the best real potentials.
- **R11. The held-out set is hidden by procedure only.** It is generated by a deterministic hash rule, so it is hidden only because the look is logged; nothing about it is cryptographic. This is the same as Track A.
- **R12. Denominators may grow in the LP.** They were at most 4 here, but in general a vertex of the subtour polytope can have larger denominators. The code must not assume small denominators, and records their bit length as a work counter.
