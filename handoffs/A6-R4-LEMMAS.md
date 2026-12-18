# Lemmas for card A6-R4: the rank over ℚ of H_t by a Krylov certificate

Card A6-R4 tests one prediction: over ℚ, the matchings connectivity matrix H_12 has rank 9,933. This file holds the
hand proof that turns a passing run of `skeinlab.krylov_check.check_krylov_rank` into that rank. The run records it
as the statement `a6-krylov-rank-lemma`, gated as card S1-R4 gates every proof. It reads yes only while two things
match what an independent review read, as entered in `reviews/gate.json` under `A6:lemma:krylov-rank`:
- the code version of stage A6a, which hashes the checker's exact source;
- the files the stage has read, this file among them.

Until a review is entered there, the statement is a conjecture and reads unknown.

## Words

- **Matrix over ℚ on an index set I.** A map H: I × I → ℚ, with I finite and N = |I|. The **unit vector** e_i is
  the map I → ℚ that is 1 at i and 0 elsewhere. H acts on vectors by (Hv)[i] = Σ_j H[i, j] v[j].
- **Polynomial in H.** For q(x) = Σ_j q_j x^j with q_j ∈ ℚ, q(H) = Σ_j q_j H^j, with H^0 the identity. Polynomials
  in the same H commute with each other.
- **Kernel, rank, trace.** ker H = {v : Hv = 0}; rank H = N − dim ker H; trace H = Σ_i H[i, i].
- **Idempotent.** A matrix P with P² = P.
- **Symmetry group.** A group G of bijections I → I with H[g(i), g(j)] = H[i, j] for every g ∈ G and all i, j.
  Equivalently, the permutation matrix P_g (P_g e_i = e_{g(i)}) commutes with H. G is **transitive** on I when for
  all i, j some g ∈ G has g(i) = j.
- **Matching; H_t (card A4).** For even t, a matching is a perfect matching of the points 0..t−1. H_t is the matrix
  on the set of matchings with H_t[p, q] = 1 when the union p + q is one cycle through all t points, and 0 otherwise.
  There are N = (t−1)!! matchings.
- **Relabelling.** A permutation σ of the points 0..t−1. It acts on a matching p by moving each pair {a, b} to
  {σ(a), σ(b)}.

## Lemma KR

Let H be a matrix over ℚ on an index set I with N elements, and let G be a symmetry group of H that is transitive on
I. Fix i0 ∈ I. Let q be a polynomial over ℚ with q(0) ≠ 0, and put u = q(H) e_{i0}. If Hu = 0, then

    dim ker H = N · u[i0] / q(0),   so   rank H = N − N · u[i0] / q(0).

**Proof.**

1. *H q(H) = 0.* Each P_g commutes with H, so it commutes with q(H) and with H q(H). For i ∈ I choose g ∈ G with
   g(i0) = i; then e_i = P_g e_{i0}, and H q(H) e_i = P_g H q(H) e_{i0} = P_g H u = 0. So H q(H) maps every unit
   vector to 0, and is the zero matrix.
2. *P = q(H) / q(0) is idempotent, and its range is ker H.* Write q(x) = q(0) + x s(x), with s a polynomial. Then
   q(x)² − q(0) q(x) = q(x) (q(x) − q(0)) = x q(x) s(x), so q(H)² − q(0) q(H) = H q(H) s(H) = 0 by step 1. Dividing
   by q(0)² gives P² = P. Next, HP = H q(H) / q(0) = 0, so the range of P lies in ker H. Conversely, if Hv = 0 then
   H^j v = 0 for every j ≥ 1, so q(H) v = q(0) v and Pv = v; so ker H lies in the range of P.
3. *dim ker H = trace P.* An idempotent matrix over a field of characteristic 0 is diagonalisable with eigenvalues in
   {0, 1} (its minimal polynomial divides x² − x, which has distinct roots), so its trace is the dimension of its
   range. By step 2, that range is ker H.
4. *trace q(H) = N · u[i0].* For g ∈ G, P_g commutes with q(H), so q(H)[g(i), g(i)] = q(H)[i, i]. G is transitive,
   so the diagonal of q(H) is constant, and trace q(H) = N · q(H)[i0, i0] = N · (q(H) e_{i0})[i0] = N · u[i0].

