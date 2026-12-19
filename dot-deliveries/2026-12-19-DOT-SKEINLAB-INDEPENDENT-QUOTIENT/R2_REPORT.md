# Card 0028 · R2 independent rank

## Standing and reproduced outcome

R2 received only the locked theory (`370de9b29a44707357e6a291962e099b5d528487`, identifier supplied by the coordinator) and public mathematical source links. No production builder/test, prediction file, result handoff or other seat was consulted. The modular program consumes only `t`, field and algorithm choices; it does not import the analytic program or use its answers to stop. The analytic program has no matrix or quotient input. Representation theory, the definition of H and public mathematical sources are shared background, not independent discoveries.

| t | Matchings N | Modular rank for each of 1000003, 1000033, 1000037 | Exact rank over Q | Kernel dimension |
|--:|--:|--:|--:|--:|
| 4 | 3 | 3 | 3 | 0 |
| 6 | 15 | 15 | 15 | 0 |
| 8 | 105 | 105 | 105 | 0 |
| 10 | 945 | 945 | 945 | 0 |
| 12 | 10,395 | 9,933 | 9,933 | 462 |
| 14 | 135,135 | not run | 114,114 | 21,021 |
| 16 | 2,027,025 | not run | 1,383,525 | 643,500 |
| 18 | 34,459,425 | not run | 17,393,805 | 17,065,620 |
| 20 | 654,729,075 | not run | 224,617,107 | 430,111,968 |

The large-width ranks use exact representation-theoretic arithmetic, not an executed dense matrix, a Krylov computation, a quotient eigenbasis, or a finite-field extrapolation. At t=12, the only zero isotype is nu=(2,2,2), i.e. Specht shape (4,4,4). All three fields have a 9,933-minor with a nonzero determinant. The rational nullity of 462 proved below closes the rank interval; the three modular results do not on their own give an upper bound. More generally a nonzero optimal minor over a prime field is a nonzero integer minor.

## Executed direct lower bounds

The independent matching list starts with all t vertices free and pairs the greatest free vertex with each free lower vertex. Each matching has one path fixed by its partner for the greatest free vertex at every stage. Counts, uniqueness and involutions were checked. To form H, follow the pair of involutions v → B(A(v)) from vertex 0. On a component of half-length k it first returns after k iterations, including k=1 for a shared edge; a return after m=t/2 therefore tests precisely one alternating component. All diagonal values and row degrees were checked (degree 2^(m-1)(m-1)!), plus full symmetry. An independent neighbor flood using both matching edges was checked on every upper-triangular pair through t=10 and deterministically sampled pairs plus the entire diagonal at t=12 (248,380 pairs total). Samples use (31i+193j) mod 227 = 0, plus i=j, for the enumerated pair indices i≤j; complete H was built and eliminated regardless of sampling.

Finite field ranks are by full-column Gaussian elimination, consuming freshly generated full matrices. The program independently tests all three fixed modulus choices by trial division. For each active panel of at most 256 columns, choose the first available nonzero pivot row in each column, skipping empty columns. Record the row swaps and multipliers and eliminate the panel. Suppose it has d pivots after swaps. In the original trailing right block, if the top d rows are T and the rest B, solve unit triangular L11 U=T by block forward substitution and write B−L21 U in the active right block. This is the same sequence of row operations as unblocked elimination. Each panel verifies its residual below the pivot rows is all zero; the outer loop inspects every column unless the row rank is already full. Ordered (original row, column, pivot value) traces and their pivot products report nonzero minor witnesses in the JSON outputs. The minor uses original rows in pivot order and columns in increasing pivot order; restricting Gaussian elimination to those rows and columns gives the same pivot values, so the product is the determinant modulo the prime.

### Binary64 is an exact integer carrier here

All stored field entries are centered integer residues |a|≤(p−1)/2<2^19; p is odd and p<2^20. The only BLAS calls are dot products of at most 256 such products. Every term, absolute partial sum under any association, and final sum has absolute value <2^46 and is integer, hence exactly representable with 53 binary significand bits. Subtracting the result from a centered cell has magnitude <2^47. The reducer computes x−p floor(fl(fl(x fl(1/p))+0.5)). Round-to-nearest binary64 multiplication, reciprocal and addition perturb x/p+0.5 by at most (3u+3u²+u³)|x|/p+u/2 for u=2^−53. Since |x|<2^47 and p<2^20, this is <1/(2p). With integer x and odd p, the exact x/p+0.5 is at least 1/(2p) from every integer, so the floor selects the exact centered quotient. Its product with p and the final subtraction are exact integers with magnitudes far below 2^53. Contraction to one correctly rounded FMA cannot increase that bound beyond the stated margin. One-term panel arithmetic is covered by the same bound and modular inverse uses exact integer arithmetic. No fast-math flags. This is modular elimination, not approximate real rank.

