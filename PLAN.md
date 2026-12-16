# Plan

Citations such as D:2261 mean that line of Loom's [DESIGN.md](https://github.com/Gregory-Cross/LoomLang/blob/main/docs/design/DESIGN.md). Owner decisions are in [DECISIONS.md](DECISIONS.md).

## 1. Goal

The goal is to test SkeinLab's central bet on small, fully checkable cases. Given tables of exact answers about small objects, can a program find structure nobody put in? The structure is either an algebra, an identity, a gadget or a small summary (Track A), or a fit to a richer structure whose disagreements with the problem carry a signal (Track B). Any such result must be reported honestly, with its scope and evidence.

- **Success:** known structure is rediscovered from tables alone, under controls that would catch a fooled pipeline. After that, the same pipeline is pointed at cases whose answer is not in the literature.
- **A useful failure:** the pipeline is sound, passes its controls, and finds nothing new within stated budgets. It is reported as exactly that.
- **Non-goals:** speedup claims, integration with the Loom compiler, Loom syntax, and claims beyond the census without a proof.

## 2. Relation to the Loom design

The prototype emulates these parts of the design. The design text remains the authority on what they mean.

| Design idea | In the prototype |
|---|---|
| The SRE proposes and the kernel checks; an estimate licenses nothing (D:2281, D:2287-2296) | Proposers (fits, searches, float code) are untrusted. Every claim is re-checked by small, separate, exact checkers. |
| Claims with scope and evidence; status (yes, no, unknown, conflict) read when asked (D:711, D:726-753) | An append-only claim store and a status reader (section 5) |
| A census with a record of how it was drawn, and covering facts (D:2302) | Census files record their generator, parameters and hash. A claim is marked "enumerated with coverage" only where the enumeration is provably complete. |
| Kinds are not ranks, and there are no confidence scores (D:784, D:828) | A claim's kind comes from a fixed set, with no scores |
| Out of budget is unknown, never no (D:1602) | Every search has an explicit budget, and hitting it reads unknown |
| A held-out set is a use-once value (D:2367-2368) | A held-out object that allows one look, and logs it (section 6) |
| A report must not present a supplied answer as a finding (D:2342) | The report refuses a "summary" that only stores the answer |
| A rank bound by a checked minor (D:2316) | Minor certificates, re-checked by an independent determinant routine |
| The counting demonstration (D:2261) | Track A |
| The four-city fit and its controls (D:2373-2383) | Track B |

## 3. Track A: gluing algebras

**Objects.** The objects are graphs with k labelled boundary vertices. Gluing two of them takes their disjoint union and identifies boundary vertex i with boundary vertex i, which can give a multigraph. Whether parallel edges merge is set per parameter and recorded on each claim.

**Census.** The census is every such graph up to n vertices, for small n and k. Graphs are taken up to isomorphism that fixes the boundary, checked by brute force over permutations, which is exact at these sizes. The census record holds the generator, n, k, the canonical forms and a hash.

**Parameters.** There are ten, for the design's scaling test:

- proper q-colourings, for q = 2, 3 and 4;
- independent sets;
- all matchings;
- perfect matchings;
- spanning trees;
- acyclic orientations;
- Hamiltonian cycles;
- one random parameter, a fixed pseudo-random value per isomorphism class, as the negative control.

Freedman, Lovász and Schrijver (J. Amer. Math. Soc. 20 (2007) 37-51) relate counts of homomorphisms to the rank of connection matrices. Later work lists matchings, perfect matchings, Hamiltonian cycles and Tutte-polynomial evaluations as having finite connection rank. Exact values used as controls are computed independently here, not copied in.

**Milestones**

- **A0, the skeleton.** Census generation, the claim store, the status reader and the report. One command rebuilds everything deterministically: `python run_all.py`. Standard library only.
- **A1, tables and exact rank.** Build the gluing tables for each parameter and k. Compute exact rank over ℚ, using `fractions`, and over GF(p).
  - Each rank claim carries a nonzero r×r minor, re-checked by a second, independent determinant routine.
  - Finish check: the ranks for q-colourings at k = 1 to 4 match values computed independently.
