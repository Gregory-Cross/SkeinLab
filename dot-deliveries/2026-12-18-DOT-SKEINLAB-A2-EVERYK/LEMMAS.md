# Seven connection-rank formulas on SkeinLab’s gluing domain

**INFERENCE — proved for all seven.** Let $k$ be a nonnegative integer and $F$ any field, of characteristic $p$ (write $p=0$ for characteristic zero). Let $S(k,b)$ count the partitions of $[k]$ into $b$ blocks, with $S(0,0)=1$. Set $B(k,r)=\sum_{0\le b\le\min(k,r)} S(k,b)$. The empty product is 1.

| Count | Characteristic zero | Characteristic $p>0$ |
|---|---:|---:|
| Proper 2-colourings | $B(k,2)$ | $B(k,2\bmod p)$ |
| Proper 3-colourings | $B(k,3)$ | $B(k,3\bmod p)$ |
| Proper 4-colourings | $B(k,4)$ | $B(k,4\bmod p)$ |
| Independent sets (not maximal) | $2^k$ | $2^k$ |
| Matchings (including empty) | $2^k$ | $2^k$ |
| Perfect matchings | $2^k$ | $2^k$ |
| Acyclic orientations | Bell number $B(k,k)$ | $B(k,p-1)$ |

**SOURCE — conventions.** At [486d287](https://github.com/Gregory-Cross/SkeinLab/commit/486d2876fd4bf721347b9b5ddf2496e2e5fd8305), see `README.md` (A2/A3), `skeinlab/graphs.py` (boundary and glue), `skeinlab/params.py` (multigraph counts), and `handoffs/A1b-A2.md` (census). Inputs are simple pieces with $k$ distinct indexed boundary vertices and arbitrarily many private vertices. Only labels are identified. Parallel edges in glued graphs remain distinct: ignoring a repeat for a count invariant under repeats is not a change in the gluing rule. The entries are evaluated as integers, then mapped to $F$.

**INFERENCE — rank convention.** The rank of the infinite matrix is the supremum of finite submatrix ranks. For integer matrices, scalar extension from $ℚ$ or the prime field does not change rank, by finite minors. We use an upper factorization and an explicit square gluing submatrix of that rank. No division by a field element which might vanish is made in the proof.

## 1. Three proper-colouring counts

**INFERENCE — factorization.** Write $P_G(\pi;x)$ for the following polynomial with integer coefficients. Sum over all subsets $A$ of the individual edges of $G$ for which no component of the spanning graph $(V(G),A)$ meets two different blocks of $\pi$; the term is $(-1)^{|A|}x^{c_0(A)}$, where $c_0$ counts components disjoint from the boundary. For a positive integer $x\ge k$, prescribe a distinct colour to each block. Inclusion–exclusion over the events “the endpoints of edge $e$ have equal colour” gives exactly $P_G$: a component meeting a prescribed block is forced, a component meeting incompatible blocks makes the event intersection empty, and a component disjoint from the boundary has $x$ choices. It does not matter which injection of blocks into colours is prescribed.

In $G\cdot H$, the restrictions of a proper colouring agree on the boundary; for a fixed assignment the two interiors can be coloured independently. Grouping by equality partition gives
$$
\chi_{G\cdot H}(x)=\sum_{\pi\vdash[k]} (x)_{|\pi|}P_G(\pi;x)P_H(\pi;x).
$$
Here $(x)_b=x(x-1)\cdots(x-b+1)$. Both sides are integer polynomials, so equality at infinitely many integers proves the identity over $ℤ[x]$. In particular the identity can be specialized before or after reduction in any field; no interpolation is being done inside a finite field. This gives an upper bound equal to the number of nonzero diagonal coordinates.

**INFERENCE — realization.** For each partition $\rho$, use the simple, boundary-only, complete multipartite graph with parts $\rho$. Its $\pi$ entry is 1 if $\pi$ refines $\rho$, and 0 otherwise: all vertices have prescribed colours, and an edge tests only its two prescribed colours. This holds as a polynomial by the same infinite-integer argument. The resulting square matrix $Z$ is triangular with diagonal 1 in a linear extension of the refinement order (or its reversal). The actual witness gluing matrix is $Z\,\mathrm{diag}((x)_{|\pi|})Z^{\mathsf T}$; since $Z$ is unimodular, its rank meets the upper bound after specialization.

At $x=q\in\{2,3,4\}$, the integer products vanish for $b>q$; in characteristic $p>0$ the first multiple-of-$p$ factor occurs at index $q\bmod p$ in the zero-based product. Thus precisely $0\le b\le q\bmod p$ survive (characteristic zero: $b\le q$). In particular $p\mid q$ gives rank zero only for $k>0$, not for the empty boundary.

## 2. Acyclic orientations

**SOURCE.** Stanley, “Acyclic orientations of graphs,” *Discrete Mathematics* 5 (1973), 171–178, Corollary 1.3, p. 174. [Original PDF](https://sites.math.washington.edu/~reu/papers/current/jair/acyclic.pdf#page=4), [DOI](https://doi.org/10.1016/0012-365X(73)90108-8). The corollary identifies $(-1)^{|V|}\chi_G(-1)$ with the acyclic-orientation count. Accessed 2026-12-18 UTC. It is not a connection-rank theorem.

**INFERENCE — factorization and realization.** Apply Stanley to the underlying simple graph: each direction on a simple edge has exactly one lift to all of its copies in an acyclic orientation, since opposite directions on parallel edges give a directed 2-cycle. Proper-colouring polynomials also ignore repetitions. The vertex identity $|V(G\cdot H)|=|V(G)|+|V(H)|-k$ expresses the AO matrix as the specialized chromatic matrix at $x=-1$, multiplied by $(-1)^{|V(G)|}$ on rows, the same sign for columns, and the global factor $(-1)^k$. The signs are units in every field. The preceding factorization and complete multipartite witnesses therefore apply, and $(-1)_b=(-1)^b b!$ survives exactly for $b<p$ in characteristic $p>0$. In characteristic zero all partitions survive. As a separate transfer, integer chromatic values at $-1$ and $p-1$ reduce identically mod $p$, explaining the effective colour count $p-1$.

## 3. Independent sets, matchings and perfect matchings

**INFERENCE — state definitions and kernels.** Index coordinates by subsets of $[k]$. For independent sets, the local coordinate at $T$ counts sets whose occupied boundary is exactly $T$. Two sets glue uniquely when they agree on the boundary, with kernel $I$. Parallel edges are immaterial. For matchings, $T$ is the exact set of boundary vertices incident to chosen local edges. Restriction to the two original edge sets is unique even with parallel edges. Two ordinary matchings combine exactly when their boundary supports are disjoint: the kernel is the $k$-fold tensor power of $[[1,1],[1,0]]$ (state order empty then occupied). For perfect matchings, each local set must additionally cover every private vertex. Supports must then be complementary, giving the tensor power of $[[0,1],[1,0]]$. These kernels are invertible over $ℤ$: the one-label determinants are $-1$ for both matching kernels and $+1$ for $I$; tensor the inverses.

**INFERENCE — uniform realization.** For each label use either an isolated boundary vertex or one edge to a private leaf. Their coordinate matrices, per label and in that row order, are $[[1,1],[2,1]]$ for independent sets, $[[1,0],[1,1]]$ for ordinary matchings, and $[[1,0],[0,1]]$ for perfect matchings (the leaf must be covered). Each determinant is a unit. The $k$-fold disjoint unions give tensor powers of these matrices, hence an invertible coordinate chart over every field. The $k=0$ empty tensor is $[[1]]$. Combining the upper kernels with these lower witnesses proves the three exact ranks.

**INFERENCE — smaller witnesses for the original census.** The direct controls use at most one private vertex per piece; this places them in A2's complete $n\le5$ census for $k\le4$, up to isomorphism preserving labels.
- For matching and perfect matching, sort $S\subseteq[k]$, pair its labels by disjoint edges, and, if odd, match the last label to one private leaf. Set $S=\varnothing$ uses no edges. Only local supports $T\subseteq S$ occur, and support $S$ forces every edge, giving coefficient 1. For the perfect case the leaf must be covered; the full support still has exactly one realization. The coordinate chart is triangular with diagonal 1.
- For independent sets, set $S=\varnothing$ gives the constant row 1. A singleton $S=\{i\}$ gets one private leaf and row $2-x_i$, where $x_i$ is the occupied flag. For $|S|\ge2$, place a boundary star on $S$ with center $c$ and no other edges. The row is the Boolean function $\prod_{j\in S-\{c\}}(1-x_c x_j)$. Reducing $x_i^2=x_i$, the full-support monomial $x_S$ occurs only by taking every leaf factor's quadratic term, and has coefficient $(-1)^{|S|-1}$. Other supports are proper subsets; the singleton coefficient is $-1$. Coefficients thus give a triangular matrix with unit diagonal up to signs. Evaluation of monomials on exact chosen sets $T$ is the Boolean zeta matrix $[U\subseteq T]$, again unitriangular. The witness coordinate matrix is invertible in all characteristics.

## 4. What the finite checks establish

**INFERENCE — checker obligations by count.** The trusted lemmas above supply the all-size upper bound and the lower realization; a finite arithmetic checker does not re-prove them. For each query it must validate the count, boundary size and field characteristic, bind the certificate to that exact query, recompute the integer rank, and refuse inconsistent evidence.

| Count | Finite arithmetic check | Independently evaluated local checks and lower witnesses |
|---|---|---|
| Proper 2-, 3-, 4-colourings individually | Recompute full histogram $S(k,b)$ from surjection inclusion–exclusion, then count the entries surviving the respective $q$ cutoff | Literal assignments to vertices of glued multipartite pieces; boundary refinement coordinates tested at small $k$, exact field rank of glued matrix |
| Acyclic orientations | Same histogram; all blocks in char zero, $b<p$ otherwise | Sink-set inclusion–exclusion counts acyclic orientations directly. Every DAG has a sink; for any independent nonempty required sink set, incident directions are forced and the remaining induced graph is free. Separately compare with enumeration of directions and rejection of directed cycles, with repeated edges, on all four-vertex simple supports |
| Independent sets | Empty histogram and $2^k$ | Vertex-selection recursion on glued census-sized star witnesses; one-label leaf table tested |
| Matchings | Empty histogram and $2^k$ | Edge-selection recursion on glued pairing witnesses, with unmatched vertices allowed; separate distinct-parallel-edge control |
| Perfect matchings | Empty histogram and $2^k$ | Same recursion, all vertices required covered, and distinct-parallel-edge control |

**SOURCE — implementation scope.** Proposer uses the Stirling recurrence; checker independently counts labelled surjections by exclusion of omitted targets and divides the integer result by $b!$ before any reduction. **INFERENCE.** The quotient is integral because surjections have exactly $b!$ labellings per partition, including the empty case. Both reuse SkeinLab's pinned deterministic is_prime_u64 predicate for field validity. The executable caps $0\le k\le64$, characteristic zero or prime $p<2^{64}$, are resource/API limits, not mathematical hypotheses. The direct controls additionally cap $k\le6$. The checker imports no proposer. The direct graph counters use neither arithmetic path, project parameter evaluation, nor Duet's probe.

**INFERENCE — smallest boundary qualification.** The unreviewed probe loops over $b=1,\ldots,k$ for the four partition counts. If its advertised scope includes $k=0$, it returns 0 instead of 1 there. This is the first and only correction found: include the empty partition. The empty graph gives entry 1 for all seven counts, and the upper bound is 1. No published $k=1,\ldots,4$ entry changes. If “every $k$” means only positive $k$, the probe already has the right value at every $k$ in that domain.

## 5. Prior art and novelty

- **SOURCE.** L. Lovász, *The Rank of Connection Matrices and the Dimension of Graph Algebras*, MSR-TR-2004-82 (2004), [Theorem 2.2, p. 5](https://arxiv.org/pdf/math/0408232#page=5), gives the orbit count for a twin-free weighted target in its real setting. *Large Networks and Graph Limits*, [Prop. 4.17, pp. 47–48, author copy](https://lovasz.web.elte.hu/bookxx/hombook-almost.final.pdf#page=59), gives the real chromatic rank and already uses its partition diagonalization; Example 4.14 gives the real perfect-matching rank. Accessed 2026-12-18 UTC.
- **INFERENCE.** $K_q$ is twin-free and its tuple orbits are equality partitions with at most $q$ parts. A hard-core two-state target (one looped unoccupied state, one unlooped occupied state, one joining edge) is rigid and twin-free, so Lovász also gives $2^k$ for independent sets in characteristic zero. The chromatic rank at $-1$ and Stanley already give the characteristic-zero AO rank.
- **SOURCE.** J.-Y. Cai and A. Govorov, *On a Theorem of Lovász that hom(·, H) Determines the Isomorphism Type of H*, [arXiv:1909.03693v2, Thm. 9.2 and Eq. (9.5)](https://arxiv.org/pdf/1909.03693v2#page=19), gives the arbitrary-field class-weight mechanism: sum weights over equal pinned homomorphism functions and count classes whose summed weight is nonzero. Its general identification with automorphism orbits requires characteristic zero. Accessed 2026-12-18 UTC.
- **INFERENCE.** For $K_q$, pin functions within a partition are equal by colour permutation; unequal partitions are distinguished by a single boundary edge (0 vs 1). All weights are 1, so each class has summed weight $(q)_b$. For the hard-core target a private leaf at a differing coordinate distinguishes pinned states by counts 1 vs 2, unequal in every characteristic. All classes are singletons with weight 1. These are direct all-field specializations, and the Stanley plus $p-1$ transfer gives the positive-characteristic AO formula. No separate all-field AO statement is needed to derive it.
- **SOURCE.** Cai and Govorov, *Perfect Matchings, Rank of Connection Tensors and Graph Homomorphisms*, *Combinatorics, Probability and Computing* 31 (2022), 268–303, [DOI](https://doi.org/10.1017/S0963548321000286), see the weighted-matching decomposition and realization sections ([arXiv:1909.03179v2, §§4.2–4.3](https://arxiv.org/pdf/1909.03179v2)). Here the parameter $a=0$ counts perfect matchings and $a=1$ ordinary matchings. Accessed 2026-12-18 UTC.
- **INFERENCE.** At two input pieces, their boundary kernel is the tensor power of $[[a,1],[1,0]]$, with unit determinant, and their leaf realizations already give the same rank mechanism. No claim about symmetric tensor rank in characteristic two is needed here.

**INFERENCE — contribution.** The seven formulas are known results or direct consequences of the cited literature. The contribution is the self-contained specialization to SkeinLab's simple-piece and parallel-edge model, census-sized realizations, independently checked finite certificates, and test evidence, not seven new mathematical rank theorems.
