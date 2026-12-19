# What the algebra bounds in the measured DP

SOURCE, 2026-12-19 UTC. Cygan, Kratsch and Nederlof, [Fast Hamiltonicity Checking via Bases of Perfect Matchings](https://arxiv.org/pdf/1211.1506), Definition 3.1, Theorem 3.4 and Corollary 3.5, give a GF(2) factorisation of the matching connectivity matrix H_t using the complement-paired basis matchings. Bodlaender, Cygan, Kratsch and Nederlof, [Deterministic single exponential time algorithms for connectivity problems parameterized by treewidth](https://arxiv.org/pdf/1211.1505), Theorem 3.7 and §3.7, give weight-ordered representative selection. Curticapean, Lindzey and Nederlof, [A Tight Lower Bound for Counting Hamiltonian Cycles via Matrix Rank](https://arxiv.org/pdf/1709.02311), Theorems 4.1 and 4.4, give the representation-theoretic rational-rank sum used for comparison.

SOURCE. Pinned SkeinLab [A4](https://github.com/Gregory-Cross/SkeinLab/blob/986fabba382541a142f3b2c0cd36958b99de8cd7/handoffs/A4.md) actually certifies t=4,6,8,10 over GF(2). The numbers at larger t below use CKN's theorem, not a new explicit full-matrix computation. SkeinLab [A6](https://github.com/Gregory-Cross/SkeinLab/blob/986fabba382541a142f3b2c0cd36958b99de8cd7/handoffs/A6.md), see also [A6-R4](https://github.com/Gregory-Cross/SkeinLab/blob/986fabba382541a142f3b2c0cd36958b99de8cd7/handoffs/A6-R4.md), supplies the complementary-degree block interpretation of W_k.

| Exposed endpoints t | Total matching rows | GF(2) rank | Rational rank |
|---:|---:|---:|---:|
| 10 | 945 | 16 | 945 |
| 12 | 10,395 | 32 | 9,933 |
| 14 | 135,135 | 64 | 114,114 |
| 16 | 2,027,025 | 128 | 1,383,525 |
| 18 | 34,459,425 | 256 | 17,393,805 |
| 20 | 654,729,075 | 512 | 224,617,107 |

INFERENCE. For each closing-branch/event, the forgotten vertices have degree 2 and as-yet unintroduced vertices degree 0, except the explicitly active reserved anchors. Thus a full exact degree profile restricts injectively to its live bag. For t degree-one vertices within one such profile, the opposite piece must give complementary degrees; compatibility is H_t on those endpoints. Its canonical-column projection preserves whole-row dependence. Replay verifies each XOR cites distinct actually kept states of the same full profile and no greater weight. If a dropped partial tour has a compatible completion, evaluation at its completion column gives an odd sum, so some cited row can use that same completion without increasing cost. Exact duplicate descriptors are an even simpler substitution with the same degree and matching. The t=0 sentinel is one, not the displayed endpoint formula. W_k has rank 2 plus the sum of binomial(k,t) times 2^(k−t) times rank(H_t) over even t>0; it is a coarse aggregate cap within one bag of k vertices for reduced profiles, never a cross-branch count. See per-stage telemetry. Raw may exceed a profile's rank without a bug; reduced and threshold-lazy cannot.

INFERENCE. On the mandatory-port stress family, after a K4 block's interior is processed, its degree-two port neighbours force the spoke edges; the internal selected edges form one of three perfect matchings. In each block the three GF(2) rows sum to zero after pairing with any external matching: if the outside already closes a cycle, all are zero; otherwise two of the three reconnectings give one cycle. Therefore five independent four-port blocks admit 243 realizable same-profile prefixes but span at most 32 in that special subspace. The universal 512 is an upper bound, not a prediction that a sample reaches 512. Any speed claim must compare equal preprocessing in raw and representative arms.

SOURCE / scope. No optional rational implementation, no unpublished rational-matrix recalculation, and no inference that one field comparison is a different TSP optimum.
