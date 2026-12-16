# B1 lemmas L1-L6, with proofs

These are the hand proofs behind every certificate in milestone B1 (card B1-build). Each bound claim in the store assumes one of these lemmas. Each lemma statement reads unknown until an independent review binds this file, the exact source of the checkers named under it, and their values on a fixed probe (`skeinlab/trackb.py`, `probe_values`). After that, any change to this file or to a checker reopens the review. This file holds only the lemmas, so a later edit to `handoffs/B1.md` changes no binding.

The lemmas follow `B1-DESIGN.md` section 2 (the B0 plan, sealed 2026-12-16). Three are stated more strongly here, because the build needs it:

- L1 has a path form and any start city.
- L4 adds part (b), which the label computation uses.
- L6 holds for any potential that passes the check, not only the exact table.

Every proof is INFERENCE, by the B1 author, and awaits review.

## Words

- **Instance.** A pair (n, c), where V = {0, ..., n−1} is the set of cities, n ≥ 3, and c is an integer matrix on V × V with c(v, v) = 0.
  - It is **symmetric** if c(u, v) = c(v, u) for all u and v.
  - Its **edges** are the unordered pairs of cities. Its **arcs** are the ordered pairs.
- **Tour.** A cyclic order of V, written v₀, v₁, ..., v_{n−1}, v₀. Its cost is c(T) = Σ c(v_i, v_{i+1}), with indices taken mod n.
  - A symmetric tour **uses** the edges {v_i, v_{i+1}}. An asymmetric tour uses the arcs (v_i, v_{i+1}).
  - **OPT** is the least cost of a tour.
- **Path.** For a start city s, an s-path to v through S, where S ⊆ V' = V ∖ {s} and v ∈ S, is a sequence s, u₁, ..., u_k = v that lists the cities of S once each. Its cost is c(s, u₁) + Σ c(u_i, u_{i+1}).
- **Potential from s.** An integer g(S, j) for each nonempty S ⊆ V' and each j ∈ S.
  - `check_potential(c, s, g)` accepts g only if both of these hold:
    - **(i)** g({j}, j) ≤ c(s, j) for every j ∈ V';
    - **(ii)** g(T, k) ≤ g(T ∖ {k}, j) + c(j, k) for every T ⊆ V' with |T| ≥ 2, every k ∈ T and every j ∈ T ∖ {k}.
  - The code compares g(T, k) with a minimum over every position j of the stored row. That includes positions outside T ∖ {k}, which can only make the test stricter, so acceptance implies (i) and (ii).
  - Its **tour bound** is L(g) = min over v ∈ V' of g(V', v) + c(v, s).
- **Cut.** A set S ⊆ V with 1 ≤ |S| ≤ n − 1.
  - An edge **crosses** S if exactly one of its ends lies in S. An arc **leaves** S if its tail is in S and its head is not.
  - δ(S) is the set of edges that cross S, and δ⁺(S) the set of arcs that leave S.
- **Incidence vector.** For a tour T, x^T is the vector over edges (or arcs) with x^T_e = 1 if T uses e and 0 otherwise.

## L1. Dynamic-program potential

**Statement.** Suppose g passes `check_potential(c, s, g)`. Then:
- every s-path to v through S costs at least g(S, v);
- in particular, every path from s through all of V' and ending at v costs at least g(V', v);
- every tour costs at least L(g).

This holds for symmetric and asymmetric c alike.

**Proof.**
- Let s, u₁, ..., u_k be an s-path through S, and write S_i = {u₁, ..., u_i}. We show by induction on i that g(S_i, u_i) is at most the cost of the prefix s, u₁, ..., u_i.
  - For i = 1 this is (i).
  - For i > 1, apply (ii) with T = S_i, k = u_i and j = u_{i−1}. This gives g(S_i, u_i) ≤ g(S_{i−1}, u_{i−1}) + c(u_{i−1}, u_i), and the inductive hypothesis bounds the right-hand side by the prefix cost.