The 54 executable controls include full pivot-trace comparison against plain Python-integer Gaussian elimination on four arbitrary families, with four panel widths per prime; also both signs of a 256-term maximal-residue exact dot product checked against Python integers. No analytic expected rank was a control input during elimination.

## Exact rational upper and lower bounds

**SOURCE.** Collins and Matsumoto, [*On some properties of orthogonal Weingarten functions*](https://arxiv.org/pdf/0903.5143), §2 defines the Gram matrix with entry d to the number of connected components for the two pairings. The spherical normalization is §3, (3.4); the zonal specialization is (3.6). The direct Gram expansion is §4, (4.5)–(4.6), with orthogonal idempotents and their sum in Lemma 4.3(1) and (4.8). These are Gram identities, not a claim about ranks inferred from the reciprocal Weingarten matrix. For related modified-content and tableau facts see Matsumoto, [*Jucys–Murphy elements, orthogonal matrix integrals, and Jack measures*](https://arxiv.org/pdf/1001.2345), Theorem 4.1 and Corollary 4.2. The theory lock's [5] URL `1109.2409` points at a different paper, and "Proposition 4.1" is "Theorem 4.1" in the correct preprint; the primary Gram proof here uses Collins–Matsumoto directly.

**INFERENCE.** Put V=Q[M_t] and let rho permute matchings. Let f be `dim S^(2nu)`. On V its isotypic projector is the rational matrix

    P_nu = f/(2m)! * sum_{g in S_(2m)} chi_(2nu)(g^-1) rho(g).

For representative maps sigma_A M_0=A and sigma_B M_0=B, the permutations mapping B to A are sigma_A h sigma_B^-1 with h in the stabilizer. Averaging the character over these, using conjugacy invariance and replacing h by its inverse, gives 
`(P_nu)_(A,B) = (f/N) omega^nu(sigma_A^-1 sigma_B)`. Thus this is the projector appearing in the cited Gram expansion. The matching representation is multiplicity one with one S^(2nu) for each nu partitioning m, as also obtained from the spherical idempotents: the projector above has constant diagonal f/N, so its trace is f. Its rationality follows from the integer characters of the symmetric group (or the rational construction of Specht modules).

The degree-polynomial operator G(z) whose (A,B) entry is z^(number of components) therefore equals 
`sum_nu P_nu prod_((i,j) in nu)(z+2j-i-1)`. The published integer-d equality for every d≥m implies coefficient equality because both sides are polynomials. Taking [z] gives H, with eigenvalue theta_nu = [z] of the product on im P_nu. Every diagram has (1,1), so at least one factor is z. A second z needs i=2j−1 with j≥2, which forces (3,2) into the diagram by containment. Conversely (3,2) contributes a second z. With exactly one z factor the linear coefficient is a product of nonzero integers. Hence theta_nu=0 iff the third part of nu is at least 2.

In particular K=sum_{nu:nu_3≥2}P_nu is an explicit rational projector, H K=0, and H is invertible on the complement with inverse there sum_{theta_nu≠0}P_nu/theta_nu. An equivalent projector specified without character enumeration is `K = prod_{distinct nonzero theta} (I - H/theta)`; the ascending integer polynomial coefficients and positive denominator are in each width's JSON. Those coefficients were exact-evaluated at every labeled eigenvalue, giving the characteristic indicator of the kernel. Thus rank_Q is exactly the sum of dimensions with nonzero theta, and this supplies the complementary rational upper bound even in large widths.

**EXECUTED.** R2 expanded every labeled Gram product in exact integers and independently checked its first coefficient by the one-zero-product test. Every hook dimension was recomputed by removing the corner occupied by the largest standard tableau label, and the total was checked against (2m−1)!!. Spectral tr H=0 and tr H²=N·degree were both checked at all nine widths. Neither quotient code nor R1 eigenvectors enter this route.

## Files and rerun

- `r2_matrix.cpp`, `r2_modular.py`, `run_r2.sh`: full H generator, field checks and modular elimination. From this directory run `./run_r2.sh 4 6 8 10 12` (GNU C++20/OpenMP and Python/NumPy with binary64 BLAS; rebuilds the shared object). Can set `OPENBLAS_NUM_THREADS_R2`; default 2.
- `r2_analytic.py`: exact Gram coefficients, `nu` labels, dimensions and kernel projector evidence. From here run `python -B r2_analytic.py`.
- `modular_run.log`, `modular_controls.json`, `modular_t*.json`: direct run and pivot minor witnesses. Each H has the fingerprint of its whole unsigned-byte row-major matrix. Matrices are reproducible and not stored in the handoff.
- `analytic_run.log`, `analytic/rank2-t*.json`: exact integer output from the independent Gram computation.
- `verify_own.py`, `verification.json`, `verification_run.log`: after-the-fact comparison of R2's own outputs, with scope of unrun cases explicit.
