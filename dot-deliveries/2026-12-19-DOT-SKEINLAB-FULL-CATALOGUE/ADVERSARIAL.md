# Adversarial appendix: fits on edited public counterexamples

**Verdict (INFERENCE).** A large exclusion ranking lift and a smaller optional/required lift appeared on this selected stress panel. Difficulty ranking did not materially change. The panel is dependent and selected: it is not one of the three hold-outs, provides no confidence interval, and does not affect the 0025 gate.

**SOURCE.** The supplement was sealed at `00cab0198cf8c86fc2c889dcabae4b6d1c87bf9a`; all 16 locally computed model and manifest hashes matched the public lock at `e5d283bfa0c9f92d486e608f9ab2c8d568ac019f` before this run. The 0024 source was filtered to whitelisted public-provenance cycle cases. No 0025 concealed token, label, or data row was used.

### Exact outcomes

63 matrices: 21 distinct bases and their 21 single-edge −1 and 21 +1 edits, n=8–12. All 2,745 edges had exact labels: 1,854 excluded, 434 optional, 457 required. The independently checked cheap screen closed 1,412 edges; none was protected. Every ±1 target decision matched the cost sensitivity identity. All edits were distinct and admitted.

| Score panel | Matrices | Excluded | Optional | Required | Cheap-closed |
|---|---:|---:|---:|---:|---:|
| Base | 21 | 605 | 161 | 149 | 481 |
| −1 | 21 | 661 | 76 | 178 | 509 |
| +1 | 21 | 588 | 197 | 130 | 422 |

**SOURCE.** The −1 target edits changed 10 optional edges to required and kept 11 required. The +1 edits changed the 10 optional edges to excluded; 6 required edges became optional and 5 stayed required. Across all edges in those same cases, the downward/upward edits changed 85/100 exact statuses and 32/89 cheap-screen statuses.

### Sealed comparisons

Instance-equal AP on both-class graphs. Ranges below are over the same five sealed salts, not uncertainty intervals. Rank-4 full minus rank-4 matched keeps all controls and whole-graph measures identical. Extended V1 classification floors are on the same both-class rows; these are diagnostics, not AP loss bounds.

| Target | Both-class matrices | Matched AP | Full AP | Δ AP | V1 floor |
|---|---:|---:|---:|---:|---:|
| excluded | 50 | +0.77220 to +0.77480 | +0.88219 to +0.90027 | +0.10803 to +0.12807 | 4/1088 |
| difficulty | 58 | +0.99619 to +0.99637 | +0.99561 to +0.99684 | -0.00058 to +0.00050 | 1/2540 |
| optional | 24 | +0.93502 to +0.93620 | +0.97630 to +0.98076 | +0.04108 to +0.04514 | 1/450 |

Family entries are both-class matrices and five-salt Δ AP range. One base plus its two dependent edits accounts for all three wider-0013 observations.

| Public source family | Bases | Exclusion n; Δ | Difficulty n; Δ | Optional n; Δ |
|---|---:|---|---|---|
| adverse-0017 | 4 | 11; +0.07359 to +0.14022 | 12; -0.00092 to +0.00000 | 5; +0.00535 to +0.01002 |
| bridge-0020 | 2 | 4; +0.03958 to +0.08681 | 6; +0.00000 to +0.00000 | 3; +0.11215 to +0.11215 |
| exchange-0012 | 3 | 8; +0.00631 to +0.01158 | 7; -0.00358 to +0.00137 | 5; +0.05848 to +0.07020 |
| focus-0016 | 2 | 6; +0.09043 to +0.11262 | 6; -0.00331 to -0.00161 | 1; -0.00909 to -0.00909 |
| near-0020 | 3 | 9; +0.10307 to +0.11631 | 9; +0.00000 to +0.00000 | 3; +0.10805 to +0.13816 |
| static-0017 | 2 | 1; +0.00000 to +0.00000 | 3; -0.00000 to -0.00000 | 3; -0.00000 to -0.00000 |
| train-0017 | 4 | 8; +0.01983 to +0.11137 | 12; +0.00187 to +0.00344 | 3; -0.01715 to -0.00820 |
| wider-0013 | 1 | 3; +0.74589 to +0.74589 | 3; -0.00000 to -0.00000 | 1; +0.02198 to +0.02198 |

The aggregate JSON preserves per-edit and per-family eligibility, V1 floors, all sealed arms and edited-arc logit ranges. Individual rows and proof receipts are private replay only.
