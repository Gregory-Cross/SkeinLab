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
| The SRE proposes and the kernel checks; an estimate licenses nothing (D:2281, D:2287-2296) | Proposers (fits, searches) are untrusted. Every claim is re-checked by small, separate, exact checkers. |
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

Track B asks what a view of a hard problem reveals when it is scored against exact answers. A view is any map from an instance to a structured object whose relation to the instance can be checked exactly. Examples are a relaxation with its bound, a tour, a fit to a geometric or tree structure, and a summary. The travelling salesman problem (TSP) is the first test bed. The machinery is written for finite choice problems with additive costs, so that it can be reused on other problems. The owner accepted the order B1 to B5 on 2026-12-16, and the same day added a second test bed after B3 (DECISIONS.md).

**Words.**
- An **instance** is a number n and an integer matrix c on the cities V = {0, ..., n−1}, with c(v, v) = 0.
  - It is **symmetric** if c(u, v) = c(v, u) for all u and v.
  - It is **metric** if it is symmetric and c(u, w) ≤ c(u, v) + c(v, w) for all u, v and w.
  - Coordinates and other generator data are provenance only. Every claim is about the matrix.
- A **tour** visits every city once and returns to its start. **OPT** is the least cost of a tour.
- A **lower bound** is a rational number L ≤ OPT that comes with a **certificate**: a finite object that a small exact checker accepts, together with a lemma saying that acceptance implies L ≤ OPT.
- An **upper bound** U is the cost of a tour, checked on the matrix.
- The **gap** is U − ⌈L⌉. When the costs are integers, a gap of 0 proves that the tour is optimal.
- **Edge labels.** For an edge e, a_e is the least cost of a tour that uses e, and b_e is the least cost of a tour that avoids it.
  - Adding x to c(e) alone changes the optimum to min(a_e + x, b_e).
  - So among optimal tours, e is **required** if a_e < b_e, **optional** if a_e = b_e, and **excluded** if a_e > b_e.
  - The **breakpoint** b_e − a_e is the change to c(e) at which this status changes.
- A **signal** is a statistic read off a view that might predict an exact answer, such as an edge's status.

**Ground rules, from B1 on.**
- **Every claim is checked on the original problem.** The tour checker and every bound checker read the original matrix, never a fit or a rounded copy (CRI-022, CRI-050).
- **Test cases stay hidden.** Each milestone that scores a prediction gets its own held-out split, generated inside the look (section 6). A changed question needs a fresh split. Relabelled or rotated copies of an instance are controls, never independent cases (CRI-003, CRI-035).
- **Each view has a question sheet** (D:2321). It lists the questions: the route, the cost, a bound, the set of optimal tours, an edge's status, and the next move. For each one it says whether the answer is exact, within a width, one-sided or not given, and it gives the claim and its cost (CRI-014, CRI-070).
- **The whole method is priced.** Work counters cover building a view, keeping it current, recovering a tour and checking it, both cold and repeated (D:2342; CRI-012, CRI-019). Wall time is recorded as an observation only.
- **Running out of budget leaves a question open.** U and L stay claimed, and optimality reads unknown, naming the stop (D:1602; CRI-002, CRI-030).

**Census.** `handoffs/B1-DESIGN.md` section 3 gives the detail.
- **Families:**
  - Euclidean points, with distances rounded up (metric);
  - points near a circle;
  - clustered points;
  - uniform symmetric weights (not metric);
  - weights in [a, 2a] (metric);
  - weights in {1, 2} (metric, with many ties);
  - small-range weights (many ties);
  - asymmetric weights.
- **Controls:**
  - the four-city family of D:2373-2383;
  - a family that is hard for the LP: two triangles joined by paths. Its six-city member has a ratio of OPT to the subtour-LP bound of 10/9, the published maximum for six cities (Benoit and Boyd 2008). At 9, 12 and 15 cities the family also reaches the published maximum (Cook, Hougardy and Petrich 2026, Table 4);
  - relabelled copies of instances.