- **A2, algebra and refutation.**
  - A basis of representative pieces gives each piece a vector, and the vectors must predict every held-out gluing exactly.
  - A refutation pair shows that storing only the count is not enough: two pieces with equal counts whose glued counts differ.
- **A3, identity search.** Search for short linear identities among local edits: delete an edge, contract it, or add a non-edge.
  - Finish check: the addition–contraction identity for colourings, P(G) = P(G + e) + P(G / e), is found without being coded in.
  - Control: a planted false identity passes on the discovery census and is refused on the held-out census.
  - Found identities are conjectures, scoped to their census.
- **A4, a TSP-adjacent control.** Cygan, Kratsch and Nederlof ("Fast Hamiltonicity checking via bases of perfect matchings", STOC 2013; J. ACM 2018) show that the matchings connectivity matrix H_t has rank exactly 2^(t/2−1) over GF(2). That rank is what makes their (2+√2)^pw algorithm fast.
  - Finish check: build H_t from its definition for t = 4, 6, 8 and 10, rediscover those ranks with minor certificates, and recover a basis.
- **A5, scaling.** Run all ten parameters and record table sizes, budgets, rank against k, and how many give an "interpretable algebra".
  - "Interpretable algebra" is defined up front: the rank stays bounded across the values of k tested, and the basis vectors predict held-out gluings exactly.
  - The random control must not qualify.
- **A6, open targets.** Parameters whose gluing algebra is not in the literature, such as counts on signed graphs, hypergraph colourings, or homomorphisms into small digraphs. Each starts with a literature check.

## 4. Track B: fits that reveal

**Census.** Small TSP instances with exact optima, n = 5 to 10. The optima come from a Held–Karp dynamic program, cross-checked by brute force for n ≤ 8. The families are:

- random metric and non-metric instances;
- points on a circle or curve, with perturbation;
- clustered points;
- the design's four-city family, with its penalty λ.

**Fits.** A fit maps an instance into a structured target: a low-dimensional Euclidean embedding, a tree metric, a cyclic order, or a piecewise-linear curve. Fitting code may use floating point. Each fit is then rounded to rational coordinates, and its distortion against the instance is computed exactly. Claims are about the rational fit only.

**Signals.** A signal is something read off a fit that might predict something about the exact optimum. Examples:

- edges whose residual against the fit is large;
- the fit's own optimal tour;
- where the optimum switches as one weight moves, found exactly because the optimum is piecewise linear in a single weight.

**Milestones**

- **B0, the census and an exact solver.**
  - Held–Karp is cross-checked against brute force on every instance with n ≤ 8.
  - The four-city family reproduces the design's figures exactly: tour costs 14 + λ, 16 and 18 + λ; the tie at λ = 2; cost 17 under a one-tour budget at λ = 3; and the moved-penalty control giving 17, 19 and 18.
- **B1, fits with exact distortion.**
  - Every fit is a claim of kind "computed": this rational fit has this exact distortion on this instance.
  - Control: an isometry of an embedding changes no claim. A signal that depends on raw coordinates is refused, as in the design's quarter-turn control.
- **B2, signal search on the discovery census.** Each candidate signal is a defined statistic, measured exactly as counts on the discovery split.
- **B3, one held-out look.**
  - Surviving signals are frozen and written as claims before the look.
  - The held-out census is looked at once, through the protocol.
  - The report gives exact counts on both splits, together with the controls: moving the penalty, random relabelling and isometries.
- **B4, a write-up.** It states what was observed, on which instances, and what supports it. Nothing about TSP in general is claimed without a proof.

## 5. Claims and the status reader

The claim store is `results/claims.jsonl`, and it is append-only. A record's id is the hash of its canonical JSON. Each record has these fields:

