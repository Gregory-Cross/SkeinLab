# Lemma KR-Q: the rank over ℚ of H_t from a Krylov certificate on the orbit quotient

This file holds the hand proof that turns a passing run of `skeinlab.krylov_orbit_check.check_krylov_orbit` into the rank over ℚ of the matchings connectivity matrix H_t. Lemma KR (`handoffs/A6-R4-LEMMAS.md`) does this from a certificate checked on every entry of H_t, a matrix with N = (t−1)!! rows. Lemma KR-Q does it from a certificate checked on a much smaller matrix, with one row per partition of t/2.

The run records it as the statement `a6-krylov-orbit-lemma`, gated as card S1-R4 gates every proof. It assumes Lemma KR's statement. It reads yes only while two things match what an independent review read, as entered in `reviews/gate.json` under `A6:lemma:krylov-orbit-rank`:
- the code version of stage A6a, which hashes the checker's exact source;
- the files the stage has read, this file and Lemma KR's among them.

Until a review is entered there, the statement is a conjecture and reads unknown.

**Where it comes from.** The quotient was proposed in an outside review (Claude Duet, reply 8, probe F-P1). The statement, the two constructions and their code were written by the Dot (an outside coding lane) and reviewed by Claude SkeinRev (`2026-12-18-CLAUDE-SKEINREV-DOT-KRQ-R1-REVIEW`: SOUND). The proof below is rewritten to rest on Lemma KR, and I checked each step against the code. That review is not this lemma's gate entry.

## Words

Matrix over ℚ on an index set, unit vector e_i, polynomial in H, kernel, rank, symmetry group, transitive, matching, H_t and relabelling are as in `handoffs/A6-R4-LEMMAS.md`. In addition:

- **Orbit.** For a group K of bijections of a set I, the orbit of i is {k(i) : k ∈ K}. The orbits partition I.
- **Type.** Let t = 2n, and fix a matching B, the **base matching**. For a matching M, the union B + M is a disjoint union of cycles that alternate between pairs of B and pairs of M. A pair in both is a cycle of length 2. The type of M is the partition of n formed by half the length of each cycle. Types are written with parts in increasing order. Only B has type (1, …, 1), written (1ⁿ).
- **Quotient matrix A.** The square matrix indexed by types with A[λ, μ] = the number of matchings M of type μ such that R + M is one cycle through all t points, for a fixed matching R of type λ. Step 2 of the corollary shows that the choice of R does not matter.

## Lemma KR-Q

Let H be a matrix over ℚ on an index set I with N elements, and G a symmetry group of H that is transitive on I. Fix b ∈ I and let K be a subgroup of G with k(b) = b for every k ∈ K. Let O_1, …, O_p be the orbits of K, with O_1 = {b}. Choose r_i ∈ O_i, and put A[i, j] = Σ_{v ∈ O_j} H[r_i, v]. Let e = (1, 0, …, 0). Let q be a polynomial over ℚ with q(0) ≠ 0, and put z = q(A) e. If A z = 0, then

    dim ker H = N · z[1] / q(0),   so   rank H = N − N · z[1] / q(0).

**Proof.**

1. *The lift.* For x ∈ ℚ^p let Lx ∈ ℚ^I be the vector with (Lx)[v] = x[i] for v ∈ O_i. Then Le = e_b, since O_1 = {b}.
2. *HL = LA.* Let w ∈ O_i, so w = k(r_i) with k ∈ K. Since k is a symmetry of H, H[w, v] = H[r_i, k⁻¹(v)]. As v runs over O_j, so does k⁻¹(v). Hence (HLx)[w] = Σ_j x[j] Σ_{v ∈ O_j} H[w, v] = Σ_j A[i, j] x[j] = (LAx)[w]. This also shows that A does not depend on the choice of r_i.
3. *The certificate lifts.* By step 2, f(H) L = L f(A) for every polynomial f. So u = q(H) e_b = L q(A) e = Lz, and Hu = L A z = 0.
4. *Lemma KR applies,* with i0 = b and this q and u. It gives dim ker H = N · u[b] / q(0), and u[b] = (Lz)[b] = z[1]. ∎

**What must be transitive.** The lemma needs a transitive group G of symmetries of H. K is only a subgroup that fixes b. Without G the formula can fail: for H = diag(0, 1), b the first index, the trivial group, and q = 1 − x, we have A = H and A q(A) e = 0, and the formula gives 2, but the kernel has dimension 1.

**Not the rank of A.** The formula is not the rank or the nullity of A. At t = 4, A is 2 × 2 and H_4 has rank 3.

## Corollary for H_t