- **Tiers:**
  - T1, n = 4 to 10, solved by brute force and by a dynamic program;
  - T2, n = 11 to 14, solved by the dynamic program, with a checked certificate;
  - T3, n = 20 to 60, with no exact optimum. Here the gap is the score.
- **Generation.** A census is generated from a hash rule and recorded with its generator, parameters and hash. Held-out splits are generated only inside their look.

**Claims added by Track B.** They use the same store and status reader as Track A (section 5).
- `computed`:
  - an instance's properties;
  - a tour and its cost;
  - a lower bound, with its certificate and checker;
  - OPT;
  - an LP value, with primal and dual certificates;
  - a_e and b_e;
  - a fit (an exact integer matrix from an integer fixed-point proposer) and its exact distortion;
  - a signal's value on an instance.
- `enumerated-with-coverage`: OPT and the set of all optimal tours, found by enumeration, with the count check (n−1)!/2.
- `observation`: exact counts on a named census, for example how many instances a bound closes the gap on.
- `conjecture`: a prediction frozen before a look, or a discovered rule.
- `estimate` is not used for fits: every fit is made by an integer fixed-point proposer and is exact, so fit claims are `computed` (decision D1, card B2-design). An estimate licenses nothing.

OPT gets several pieces of evidence for one statement: the dynamic program, brute force, and a tight LP bound. If they disagree, the status reader reports a conflict.

**Milestones.** Each milestone ends with a short write-up of what was observed, on which instances, and what supports it. Nothing about TSP in general is claimed without a proof.

- **B1, exact answers and proved limits.** For every instance: the exact optimum and the exact labels, and beside them the best checked tour, the best certified lower bound and the gap between them (CRI-191).
  - **Build:**
    - the census of the three tiers, and the held-out spec;
    - **exact solvers:** brute force (T1), and the Held–Karp dynamic program with a potential certificate (T1, T2);
    - **exact labels:** every optimal tour (T1), and a_e and b_e for every edge (n ≤ 12);
    - **lower bounds,** each with a certificate checked in exact arithmetic:
      - the two-neighbour bound;
      - the degree LP;
      - the Held–Karp 1-tree bound with integer potentials;
      - the subtour LP, solved exactly in rationals with minimum-cut separation (n ≤ 20);
      - for asymmetric instances, the assignment bound and the asymmetric subtour LP;
    - **tours** from simple constructors and 2-opt, as untrusted proposers;
    - **the gap record:** for every instance and every pair of methods, it holds U, L, the gap, OPT where known and the work spent. For T3 it also holds a trace of how U and L improved.
  - **Claims:** `computed` and `enumerated-with-coverage` as above, plus observations of gap counts for each family and size.
  - **Finish check:**
    - every T1 and T2 instance has OPT, and the store has no conflict. OPT has at least two agreeing pieces at T1 and wherever the subtour LP closes the gap (⌈LP⌉ = OPT). Elsewhere at T2 it has one, the dynamic program; the report lists those instances, and B3's proof trees give their second, independent piece (card B1-R1, finding B1-I1);
    - every bound certificate is accepted by its checker, and every exact LP value has primal and dual certificates;
    - the four-city figures hold:
      - tour costs 14 + λ, 16 and 18 + λ;
      - the tie at λ = 2;
      - cost 17 under a one-tour budget at λ = 3, against OPT 16;
      - the moved penalty giving 17, 19 and 18;
    - the six-city control has OPT 10 and subtour-LP value 9;
    - every T3 record whose gap is not 0 leaves optimality unknown, with its stop named (a gap of 0 proves the tour optimal by lemma L3a, at any tier).
  - **Controls:**
    - mutated certificates are refused: a raised entry in a dynamic-program certificate, a negative multiplier, and a "cut" that contains every city;
    - relabelling changes no claim;
    - no metric instance has an OPT/LP ratio above the published maximum for its n;
    - at n ≤ 5, the subtour LP equals OPT.
  - **Held-out look:** one look tests the frozen pipeline on fresh instances.
  - **Not claimed:** anything about TSP beyond the census, or any speed.