By steps 3 and 4, dim ker H = trace P = trace q(H) / q(0) = N · u[i0] / q(0). ∎

**Not used.** The lemma does not use that H is symmetric or diagonalisable, any representation theory, or the
theorem of Curticapean, Lindzey and Nederlof. So it tests their value rather than assuming it.

## Corollary for H_t

Let t be even, I the set of matchings, H = H_t, and G the relabellings acting on matchings.

1. *G is a symmetry group of H_t.* A relabelling σ is a bijection of the points that maps the pairs of p and of q to
   the pairs of σ(p) and σ(q). So it maps the cycles of p + q onto the cycles of σ(p) + σ(q), preserving their
   number. Hence p + q is one cycle through all t points exactly when σ(p) + σ(q) is, and
   H_t[σ(p), σ(q)] = H_t[p, q].
2. *G is transitive on matchings.* Given matchings p and p', list the pairs of each, {a_1, b_1}, …, {a_n, b_n} and
   {a'_1, b'_1}, …, {a'_n, b'_n}, and let σ map a_i to a'_i and b_i to b'_i. Then σ(p) = p'.
3. *Every matching has the same number D of one-cycle partners.* By 1, σ maps the partners of p bijectively onto the
   partners of σ(p), and by 2 every matching is some σ(p).

So Lemma KR applies to H_t with i0 the first matching.

## What the checker establishes (`skeinlab/krylov_check.py`, `check_krylov_rank`)

The checker receives a list of matchings, sparse rows (row i lists column indices), and the integer coefficients of
q. It imports no proposer. It refuses on the first failure, and otherwise:

- **S.** Every argument is of an exact standard sort: integers, lists, tuples and arrays of integers, never a
  subclass (card S1-R3). So indexing and slicing behave as Python's own types do, and the checks below read the same
  values each time. The proof below uses only that.
- **M.** The list holds N = (t−1)!! distinct perfect matchings of 0..t−1, so it is the whole index set I.
- **C1.** Every row lists exactly D = 2^(n−1) (n−1)! distinct indices in range, n = t/2.
- **C2.** For every listed pair (i, j), the union of matchings i and j is one cycle through all t points. This is
  walked directly.
- **C3.** The first matching has exactly D one-cycle partners among all N matchings, counted by brute force. By
  corollary step 3, so does every matching. With C1 and C2, row i lists exactly the columns where row i of H_t is 1.
  So the rows are H_t. The value of D is checked here, not assumed.
- **K.** q(0) ≠ 0. u = q(H_t) e_0 is computed by Horner's rule from the checked rows, and H_t u = 0 holds on all
  N entries. N · u[0] is divisible by q(0).

It returns dim ker H_t = N · u[0] / q(0) and rank H_t = N minus that. By Lemma KR, this is the rank over ℚ. The run
holds its controls in the record: at t = 4, 6, 8 and 10 the same route must give A4's certified ranks.

**The proposer is not part of the proof.** `skeinlab/krylov.py` builds the rows directly, and finds q from the
vectors H^j e_0 on one representative per coset type. Nothing in the proof depends on how q was found.

## The prediction, and why t = 12 (from the cited theorem; not used by the proof)

Curticapean, Lindzey and Nederlof (SODA 2018, arXiv 1709.02311, Theorem 4.4) give, over ℚ, rank H_{2n} = Σ f^{2λ}.
The sum runs over the partitions λ of n that do not cover (2, 2, 2), that is, that have fewer than three parts of
size at least 2. Here 2λ doubles every part, and f^μ is the number of standard Young tableaux of shape μ.

For n ≤ 5 no partition is omitted, and the sum is the whole space, of dimension (2n−1)!!. For n = 6 exactly one is
omitted, λ = (2, 2, 2), with 2λ = (4, 4, 4). Its hook lengths are 6·5·4·3, 5·4·3·2 and 4·3·2·1, with product
1,036,800, so f^(4,4,4) = 12! / 1,036,800 = 462. The prediction is therefore 10,395 − 462 = 9,933. The run computes
the same sum by `run_all.cln_rank` before the look.