Let t = 2n, I the set of matchings, H = H_t, G the relabellings, b = B, and K the relabellings that map B to itself. Lemma KR's corollary shows that G is a symmetry group of H_t and is transitive on I.

1. *The orbits of K are the types.*
   - Let k ∈ K. It maps the cycles of B + M onto the cycles of B + k(M), with their lengths, so M and k(M) have the same type.
   - Let M and M′ have the same type. Match the cycles of B + M with the cycles of B + M′ so that lengths agree, and map each cycle onto its partner, pairs of B to pairs of B. The union of these maps is a relabelling that maps B to B and M to M′.
   - So two matchings lie in one orbit exactly when they have the same type. The orbit of B is {B}, of type (1ⁿ). Every partition of n is a type: split the n pairs of B into blocks of those sizes, and join the pairs of each block into one cycle.
2. *The lemma's A is the quotient matrix A above,* with O_1 the type (1ⁿ), because H_t[R, M] is 1 when R + M is one cycle and 0 otherwise. By step 2 of the lemma it does not depend on R.

So, if q(0) ≠ 0 and A q(A) e = 0 with e the unit vector at (1ⁿ), then dim ker H_t = N · (q(A) e)[(1ⁿ)] / q(0), with N = (t−1)!!.

## How the checker finds A and the orbit sizes

`check_krylov_orbit` computes A and the orbit sizes twice, by `path_rows` and by `contraction_rows`. It refuses unless the two agree exactly. Either proof below is enough for A to be right; the second guards against a slip in the first.

In both, a row fixes a matching R of type λ as disjoint cycles of B + R, one per part, each with as many pairs of R as of B. The program counts the matchings M for which R + M is one cycle, by the type of B + M. Each pair of B starts as a path of **weight** 1. When a pair of M joins two paths of B-pairs, their weights add. So when a cycle of B + M closes, its weight is half its length, which is one part of the type.

**C0, the count.** The matchings M for which R + M is one cycle correspond one to one to the walks below, so each row of A sums to D = 2^(n−1) (n−1)!. Fix a pair {a, c} of R, walked from a to c. From the current point, M leads to a point of an unused pair of R, and the walk crosses that pair. When no pair is unused, M leads back to a. The unused pairs can be taken in (n−1)! orders, and each crossed in 2 directions.

**C1, `path_rows`.** It counts these walks.
- *State.* Take the paths formed by the pairs of B and the pairs of M chosen so far, and the unused pairs of R that join their ends.
  - The path that starts at a and ends at the current point is a word (P_1, …, P_m) of weights. Between P_s and P_(s+1) is an unused pair of R.
  - The rest are rings: cyclic words of weights, with an unused pair of R between neighbours.
- *Start.* Taking {a, c} out of its cycle of length 2p leaves the word (1, …, 1) with p entries. Every other part of λ gives a ring of ones.
- *A step into the word.* M joins the current point, the last end of P_m, to a point x of the unused pair between P_s and P_(s+1). The other point of the pair becomes the current point.
  - If x is the end of P_s, then P_m is added to P_s, and the part between is reversed: (P_1, …, P_(s−1), P_s + P_m, P_(m−1), …, P_(s+1)).
  - If x is the start of P_(s+1) and s + 1 < m, the word becomes (P_1, …, P_s), and (P_(s+1) + P_m, P_(s+2), …, P_(m−1)) becomes a ring.
  - If x is the start of P_m itself (s + 1 = m), the word becomes (P_1, …, P_(m−1)), and a cycle of B + M of weight P_m has closed.
- *A step into a ring* (Q_0, …, Q_(l−1)). M joins the current point to one end of some Q_i. Then P_m becomes P_m + Q_i, and the ring's other weights follow it in order, away from the end that was entered. The choices are i and one of two directions: 2l in all, one for each point of the ring's l unused pairs.
- *End.* With no unused pair, the word has one entry. M joins the current point to a, and a cycle of that weight closes.
- *Sharing.* The number of completions of each type depends only on the word and on the rings up to rotation and reversal, because states that agree in this way differ by a relabelling of the points. So the program stores results by that key. It still goes through every choice, so equal rings and equal weights are counted with their multiplicity.

**C2, `contraction_rows`.** It builds M by giving the first free point each possible partner in turn, so each M arises exactly once.
- *State.* The free points, and two perfect matchings of them: b, which joins the two ends of each path of B + M and carries its weight; and r, which joins the two ends of each path of R + M.
- *A step.* Join point 0 to v.
  - If r joins 0 and v, a cycle of R + M closes. With other points still free, R + M cannot become one cycle, so the choice is dropped. Otherwise the other ends of the two r-paths are joined.
  - If b joins 0 and v, a cycle of B + M closes, and its weight is a part of the type. Otherwise the other ends of the two b-paths are joined, and the weights add.
