# References and search record

## Published literature

**J1 (SOURCE; KNOWN).** Roy Jonker and Ton Volgenant, “Nonoptimal Edges for the Symmetric Traveling Salesman Problem,” *Operations Research* 32(4), 837–846 (1984), [publisher abstract](https://pubsonline.informs.org/doi/10.1287/opre.32.4.837), accessed 2026-12-19. “The simple identification rules are based on the fact that a solution can be optimal only if it is 2-optimal.” The abstract promises preserving at least one optimum for its rules as a group; the strict form in this note independently proves that **no** optimum uses the mark. Only publicly accessible abstract and bibliography used for J1.

**J2 (SOURCE; KNOWN).** William Cook, Keld Helsgaun, Stefan Hougardy and Rasmus T. Schroeder, “Local elimination in the traveling salesman problem,” *Mathematical Programming Computation* 16, 599–628 (2024), [published text](https://link.springer.com/article/10.1007/s12532-024-00262-y), accessed 2026-12-19. Introduction, paragraph starting “For property (2)”: “This condition on the edge lengths implies that any tour containing both e and f can be improved by deleting e and f” (then reconnecting, as the sentence continues). The immediately preceding paragraph gives the third-city coverage condition; §1.1 defines an edge-witness family by exhaustive coverage. This is a genuine positive result for locality with strict inequalities and extra data.

**J3 (SOURCE; KNOWN).** Stefan Hougardy and Rasmus T. Schroeder, “Edge Elimination in TSP Instances,” WG 2014, LNCS 8747, 275–286, [public author preprint](https://arxiv.org/pdf/1402.7301), accessed 2026-12-19. §2 Eq. (1) and Lemma 1, PDF p. 3: “Any two edges in an optimum TSP tour are compatible.” §3's theorem extends to covered 3-opt exchanges, not a conclusion from fitted scores without a reconnection argument.

**J4 (SOURCE; RELATED).** Xianghui Zhong, “Probabilistic Analysis of Edge Elimination for Euclidean TSP,” [arXiv:1809.10469v7, abstract and §1](https://arxiv.org/pdf/1809.10469v7), accessed 2026-12-19. The abstract says that after the nonrecursive part of Jonker–Volgenant “the expected number of remaining edges is Θ(n²).” The statement is about the specific method on independent points in the unit square with upper/lower bounded densities; it is not the same-view or worst-case no-deletion result here.

**J5 (SOURCE; RELATED).** Martin Grötschel and Olaf Holland, “Solution of large-scale symmetric travelling salesman problems,” *Mathematical Programming* 51, 141–202 (1991), [public author copy](https://www.zib.de/userpage/groetschel/pubnew/paper/groetschelholland1991.pdf#page=4), accessed 2026-12-19. §2 Eq. (2.1): “The affine hull of [the tour polytope] is defined by the linearly independent equations” followed by $x(\delta(v))=2$. Bracket substitutes the source's notation. This yields objective invariance under degree potentials, not the obstruction for a strict subset of visible costs.

## Named public SkeinLab evidence

**SOURCE.** Exact blob paths, bytes and SHA-256 are in [SOURCE_BINDINGS.json](SOURCE_BINDINGS.json). Paths refer only to publicly pinned branches/files, read 2026-12-19. The source includes the 0054 CASE/CERTIFICATE and 0060 EVIDENCE, the original base 0030 lock as present at 0036, and the minimized base multi-03 0036 exact output and report. No fit or check is taken from an unversioned branch head.

## Focused search

**SOURCE.** Queries run 2026-12-19 used mathematical terms: “traveling salesman edge elimination local criteria 2 opt Hougardy Schroeder potential”; “exact TSP edge elimination Cook Helsgaun local compatibility”; “traveling salesman local distance data impossibility edge elimination incident edges vertex potentials”; “traveling salesman polytope same vector costs all tours vertex potentials affine hull”; “TSP exact edge elimination local information impossibility optimal tour distance matrix endpoint cost”; “Hamiltonian tour indistinguishable edge elimination traveling salesman local observation costs”; “travelling salesman problem fixed partial costs completion optimal tour induced edges robust elimination”; and “two stars traveling salesman edge elimination potential impossibility.” Followed cited papers and read the clauses listed above. Search snippets alone were not used as evidence.

**INFERENCE (NOT FOUND, limited search).** Found robust constructive local certificates and a method-specific probabilistic limit, not the arbitrary-mask hidden-pattern equivalence or the exact same-size, same-two-star positive-metric pairs. This is an independently derived statement here, not a first-publication claim.