- `statement`, structured, plus a readable form;
- `scope`, a census id or an instance id;
- `kind`, one of `computed`, `enumerated-with-coverage`, `conjecture`, `observation`, `estimate` or `proof` (a hand proof, added in A6-R2: as of the run that wrote it, it gives yes only while every object it binds matches what a named independent review read, and unknown otherwise; it records the SHA-256 of the review file, of the proof file, of the exact source of the definitions it is about and of everything in the code they use, and of those definitions' values on a finite probe, which the claim names; A6-R3);
- `evidence`: the code version, the command, the input and output hashes, and the checker used;
- `assumptions`, by name;
- `rests_on`, the ids of the claims it depends on.

The status reader follows the design's order:

1. Any assumption that reads no means the claim gives nothing.
2. Otherwise, any conflict means the claim gives nothing, and the conflict is reported.
3. Otherwise, any unknown means the claim reads unknown, naming what is missing.
4. Otherwise, the claim reads yes or no.

A budget stop reads unknown. A conflict blocks every claim that rests on it.

The report is generated only from the store. It refuses to call a stored-answer summary a finding, and it refuses to widen a claim's scope.

## 6. The held-out protocol

Each census split is wrapped in an object created from its hash. The object allows one `look(frozen_queries)` call, and appends a log line when that happens. A second call raises an error. A new split is a new object, and it is recorded. Python cannot enforce use-once the way Loom's checker would, so the object and its log stand in, and the report prints the look log.

Queries are frozen before the look by writing them into the store as claims. A query added after the look is a new discovery and needs a fresh split.

The look log is per run. Each run of `run_all.py` starts a fresh log and repeats its looks deterministically, and `clean()` prints the hash of the log it replaces. So "one look" means one look per run, on frozen queries.

A check on held-out pieces that already sit inside a certified table is not independent evidence. It passes exactly when the discovery block already reaches the full table's rank, which the store already knew (review of A2, 2026-12-15). A genuine held-out set is therefore generated inside the look, from new pieces outside every certified table, so no value on it exists before the look.

## 7. Layout

    run_all.py                 one command: census → tables → claims → REPORT.md
    skeinlab/
      census.py  graphs.py  canon.py      objects, gluing, isomorphism
      params.py                            the ten parameters, exact
      linalg.py  linalg_check.py           rank, basis, minors; independent re-check
      claims.py  status.py  report.py      store, status reading, report
      holdout.py                           the one-look protocol
      identities.py                        Track A identity search
      tsp.py  fits.py  signals.py          Track B
    tests/                                 unit tests and the controls of sections 3-4
    results/                               generated output, committed at each milestone
    handoffs/                              one short note per milestone

The code is Python 3 with the standard library only. Floating point appears only inside `fits.py`, and no claim reads a float. A test enforces both rules.

## 8. How the work is done

The owner chose a weight between "light" and "minimal" (DECISIONS.md, 2026-12-15).

- **Cards.** Each milestone gets a short card: its goal, its input (a Git commit), its finish check, and when to stop. The writer builds the milestone with its tests and controls, and ends with a one-page note in `handoffs/`.
- **Coordinator spot-check.** There is no routine code review. The coordinator spot-checks each milestone: run the one command, read the finish-check output, and recompute one or two values independently.
- **Independent review.** It happens only for the exact checkers (once, before Track A results are written up) and for anything about to be called a finding, or new.
- **Pace.** At most two agent lanes run at once.

## 9. Risks

| Risk | Mitigation |
|---|---|
| The census is too small to show anything, especially in Track B. | Grow n within budget, and report "unknown at this budget" honestly. |
| A rediscovery is presented as a discovery. | Do a literature check before anything is called new. A6 starts with one. |
| Track B signals overfit. | Freeze the queries, allow one held-out look, and run the design's controls. |
| Floating point leaks into a claim. | Only `fits.py` imports float code, and a test enforces it. |
| The scope creeps toward a full SRE. | Fix each milestone's finish check in advance. |
