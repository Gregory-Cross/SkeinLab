# References and prior-work check

Accessed **2026-12-19**. This was a public, mathematical-term search. No full-text claim is made where only an abstract was accessible.

## Primary sources

1. **SOURCE (known local premise).** Roy Jonker and Ton Volgenant, “Nonoptimal Edges for the Symmetric Traveling Salesman Problem,” *Operations Research* 32(4), 837–846 (1984). [INFORMS abstract](https://pubsonline.informs.org/doi/abs/10.1287/opre.32.4.837). “The simple identification rules are based on the fact that a solution can be optimal only if it is 2-optimal.” The publisher abstract also describes a 1-tree setting. The full original paper was not verified from an accessible public copy. The description of their two-reconnection sufficient condition was read in Cook et al., introduction.
2. **SOURCE (local compatibility).** Stefan Hougardy and Rasmus T. Schroeder, “Edge Elimination in TSP Instances,” WG 2014, LNCS 8747, 275–286, [author PDF](https://www.or.uni-bonn.de/~hougardy/paper/1402.7301.pdf#page=3), §2, equation (1) and Lemma 1: “Any two edges in an optimum TSP tour are compatible.” Their sufficient incompatibility checks both reconnections of a disjoint pair. This and their later local elimination theorem concern optimal tours, not the marked subtour-LP threshold.
3. **SOURCE (local versus LP reduction, not this comparison).** William Cook, Keld Helsgaun, Stefan Hougardy and Rasmus T. Schroeder, “Local elimination in the traveling salesman problem,” *Mathematical Programming Computation* 16, 599–628 (2024), [publisher full text](https://link.springer.com/article/10.1007/s12532-024-00262-y). Introduction (Jonker–Volgenant), §5.1.4 (LP reduced costs), §5.2.1 (LP relaxations over sparse edge sets): “Unlike reduced-cost elimination, our combinatorial routines can remove edges that take on positive values in an optimal solution to an LP relaxation”. Positive value in a selected, unforced relaxation optimum is not the value of a re-solved forced face; the moves there are not restricted to strict direct 2-opt.
4. **SOURCE (small-size subtour polytope).** Geneviève Benoit and Sylvia Boyd, “Finding the Exact Integrality Gap for Small Traveling Salesman Problems,” *Mathematics of Operations Research* 33(4), 921–931 (2008), [publisher entry](https://pubsonline.informs.org/doi/abs/10.1287/moor.1080.0337) and [article text, §3 onward](https://static.aminer.org/pdf/PDF/000/406/746/finding_the_exact_integrality_gap_for_small_traveling_salesman_problems.pdf). They determine the worst **unforced** metric SEP gap at each size through ten. Sylvia Boyd's [author catalog (conventions and exclusions)](https://www.site.uottawa.ca/~sylvia/subtourvertices/index.htm) publishes the [single six-city fractional type, row 1](https://www.site.uottawa.ca/~sylvia/subtourvertices/vertices_6.txt) and [two seven-city fractional types, rows 1–2](https://www.site.uottawa.ca/~sylvia/subtourvertices/vertices_7.txt). The catalog omits the tour type at these sizes. In lexicographic edge order its first seven-city row gives unit edges \(17,25,36,47\) and half-edges on triangles \(123,456\), in its labels 1–7. This is exactly the primal vector here, without our marked-edge objective or deletion proof.
5. **SOURCE (unit-edge path extension known).** Sylvia Boyd and Paul Elliott-Magwood, “Structure of the Extreme Points of the Subtour Elimination Polytope of the STSP,” RIMS Kôkyûroku Bessatsu B23, 33–47 (2010), [Kyoto full paper](https://www.kurims.kyoto-u.ac.jp/~kenkyubu/bessatsu/open/B23/pdf/B23_002.pdf), §2 Theorem 2.10, crediting Benoit et al.: contraction of the two unit edges at the subdivision vertex preserves extremality in both directions. We need only primal feasibility, proved directly in the note.
6. **SOURCE (independent follow-up on small size).** William Cook, Stefan Hougardy and Moritz Petrich, “Extending Exact Integrality Gap Computations for the Metric TSP,” arXiv:2603.12995, v5 (8 September 2026), [Table 4](https://arxiv.org/html/2603.12995v5). The table has two and three subtour extreme-point types at six and seven (including the tour type); their unforced metric gap calculation is not conditioned on a specified edge or an exchange premise.

## Searches and limit

**SOURCE (search scope).** Public web and arXiv queries used combinations of the following phrases; the list is a record of searches, not evidence for priority:

- `TSP "edge elimination" "2-opt" subtour LP forced edge certificate Hamilton tour`
- `"2-opt" "forced" "subtour" TSP "edge" linear programming eliminate all tours improving edge`
- `traveling salesman problem "edge elimination" "subtour relaxation" "2-opt" minimum counterexample "fractional"`
- `"forced edge" "2-opt" "edge elimination" "minimum" subtour linear programming direct deletion optimal tours`
- `"2-opt" "subtour LP" "seven" "edge" salesman elimination counterexample`
- `"every tour" "2-opt" "forced" "LP" edge removal traveling salesman counterexample prism integer metric`
- `"2-opt" "fractional prism" traveling salesman forced LP minimum counterexample`
- `subtour elimination polytope "seven" "6" "prism" all fractional vertices traveling salesman`
- Title searches for Jonker–Volgenant, Benoit–Boyd, Boyd–Elliott-Magwood, Cook–Hougardy–Petrich, and references from the local-elimination paper.

**INFERENCE.** Published local elimination and the fractional supports are **known**; the published work located is **related**, but the minimum for strict direct deletion combined with a non-strict or strict forced-LP failure was **not found in the sources checked**. This is not a systematic full bibliographic or priority claim. The 1984 full text was not inspected; the accessible primary abstract and the 2024 paper's account delimit what was confirmed.

## SkeinLab pins

- **P1 SOURCE.** [Card 0038, PROOF.md](https://github.com/Gregory-Cross/SkeinLab/blob/4860e4d650c31fb4b6d933124545caed54433b4e/dot-deliveries/2026-12-19-DOT-SKEINLAB-TWO-OPT-LP/PROOF.md), weaker six-city witness, stronger eight-city witness, and definitions.
- **P2 SOURCE.** [Card 0046, REPORT.md](https://github.com/Gregory-Cross/SkeinLab/blob/0776ac029bb87e924bd15dd146a391de71ac4a70/dot-deliveries/2026-12-19-DOT-SKEINLAB-INTEGRAL-FACE/REPORT.md), sufficient integral-attainer hypothesis.
- **P3 SOURCE.** [Card 0055, REPORT.md](https://github.com/Gregory-Cross/SkeinLab/blob/2f703ab4d59058e8d0e100491c858c95982671d4/dot-deliveries/2026-12-19-DOT-SKEINLAB-SIX-CITY-DELETION/REPORT.md), lower bound via the full forced face and the seven-city equality witness. Card 0061 writes a stand-alone proof and separate finite replay, not a modification of the previous branch.