- **B2, several views at once, scored against known optima.** Fit each instance with several views, read signals off them, and score the signals against B1's exact labels.
  - **Build:**
    - **views:** B1's relaxations and their optimal solutions. Also fits to a low-dimensional Euclidean embedding, a tree metric, a cyclic order and a piecewise-linear curve. Each fit is made by an integer fixed-point proposer, with no floating point, and its distortion is computed exactly (D:2293; decision D1, card B2-design).
    - a question sheet for each view;
    - **signals,** each a defined statistic, scored against the labels: edge status, breakpoints, OPT and the optimal tours. Examples: edges whose residual against a fit is large, the fit's own optimal tour, and an LP's reduced costs;
    - **where a signal stops working** (CRI-170, CRI-192). Nudge one cost of an instance in integer steps. B1's lemma gives the true breakpoint b_e − a_e exactly. The record shows where the signal's prediction changes and where the truth changes.
    - **the smallest example that defeats each guess** (CRI-020, CRI-363). Each example is shrunk while the failure persists and the instance stays in its family.
    - **joint views:** pairs of instances that one view treats alike and another separates, found with the kernel comparison of D:2364 (CRI-041, CRI-183).
  - **Claims:**
    - `computed`: fits, distortions and signal values;
    - `observation`: exact counts on the discovery split;
    - `conjecture`: signals frozen before the look; then the counts on the held-out split.
  - **Finish check:**
    - on the discovery split, each signal's exact counts against each label, for each family and size;
    - at least one frozen signal looked at once on a fresh split, with both splits reported;
    - the smallest failing example of every frozen guess.
  - **Controls:**
    - the moved penalty, and the quarter-turn of D:2383: an isometry of an embedding changes no claim, and a signal that reads raw coordinates is refused;
    - random relabelling;
    - a signal copied twice, to stand for a shared source (D:2371);
    - a random signal;
    - a planted rule that holds on the discovery split and fails on the held-out split.
  - **Stretch, finding questions nobody supplied** (D:2357; CRI-014, CRI-020, CRI-065). From the separating pairs, propose the statistic that tells them apart as a new question, and test it like any other signal. The separating-pair machinery above is B2's core; only this step is a stretch, and it is promoted if B2 finds promising pairs (owner, 2026-12-16).
  - **Not claimed:** that any signal helps a solver, without a workload and a cost comparison (D:2342, D:2358).