- *End.* With two free points left, the last pair closes one cycle of each union.
- *Sharing.* The number of completions depends only on (b, r, weights) up to a relabelling of the free points. That class is the multiset of the cycles of b + r, each read as its cyclic sequence of weights up to rotation and reversal. The program stores results by that multiset. It adds the parts closed before a stored state when it returns from that state.

**The orbit sizes,** each also found in two ways.
- Split the n pairs of B into unordered blocks of sizes λ: n! / (Π_i λ_i! · Π_s m_s!) ways, with m_s the number of parts equal to s. In a block of s pairs there are 2^(s−1) (s−1)! matchings that make it one cycle, by C0 with s in place of n.
- The relabellings that fix B number 2ⁿ n!. Those that fix both B and M preserve the cycles of B + M and their colours. They number Π_s (2s)^(m_s) m_s!, since a cycle with s pairs of each colour has exactly 2s such symmetries. For s = 1 these are the identity and the swap of its two points. Divide the first number by the second.

## What the checker establishes (`skeinlab/krylov_orbit_check.py`, `check_krylov_orbit`)

The checker receives t, a matrix, orbit sizes, and the integer coefficients of q, lowest degree first. It imports no proposer and no formula from the literature. It refuses with the first failure's code, and otherwise:

- **Sorts and shapes** (T_TYPE to Q0). t is even, from 2 to 20. Every argument is an exact tuple of exact integers, never a subclass, and has one entry per type. q has between 1 and p + 1 coefficients (p the number of types), no trailing zero, and q(0) ≠ 0.
- **D.** The two constructions give the same types, matrix and orbit sizes.
- **A and O.** The offered matrix and orbit sizes are those. So the matrix is A, by C1 or C2.
- **K.** z = q(A) e is computed by Horner's rule, and A z = 0 holds at every type.
- **DIV and RANGE.** q(0) divides N · z[(1ⁿ)], and the quotient lies in 0..N.
- **MASS, DEGREE and BALANCE.** The orbit sizes sum to N; every row of A sums to D; and c_λ A[λ, μ] = c_μ A[μ, λ], with c the orbit sizes.

It returns dim ker H_t = N · z[(1ⁿ)] / q(0), and rank H_t = N minus that. By Lemma KR-Q this is the rank over ℚ. When the two constructions are right, DIV to BALANCE follow from the lemma and from H_t being symmetric. They are kept as guards, in case both constructions share a fault.

**The proposer is not part of the proof.** `skeinlab/krylov_orbit.py` takes A and the orbit sizes from the checker's own `path_rows`, and finds q as the first linear dependence among the vectors A^j e. So the refusals A and O test nothing new in a normal run; D and K do.

**The domain stops at t = 20** because this is as far as the cards have needed it. The proof holds for every even t.

## The prediction at t = 20 (from the cited theorem; not used by the proof)

Curticapean, Lindzey and Nederlof (SODA 2018, arXiv 1709.02311, Theorem 4.4) give rank H_{2n} = Σ f^{2λ} over ℚ, summed over the partitions λ of n that do not cover (2, 2, 2). `handoffs/KRQ-PREDICTION.json` holds its value at t = 20, frozen before any certificate at t = 20 was made. `run_all.cln_rank` computes the same sum, and the stage refuses to look if the two differ.

- **The eigenvalues are known too.** The same paper's Lemma 4.10 gives the eigenvalue of H_t on the component of shape 2λ, up to the factor D, as a product over the cells of λ. With the factor D, and cells (i, j) counted from 0, it is Π (2j − i) over the cells other than (0, 0). It is 0 exactly when λ covers (2, 2, 2). So the theorem already gives the rank at every t, and a certificate that agrees confirms a known theorem. The reading of Lemma 4.10 is from an outside prior-art report (Duet reply 9).
- **What may be new is the method:** an exact certificate on the orbit quotient that trusts neither the proposed polynomial nor the proposed quotient. The same report did not find this in the literature. It found each ingredient there: lifts from equitable partitions, local multiplicities read from a quotient (Dalfó and Fiol, arXiv 1901.08048), and constant diagonals for vertex-transitive graphs (Godsil and McKay). That is not a proof of novelty.
- **At t = 14, 16 and 18 the ranks were already known** when this lemma was written: 114,114, 1,383,525 and 17,393,805. The run uses them as controls, not predictions.
