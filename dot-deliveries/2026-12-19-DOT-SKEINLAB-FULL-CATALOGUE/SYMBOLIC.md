# 0025 symbolic tier

**VERDICT: 12/12 threshold clauses refuted; no certified rule.**

**SOURCE.** The core R4 gate qualified exclusion and optional-versus-required; proof difficulty did not qualify. This exact post-gate test follows [SYMBOLIC-PROTOCOL.md](SYMBOLIC-PROTOCOL.md) and the committed [SYMBOLIC-CANDIDATES.json](SYMBOLIC-CANDIDATES.json); neither new clauses nor a new feature cap were selected from the primary scores.

The fixed salt 25001 development training set generated at most six formulas per target: six ranked source fit columns, optional one checked-relaxation or label-blind graph atom, and fixed observed thresholds. Development negatives, committed-pool negatives, and the new seeded falsification panel are distinguished. A first private witness is repriced by a separate conditional DP that forces and forbids the actual edge. Counts below refer to **qualifying** firings; out-of-target firings were recorded privately and never counted as negatives.

| Rule | Train correct / false | ID correct / false | Annulus correct / false | Checkerboard correct / false | Fresh correct / false | Disposition |
|---|---:|---:|---:|---:|---:|---|
| excluded-1 | 4,295 / 226 | 976 / 39 | 27 / 5 | 137 / 25 | 28 / 2 | refuted |
| excluded-2 | 1,094 / 58 | 257 / 16 | 10 / 2 | 33 / 8 | 6 / 2 | refuted |
| excluded-3 | 4,342 / 238 | 993 / 41 | 29 / 6 | 87 / 16 | 30 / 5 | refuted |
| excluded-4 | 4,074 / 224 | 909 / 38 | 21 / 5 | 122 / 25 | 28 / 2 | refuted |
| excluded-5 | 4,070 / 233 | 921 / 37 | 23 / 6 | 86 / 16 | 29 / 5 | refuted |
| excluded-6 | 4,693 / 272 | 1,071 / 36 | 37 / 3 | 151 / 42 | 28 / 3 | refuted |
| optional-1 | 101 / 1 | 3 / 0 | 0 / 0 | 23 / 0 | 0 / 0 | refuted |
| optional-2 | 92 / 4 | 9 / 0 | 0 / 0 | 3 / 0 | 1 / 0 | refuted |
| optional-3 | 88 / 4 | 9 / 0 | 0 / 0 | 3 / 0 | 1 / 0 | refuted |
| optional-4 | 120 / 11 | 7 / 3 | 0 / 0 | 32 / 1 | 2 / 0 | refuted |
| optional-5 | 117 / 11 | 7 / 3 | 0 / 0 | 33 / 1 | 2 / 0 | refuted |
| optional-6 | 157 / 29 | 8 / 7 | 2 / 0 | 41 / 1 | 3 / 0 | refuted |

**SOURCE.** Committed-pool audit covered all 2,400 original exact-labelled small test graphs. Fresh adverse search attempted 68; 68 were distinct after the frozen dedup rule. The witness verifier independently reconstructed both exact conditional optima on 30 first negative cases. A protected edge has forced optimum equal to global optimum; an edge required in every optimal tour has strictly larger avoided optimum. Each witnessed negative contradicts the associated general threshold implication even though ranking can remain positive.

**INFERENCE.** The ranking gains are not evidence of exact edge deletion, a universal geometric theorem, or transfer to large n. The symbolic candidates remained within the prespecified small grammar. A surviving numeric formula among other grammars, if any, would still require a proof and an independently reviewed checker. No rule was integrated.