- **B3, build up versus rule out.** Compare constructing tours with ruling choices out, and find what every optimal tour shares (CRI-078, CRI-095, CRI-361).
  - **Build:**
    - **elimination certificates.** Take any certified dual, and let r_e be edge e's reduced cost.
      - Every tour that uses e costs at least L + max(0, r_e).
      - Every tour that avoids e costs at least L + max(0, −r_e).
      - Against a checked tour, this fixes edges out or in (`handoffs/B1-LEMMAS.md`, lemma L3c). The tie rule is stated with each fixing.
    - **branch-and-bound proof trees.** Each leaf carries a checked bound of at least U, or holds the incumbent. The tree is checked to cover every tour (D:2398). This gives a second certificate of optimality, independent of the dynamic program.
    - **what every optimum shares** (CRI-370):
      - required, optional and excluded edges;
      - for each city, the positions it can take in an optimal tour under a fixed start and direction, and which positions can occur together.
    - **a search for conditions that rule an edge out.** Each condition is kept with its proof obligation, and each failed rule with the smallest example that breaks it (CRI-095, CRI-361).
  - **Claims:**
    - `computed`: eliminations and proof trees;
    - `enumerated-with-coverage`: what all optimal tours share;
    - `conjecture`: discovered elimination rules, frozen and looked at once.
  - **Finish check:**
    - every elimination agrees with B1's labels: under the stated tie rule it never removes a required or optional edge;
    - every proof tree checks, and agrees with B1's OPT;
    - a table shows how much each bound eliminates, for each family.
  - **Controls:**
    - a planted wrong elimination is refused by the checker;
    - a proof tree with one leaf removed fails the coverage check;
    - three tied sets of optimal tours that meet in pairs but share no tour (Logi's control).
  - **Not claimed:** that a discovered rule holds beyond its census, without a proof.
- **Second test bed, after B3** (owner, 2026-12-16). One short card replays B1 to B3 on a second finite choice problem, vertex cover or set cover, before B4 and B5 are built, so that they are not fitted to TSP only.
- **B4, several candidates that bound each other.** Run several methods on one instance, sharing checked prices, and switch between them by the gap (CRI-025, CRI-174, CRI-191).
  - **Build:**
    - **candidates:** the tour methods and bound methods of B1 to B3, each with a work counter;
    - **a shared record** holding the best checked U and the best certified L for the same instance. A candidate may prune only with a checked price (CRI-191).
    - **switching rules** driven by the gap and its rate of change. Unfinished work is handed over as the residual itself, checked to be disjoint from the settled part and, with it, to cover the job (D:2433; CRI-025).
    - **baselines** under the same total budget: the best single method, fixed alternation, and restarts.
  - **Claims:**
    - `computed`: the final U, L and gap of each run, with its work;
    - `observation`: comparisons on the census;
    - `conjecture`: that a switching rule helps on a family, looked at once on fresh T3 instances.
  - **Finish check:**
    - on T3, every run ends with a checked U, a certified L and its work;
    - each switching rule is compared with every baseline under equal budgets;
    - every switch has its residual handover checked.
  - **Controls:**
    - a candidate that reports a price without a valid tour or certificate is refused, and the shared record is unchanged;
    - a duplicated candidate;
    - reversing the order of candidates, and keeping every candidate (D:2371, D:2380).
  - **Not claimed:** any speedup outside the census and its workload.
- **B5, a control layer.** Control the lab with written rules and recorded settings. Use it to test the lab itself, and to ask which missing fact would help most.
  - **Build:**
    - **a controller of written rules:** what to measure, when to switch, what to pass on and how to break ties. Its inner settings are recorded with every run: weights, thresholds, the tie rule, and which measurement to buy next. There is no machine learning. The cost of switching is counted and compared with never switching (CRI-025, CRI-165, CRI-175).
    - **experiments on the lab** (CRI-164, CRI-166, CRI-168). Hold the solver still and change one setting at a time, then two together: neither, each alone, and both. The instance mix stays frozen.
    - **which missing fact would help most** (D:2357; CRI-180, CRI-196). Rank unknown claims by how many open decisions each would settle and by what it costs to get. Test the ranking against buying facts in a fixed order.
  - **Claims:**
    - `observation`: the effects of settings, with their work;
    - `conjecture`: that a rule or a ranking helps, looked at once on fresh instances.
  - **Finish check:**
    - each setting's effect is reported with its work, including wasted work;
    - the ranking of missing facts is compared with a fixed order on a fresh split.
  - **Controls:**
    - a placebo setting that changes nothing must show no effect;
    - an apparent improvement is retested on instances matched for difficulty by B1's gaps, to rule out easier examples.
  - **Not claimed:** that a rule found here transfers to another problem, without a test there.

**Parked ideas.** Logi's lab-ideas review (2026-12-16; `LAB-IDEAS.md` and `DETAIL.md` in its package) lists ideas that no milestone above builds. They keep their CRI pointers:

| Idea | CRI | Nearest milestone |
|---|---|---|
| Study the distance between checking a tour, finding a better one and proving none is better; repeat on other problems | CRI-155, CRI-227 | B1 prices the three on TSP; the study across problems is parked |
| Let another solver mark answers without showing its moves; separate seeing the winning cost from seeing the winning route | CRI-251 | B2 |
| Two kinds of credit: whether a move made the problem easier, or a later test spotted the opportunity | CRI-026, CRI-366 | B5 |
| Compare starting places, and ways of dividing the outward and return journeys | CRI-097 | B4 |
| Let a search ask for a new model when the current view hides a distinction | CRI-229, CRI-360 | B2 stretch |
| Keep alternatives that fail differently | CRI-066, CRI-077 | B4 |
| Ask which rules a result really needs: drop symmetry or the triangle inequality, and seek where the result breaks | CRI-333, CRI-362 | The census holds the families for it; no milestone tests it yet |
| Recover old ideas: keep the question beside the mistake that obscured it | CRI-095, CRI-097, CRI-207 | A way of working, not a milestone |

## 5. Claims and the status reader

The claim store is `results/claims.jsonl` (Track A) and `results/claims/<stage>.jsonl` for each later stage, read in stage order as one append-only store (decision D4, card S1). A Track B stage's code version is the SHA-256 of the static import closure of its own modules, so an edit elsewhere leaves its claims unchanged. The closure walker refuses every import or lookup by name it cannot resolve statically, and any module for which Python might load another file than the one it hashes (`util.module_closure`, cards S1-R1 and S1-R2); a Track B stage is reused only when its recorded version is the current one; and a run replaces `results/` only when every stage has completed, working meanwhile in its own copy `results.staging-<run id>/` while it holds the lock `results.lock`, so that two runs cannot mix (cards S1-R2, S1-R3). The bytes the walker hashes are the bytes the process runs: the package's own loader reads each module file once and compiles those same bytes (card S1-R3). Every file a stage reads passes through one reading function, and the files it read outside the output folder are recorded with their SHA-256 and checked again before the stage is reused (card S1-R3). Each Track B stage runs in an interpreter of its own (`skeinlab/stagerun.py`), which refuses to run if it was started in any other way or has loaded project code outside the closure, so the closure's version covers all the project code that ran; every version also names the interpreter: its version string with its build, the platform, its flags and the SHA-256 of its standard library's `.py` files, while the folder it lies in is recorded and not matched (card D8-2). A read made while a module is being imported is an input of every stage, and so is a file found missing (card S1-R4). A record's id is the hash of its canonical JSON.

What these checks guard against (card S1-R3, Claude A's framing). The checks guard against accidental drift between the evidence and the code and data it describes: a file edited or saved while a run is going, two runs on the same output folder, a stale cache, a module shadowed on the search path, a data file changed after a stage read it. They do not guard against a hostile local author, who could as easily edit the checkers themselves; reading the checkers' source in review covers that. A review finding is judged against this model: inside it, it is fixed; outside it, the handoff says so and why.

Each record has these fields:

- `statement`, structured, plus a readable form;
- `scope`, a census id or an instance id;
- `kind`, one of `computed`, `enumerated-with-coverage`, `conjecture`, `observation`, `estimate` or `proof` (a hand proof, added in A6-R2: as of the run that wrote it, it gives yes only while every object it binds matches what a named independent review read, and unknown otherwise; it records the SHA-256 of the review file, of the proof file, of the exact source of the definitions it is about and of everything in the code they reach by name (the source walk refuses what it cannot follow, cards S1-R1 and S1-R2), and of those definitions' values on a finite probe, which the claim names; the probe hands the definitions only values of standard sorts (numbers, strings, fractions, plain named tuples, and tuples, lists, sets and dictionaries of them), so no method reaches them through an argument, and the source binding binds each name the code reads to the body it denotes, so swapping two helpers changes it; A6-R3, S1-R2, S1-R3; card S1-R4: it also binds the code version of the stage that writes it and the SHA-256 of the files that stage has read so far, which must match what its review read as recorded in `reviews/gate.json`, an entry there counting only while the review file it names has the SHA-256 given; the source binding stays as a finer check, and gate.json is data, not code, because a code version cannot name itself; card S1-R5: the stored reading is history, as of the run that wrote it, and the claim keeps its read record (the files read, the gate file observed, its review file and its proof files), which reuse requires complete; `python run_all.py --check` is the live reading, which checks again at read time the stage's code version, every file of that record and the claim's entry in `reviews/gate.json`, and reads unknown a proof that would not be written yes now, with every statement resting on it; computed claims are read as stored, a live check of them being a PROPOSED extension for the owner; card S1-R6: the live reading first verifies the whole tree, every stage named in order and every stored line accounted for, refuses a tree that is incomplete or cannot be read, and reads its report from the same verified record set; a read is told from the gate's own reads by who made it, not by where the file lies, so a data file under `reviews/` is an input bound by the key, and evidence that cannot be read now gives an explained unknown; card S1-R7: a class body's read of a name it binds is judged by the import it may denote, and a live report is refused wherever a link or junction in the tree or the repository leads; card S1-R8: a comprehension binds only the names its targets store (card S1-R9: by the target grammar, so the decision does not depend on what nested scopes call their variables; card S1-R10: the compiled code's own module reads decide where a name denotes the import; card S1-R11: only the exact command-line entry and housekeeping bodies are exempt, and the instructions are an allow-list; card S1-R12: a housekeeping function has no decorator, is named only as a direct callee and bound once, and __name__ is never bound; card S1-R13: reflective attributes are refused by family in every spelling, in the walks and on the compiled code, and positional class patterns are refused), and the report is refused when a listing fails or the walk reaches its bound);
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

Each run also writes `results/UNKNOWNS.json.gz` from the store: every open statement (one that reads unknown or conflict), with what it misses or the stop that left it open (card B1-build, O5). A statement that reads no is settled and is only counted there. B5 ranks the open ones; until then they are only listed.

## 6. The held-out protocol

Each census split is wrapped in an object created from its hash. The object allows one `look(frozen_queries)` call, and appends a log line when that happens. A second call raises an error. A new split is a new object, and it is recorded. Python cannot enforce use-once the way Loom's checker would, so the object and its log stand in, and the report prints the look log.

Queries are frozen before the look by writing them into the store as claims. A query added after the look is a new discovery and needs a fresh split.

The look log is per run. Each run of `run_all.py` starts a fresh log and repeats its looks deterministically, and `clean()` prints the hash of the log it replaces. So "one look" means one look per run, on frozen queries: a split is named by the hash of its specification (a split made inside the look) or of its items (a census split), not of the question, so a later run looks again at the same items.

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
      tsp.py                               A4's matchings matrix
      tspinst.py  tspexact.py  lp.py       Track B: instances, exact solvers, exact LP
      tspbounds.py  tspcheck.py            Track B: proposers; checkers (import no proposer)
      trackb.py                            Track B: the B1 pipeline
      fits.py  signals.py                  Track B from B2 (planned)
    tests/                                 unit tests and the controls of sections 3-4
    results/                               generated output, committed at each milestone; the claim store
                                           is claims.jsonl (Track A) and claims/<stage>.jsonl (section 5)
    handoffs/                              one short note per milestone

The code is Python 3 with the standard library only. No module uses floating point, fits included (they are integer fixed-point, decision D1), and no claim reads a float. A static test (`tests/test_float_guard.py`) refuses, by tokens, float literals, the names `float` and `complex`, true division, a power without a modulus whose exponent begins with a minus sign, `~` or `Fraction` (in `**`, `**=` or `pow`), `json.loads` or `json.load` outside `util`, and importing math, cmath or statistics in any import form; it looks only at how an exponent begins, and cannot see every way a float can arise. At run time `check_no_floats` refuses a float in every claim, and `loads_strict` refuses one in every data file read.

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
| Floating point leaks into a claim. | No module uses float code, fits included (decision D1). A static test refuses the common forms, and every claim and data file is checked for floats at run time. |
| The scope creeps toward a full SRE. | Fix each milestone's finish check in advance. |