- For a tour, write it to start at s: s, v₁, ..., v_{n−1}, s. Its cost is the cost of the path s, v₁, ..., v_{n−1} plus c(v_{n−1}, s). That is at least g(V', v_{n−1}) + c(v_{n−1}, s), which is at least L(g). ∎

**Checker:** `skeinlab.tspcheck.check_potential`.

## L2. Subtour certificate (symmetric)

**Statement.** Let c be symmetric. Take any rationals π_v (one per city), a finite list of cuts S, and rationals μ_S ≥ 0. Define, for each edge e = {u, v},

    r_e = c(u, v) − π_u − π_v − Σ_{S : e crosses S} μ_S.

Then every tour costs at least

    L = 2 Σ_v π_v + 2 Σ_S μ_S + Σ_e min(0, r_e).

So does every point of the subtour polytope:

    P = {x ∈ ℚ^E : x ≥ 0, x(δ(v)) = 2 for every v, x(δ(S)) ≥ 2 for every cut S}.

A point that passes `check_primal` lies in P.

**Proof.**
- For any x ∈ ℚ^E, expanding the definition of r_e gives c·x = Σ_e r_e x_e + Σ_v π_v x(δ(v)) + Σ_S μ_S x(δ(S)).
- Now take x ∈ P. Then x(δ(v)) = 2, and μ_S ≥ 0 with x(δ(S)) ≥ 2.
- Also x_e ≤ 1 for every edge e = {u, v}, because 2 + 2 = x(δ(u)) + x(δ(v)) = 2x_e + x(δ({u, v})) ≥ 2x_e + 2 when n ≥ 3. With 0 ≤ x_e ≤ 1 we get r_e x_e ≥ min(0, r_e).
- Together these give c·x ≥ L.
- A tour's incidence vector lies in P: it has degree 2 at every city, and a cyclic order crosses every proper nonempty set at least twice.
- `check_primal` tests x ≥ 0 and the degree equalities exactly. It tests every cut either:
  - by enumerating the sets that contain city 0 (each cut or its complement is among them, and both give the same constraint), or
  - when n > 14, by maximum flows: the least x(δ(S)) over cuts that separate 0 from t equals the maximum flow from 0 to t (max-flow min-cut), and every cut separates 0 from some t. ∎

**Note.** Every choice of π, and of μ ≥ 0, gives a valid bound. So the LP solver only proposes, and a wrong solver can only weaken the bound. When the duals are optimal, L equals the LP value. With no cuts, L is the degree bound.

**Checkers:** `skeinlab.tspcheck.check_subtour_cert` and `skeinlab.tspcheck.check_primal`.

## L2a. Subtour certificate (asymmetric)

**Statement.** Take any rationals α_v and β_v, a finite list of cuts S, and rationals μ_S ≥ 0. Define, for each arc a = (u, v),

    r_a = c(u, v) − α_u − β_v − Σ_{S : a leaves S} μ_S.

Then every tour costs at least

    L = Σ α + Σ β + Σ μ + Σ_a min(0, r_a).

So does every point of

    P = {x ≥ 0 : x(δ⁺(v)) = 1 and x(δ⁻(v)) = 1 for every v, x(δ⁺(S)) ≥ 1 for every cut S}.

**Proof.**
- The same identity as in L2 holds: c·x = Σ r_a x_a + Σ α_v x(δ⁺(v)) + Σ β_v x(δ⁻(v)) + Σ μ_S x(δ⁺(S)).
- On P, each x_a ≤ x(δ⁺(u)) = 1, so r_a x_a ≥ min(0, r_a).
- A tour leaves every proper nonempty set at least once.
- `check_primal` tests the degrees, and it tests both directions of each cut:
  - by enumeration: x(δ⁺(S)) and x(δ⁺(V ∖ S)) for each S that contains 0;
  - or by maximum flows from 0 to t and from t to 0. ∎

**Note.** With no cuts, L is the assignment bound.

**Checkers:** `skeinlab.tspcheck.check_asym_cert` and `skeinlab.tspcheck.check_primal`.

## L3. Derived bounds

**(a) Ceiling.**
- **Statement.** If c is an integer matrix, then OPT ≥ ⌈L⌉ for every lower bound L. So a checked tour of cost ⌈L⌉ is optimal.
- **Proof.** Every tour cost is an integer that is at least L. ∎
- **Checker:** `skeinlab.tspcheck.ceil_q`.

**(b) The 1-tree bound with integer potentials.**
- **Words.** A **1-tree** is a spanning tree on V ∖ {0} together with two distinct edges at 0.
- **Statement.** Let c be symmetric. Take integers p_v and an integer D ≥ 1, and set c'(u, v) = D·c(u, v) + p_u + p_v. Then every tour costs at least (T* − 2 Σ p) ÷ D, where T* is the least cost of a 1-tree under c'.
- **Proof.**
  - A tour without its two edges at 0 is a Hamiltonian path on V ∖ {0}, which is a spanning tree there. So a tour is a 1-tree, and c'(tour) ≥ T*.
  - Each city has degree 2 in a tour, so c'(tour) = D·c(tour) + 2 Σ p.
  - `check_one_tree` computes T* exactly, in integers: Kruskal's algorithm on V ∖ {0}, then the two least edges at 0. Kruskal's algorithm gives a least spanning tree, and the least 1-tree splits into a least spanning tree plus the two cheapest edges at 0, because the two parts are independent. ∎
- **Checker:** `skeinlab.tspcheck.check_one_tree`.

**(c) Reduced-cost fixing.**
- **Statement.** Take a certificate of L2 or L2a with bound L and reduced costs r. Then:
  - every tour that uses e costs at least L + max(0, r_e);
  - every tour that avoids e costs at least L + max(0, −r_e).

  So, by (a), given a checked tour of cost U:
  - if ⌈L + max(0, r_e)⌉ > U, no tour of cost at most U uses e (**excluded**);
  - if ⌈L + max(0, −r_e)⌉ > U, every tour of cost at most U uses e (**required**).

  Equality fixes nothing.
- **Proof.**
  - In the proof of L2 (or L2a), the term r_e x_e was bounded below by min(0, r_e). For a tour that uses e, x_e = 1, and the term is exactly r_e. For a tour that avoids e, it is exactly 0.
  - So the lower bound improves by r_e − min(0, r_e) = max(0, r_e) in the first case, and by −min(0, r_e) = max(0, −r_e) in the second. ∎
- **Checker:** `skeinlab.tspcheck.fixings`.

## L4. Changing one edge's cost

**Words.** For an edge (or arc) e, a_e is the least cost of a tour that uses e, and b_e the least cost of a tour that avoids e. For n ≥ 4 in the symmetric case, and n ≥ 3 in the asymmetric case, tours of both kinds exist.

**(a) Statement.** For any integer x, the optimum of c + x·1_e is min(a_e + x, b_e). Consequences:
- min(a_e, b_e) = OPT;
- e lies in every optimal tour if a_e < b_e, in some but not all if a_e = b_e, and in none if a_e > b_e;
- the status changes exactly at x = b_e − a_e.

**Proof.** A tour that uses e changes cost by x, and a tour that avoids e does not change. ∎

**(b) Statement.** Let M ≥ 0, and let g pass `check_potential` on c' = c + M·1_e (for a symmetric instance, both c(u, v) and c(v, u) are raised). Then every tour that avoids e costs at least L(g) under c.

**Proof.** By L1, every tour costs at least L(g) under c'. A tour that avoids e has the same cost under c and c'. ∎

**How B1 uses L4** (`tspexact.label_tables` and `trackb.labels_by_tables`):
- **The upper sides.** Each value is matched by a tour recovered from the same table, checked by `check_tour`, which uses e (for a_e) or avoids e (for b_e). So equality holds, whatever M was chosen.
- **a_e.** For an edge {s, v} (symmetric), or an arc (v, s) (asymmetric), the tours that use it are exactly the tours written as an s-path through V' ending at v, closed by c(v, s). L1's path form then gives a_e ≥ g_s(V', v) + c(v, s).
- **b_e.** For e outside one optimal tour T*, b_e = OPT, because T* avoids e. For e in T*, part (b) applies.

**Checkers:** `skeinlab.tspcheck.check_potential` and `skeinlab.tspcheck.check_tour`.

## L5. Two-neighbour bound

**Statement.**
- Symmetric: every tour costs at least ½ Σ_v (the sum of the two cheapest edges at v).
- Asymmetric: every tour costs at least the larger of Σ_v (the least outgoing arc at v) and Σ_v (the least incoming arc at v).

**Proof.**
- Symmetric: each city has exactly two tour edges at it, and each edge has two ends, so 2·c(T) = Σ_v (cost of the two tour edges at v) ≥ Σ_v (the two cheapest edges at v).
- Asymmetric: each city has exactly one outgoing and one incoming tour arc. ∎

**Checker:** `skeinlab.tspcheck.two_neighbour`. It recomputes the bound and needs no certificate.

## L6. The optimal tours, read off a potential

**Words.** For a potential g from start 0, a tour 0, v₁, ..., v_{n−1}, 0 is **tight** in g when, writing S_i = {v₁, ..., v_i}:
- g(S₁, v₁) = c(0, v₁);
- g(S_i, v_i) = g(S_{i−1}, v_{i−1}) + c(v_{i−1}, v_i) for every 1 < i ≤ n − 1;
- g(V', v_{n−1}) + c(v_{n−1}, 0) = L(g).

**Statement.** Let g pass `check_potential(c, 0, g)`, and suppose some checked tour costs exactly L(g). Then:
- L(g) = OPT;
- a tour is optimal if and only if it is tight in g;
- `walk_back(c, g, others, 0, L(g), cap, symmetric)` lists exactly the optimal tours (canonical: starting at 0, and for a symmetric instance with v₁ < v_{n−1}), unless it stops at the cap. It reports when it has stopped.

**Proof.**
- L(g) = OPT follows from L1 and the checked tour.
- **If.** Summing the tight steps gives cost(prefix_i) = g(S_i, v_i) for every i, so the tour costs g(V', v_{n−1}) + c(v_{n−1}, 0) = L(g) = OPT.
- **Only if.** Take an optimal tour. By L1's induction, g(S_i, v_i) ≤ cost(prefix_i) for every i, and g(V', v_{n−1}) + c(v_{n−1}, 0) ≥ L(g) = OPT = cost(prefix_{n−1}) + c(v_{n−1}, 0). So g(S_{n−1}, v_{n−1}) = cost(prefix_{n−1}).
  - Going down: g(S_i, v_i) ≤ g(S_{i−1}, v_{i−1}) + c(v_{i−1}, v_i) ≤ cost(prefix_{i−1}) + c(v_{i−1}, v_i) = cost(prefix_i). Equality at the top forces equality in both inequalities, so the step is tight and the prefix one level down is tight.
  - At the bottom, g(S₁, v₁) = cost(prefix_1) = c(0, v₁).
  - So the tour is tight.
- **The listing.** The walk starts from every last city v with g(V', v) + c(v, 0) = L(g). From a state (S, j) it steps to every i ∈ S ∖ {j} with g(S ∖ {j}, i) + c(i, j) = g(S, j). At a singleton it keeps the path only if g({j}, j) = c(0, j). So it visits exactly the tight tours, each written from its last city back.
  - A symmetric tour is tight in both directions, or in neither: its reverse is also optimal, and a tour is tight if and only if it is optimal. So canonicalising and removing duplicates lists each optimal tour once.
  - The walk stops early only when it has found `cap` distinct tours, and it then reports `complete = False`. ∎

**Checkers:** `skeinlab.tspexact.walk_back`, `skeinlab.tspcheck.check_potential` and `skeinlab.tspcheck.check_tour`.
