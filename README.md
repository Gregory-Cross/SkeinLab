# SkeinLab prototype

SkeinLab is the long-term research aim of [Loom](https://github.com/Gregory-Cross/LoomLang), an unfinished research language. Loom's design describes it as "the lab, a client of the SRE. It seeks mathematical signals and connections for hard problems. A fit can have value in its own right."

This repository is a small, standalone prototype of that idea. It does not use the Loom compiler. It tests one question on small, fully checkable cases: given tables of exact answers about small objects, can a program find structure nobody put in, and report it honestly, with its scope and evidence?

**Status: started 2026-12-15. Nothing is built yet.** See [PLAN.md](PLAN.md).

## Two tracks

- **Track A: gluing algebras.** Small graphs with marked boundary vertices are glued in pairs. For each gluing the program tabulates a count, such as proper colourings, matchings or Hamiltonian cycles. It then finds each table's exact rank, a basis, and identities, all with checkable certificates. First it must rediscover known results from the tables alone; only then is it pointed at cases whose algebra is not in the literature. This is Loom's proposed "counting demonstration".
- **Track B: fits that reveal.** Small travelling-salesman instances are solved exactly and fitted to richer structures: embeddings, tree metrics and curves. The program then looks for signals in where a fit and the problem disagree. A fit need not be cheaper, or even exact, to be worth finding.

## Ground rules

- **Proposers are untrusted, and checkers are small and exact.** Searches, fits and floating-point code only propose. Every claim is re-checked with exact integer or rational arithmetic.
- **Every result is a claim.** A claim records its statement, its scope (the census it was found on), its kind and its evidence. Its status is *yes*, *no*, *unknown* or *conflict*, worked out when asked. Running out of budget gives *unknown*, never *no*.
- **No claim reaches beyond its census without a proof.** An identity found on small graphs is reported as a conjecture.
- **Held-out data gets one look.** Candidate signals are frozen before the held-out set is examined, and the look is logged.
- **Rerunnable.** One command rebuilds every result from scratch.

## License

MIT. See [LICENSE](LICENSE).
