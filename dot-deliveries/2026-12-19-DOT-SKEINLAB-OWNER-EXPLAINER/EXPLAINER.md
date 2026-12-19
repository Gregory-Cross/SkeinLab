# SkeinLab: what it is trying to find

**SOURCE** ([project plan][plan], [README][readme]). SkeinLab is a small research lab, not a bid to make the fastest travelling-salesman solver. It asks whether a program can look at exact answers to small problems and find a useful mathematical connection that nobody told it to look for. A good result could be a proof, a small example that breaks a widely tempting idea, or a clearer account of what information a method needs. The project is a standalone prototype of a longer-term Loom idea. It does not run on the Loom compiler.

**SOURCE** ([README][readme]). **Track A asks what has to cross a boundary.** Cut a graph into two pieces that share a few marked vertices. To form one round trip, one piece may need to tell the other which boundary ends it connects, not every road it used inside. That summary is a *boundary state*. You can make a table of which left-hand and right-hand states join correctly. Its *rank* counts how many independent response patterns the table needs. For six ends, 15 possible pairings give just four independent patterns in the standard parity table. That published result was a control for the lab, not a new claim.

**SOURCE** ([plan][plan]; [0025][0025], [0033][0033]). **Track B asks what can be ruled out.** For an original map of costs, can you prove a road is absent from *every* cheapest round trip? A fit can picture the map as a tree, a geometric shape, a structured matrix, or something else. Ask what the fit exposes, including where it gets the map wrong. Measure whether those clues point to edges or proofs the usual methods miss. **The two tracks meet** when a cut gives a finite list of ways the far side can connect: if every relevant connection admits a cheaper replacement that avoids a road, the cut can help prove exclusion.

**INFERENCE.** Read the evidence labels literally. **SOURCE** means the named report or repository says it; **INFERENCE** is a deduction or interpretation; **PROPOSED** is a next step, not a decision or a finding. A **proof** applies under its stated assumptions; a **finite check** applies to the tested cases only. A **counterexample** refutes the precise claim it tests. A run that stops at a budget is **open**, not a pass. “Sealed” says the evidence was packaged and pinned, not that another team member approved it or that it is installed. The repository documents separate review and installation for B1 and the early exact checkers; this explainer does not attest team review for the later branch reports. [Reviewed exact modules][mainbexact] · [B2 status map, 0052][0052]

## Short glossary

**SOURCE** ([B1 definitions][plan], [0012][0012], [0025 catalogue][025fits]). These are the meanings used below.

| Word | In plain language |
|---|---|
| Tour; optimal tour | A round trip that visits each city once and returns to the start. An optimal tour is one with the lowest total cost. Several tours can tie. |
| E, O, R | **Excluded:** no optimal tour uses this road. **Optional:** some do, some do not. **Required:** every optimal tour uses it. O and R are both *protected* from deletion. |
| Cheap screen; hard E | First run inexpensive proof checks, typically using bounds from an LP or a simple tree-plus-two-edges construction (a *1-tree*). A hard E is an edge that is truly excluded but that this screen did not prove excluded. “Hard” here means hard **for that screen**, not hard in an absolute sense. |
| Statistic; family; kind | A statistic is one measurement per edge, such as how far a fitted length is from the real cost. A family is the construction that emits it, such as a tree fit. A kind groups families that use the same mathematical idea, such as tree-based or geometric constructions. |
| Fit; rule | A fit gives the costs a second, more structured description. A rule states a condition and a conclusion, for example “whenever these measurements have these values, this edge is E.” A ranking is only a suggested order to look. |
| Certificate | A small piece of evidence and a known reason it proves something. A separate checker can verify it on the original costs without trusting whoever found it. |
| LP relaxation; forced LP | A linear program (LP) gives up the requirement to choose a whole road: it may put weight such as one-half on it, while still obeying degree and connection constraints. The best fractional cost is a lower bound on the best actual trip. In a *forced* LP, require the marked road to have weight one. |
| 2-opt | Remove two roads from a round trip and reconnect the resulting paths into one trip. In the symmetric problem the reverse direction of a road costs the same. |
| Counterexample | One input that meets a rule's premise but violates its conclusion. One optional road that a supposedly safe rule would delete is enough. |

**INFERENCE (toy map).** In a four-city map, give roads AB and CD cost 1 and all four other roads cost 2. The tours A–B–C–D–A and A–B–D–C–A both cost 6. AB is required and AC is optional. If you raise AC to 3, only the first tour stays cheapest and AC becomes excluded. That is a real change in the answer, not a change in how a fit describes the map.

## What was tried, and what it found

The sections follow the first trials of each idea. Several lines ran in parallel; each section carries its result forward to the latest evidence it cites.

### 1. Build an answer key and a catalogue

**SOURCE** ([B1 on main][readme]). The baseline has **945** non-duplicate instances, from 4 to 60 cities, including geometric, clustered, asymmetric and many-tie cases. The optimum is exact up to 15 cities; a few lists of tied tours hit a stated cap. Up to 12 cities the baseline gives the best trip *with* and *without* each edge. Larger cases may have only a checked tour and a checked gap to a lower bound. Knowing one optimum by itself does not tell you which edges are optional.

**SOURCE** ([0025 catalogue][025fits], [0027 audit][027audit], [0030][0030t0]). The later catalogue reached **1,000 input columns**, not 1,000 different structures: geometry in several dimensions, trees, circular and ordered-matrix fits, neighborhood graphs, topological summaries, residuals and controls. A residual records a particular difference between fit and input. The audit identified 53 constant columns and 392 participants in exact duplicate groups; keeping one representative of each group removes 224 duplicate columns in the development audit, not all 392. The pinned development bench used **6,360 graphs** and **26,506 hard E**. It includes 120 stretch graphs at 16 and 18 cities, not just the advertised 8–14 core.

### 2. Prove exclusions without trusting a fit

**SOURCE** ([0012][0012], [0013][0013], [0014][0014], [0015][0015], [reviewed exact modules][mainbexact]). The first strong result was a known two-edge exchange, not a newly learned rule. A witness city led to **26** extra exclusions that the LP and 1-tree screen missed. Giving the same proof-attempt budget to plain original-cost order and to one fit-guided order found 24 and 23 respectively; the reviewer treats that as **no difference**, and neither order tests all ways to use fits. Wider exchanges and finite repairs picked up more cases.

**SOURCE** ([0015][0015], [0016][0016], [reviewed exact modules][mainbexact]). The experiment then forced the suspect edge into a relaxation and compared its checked lower bound with the cost of an actual tour. In the checked run, the available tour was the bottleneck for 133 of 135 remaining misses; even the exact forced optimum would not have beaten that tour's price. Improving the tour first made a difference: the combined primary pipeline certified **10,213 of 10,214** exact exclusions across **660 symmetric public B1 instances**, with no required or optional edge lost. A separate exact fallback closed the last miss; it is not part of the primary result. Those are results on the named small panel, not a general performance claim.

**INFERENCE.** A bound of 51 on every trip that uses the road, plus an actual trip costing 50, proves exclusion. A bound of 50 does not. Strictness protects ties. A fit can cheaply suggest *which* check to run and still have no authority at all over the decision.

### 3. Try to turn mixed statistics into short rules

**SOURCE** ([0017][0017], [0030][0030t0], [0033][0033]). Early search proposed simple threshold clauses, then tried to break them on exact protected edges. All 15 learned clauses in 0017 failed. Later search compared combinations on a shared bench, discarded constant or repeated input, limited comparisons to meaningful units and contexts, and used the models to suggest combinations worth testing. Five expanded multi-fit rules in 0030 fired without a false hit on its finite tests; none was proved. The strongest expanded candidate combined two tour-landscape views with a geometric fit. It named an edge used in one of 13 tied optima. A single such case defeats the rule. In [0020][0020] the lab went further: it exhibited small maps with the same values for a specified set of exact summaries but different edge labels. A model using only those numbers cannot tell such cases apart.

**SOURCE** ([0033][0033]). The same idea can still be useful as advice. Two fixed fitted rules proposed 100 firing entries in a targeted check, and unchanged exact forced-subtour certificates verified 96 of them (92 distinct graph–edge pairs). Both rules were later refuted as universal rules. Not every rule was wrong on every case; the error is treating a good lead as a proof.

### 4. Rank edges with regression and test what the fits add

**SOURCE** ([0018][0018], [0019][0019], [0021][0021]). The larger tests did not establish a repeatable fit advantage on hard exclusions. Many of the very edges the study most wanted to predict were unlabelled at large sizes; unlabelled did not mean absent. A fresh family in 0019 did show a **+0.129** gain in ranking optional above required, on a scale whose best score is 1. That was one exploratory result. On smaller, exactly labelled test sets, 0021 added a cheap feature that counts plausible tied trips; the special fit lead did **not** replicate against that stronger control.

**SOURCE** ([0025][0025], [0025 statistics][025stats], [0027][0027]). The 1,000-column model passed its ranking screen on some fresh pools at small sizes; for same-distribution hard exclusions, five training choices gave gains around **0.04–0.05** over that study's matched control. All 12 symbolic rules from that exercise failed. A later comparison with stronger inexpensive, tie and structural controls got a median **+0.00136** from adding fit features on the same-distribution hard-exclusion task, below its stated bar. These studies used different controls and learners; the second is not a raw replay of the first. For some tasks the control scored above 0.99, so no model could gain the full one point out of 100 required by the original bar. No result says that a different fit, target or use of the data can never help.

### 5. Use boundary states, not just scores

**SOURCE** ([0022][0022], [0023][0023], [0026][0026], [0033][0033]). There are often many partial paths that behave alike across a cut. An early prototype saved checked work by storing fewer descriptions, but was slower overall on its narrow tests. A specially structured wide test did benefit through width 20; a broader frozen panel did **not** establish a general width-20 speedup. On another small labelled panel, a cut comparison that kept the other side's connection fixed proved **229 of 298** eligible true exclusions still open after the cheap screen and logical propagation. That is one concrete working link between the two tracks.

**SOURCE** ([0031][0031], [0044][0044], [0056][0056], [0062][0062]). Two different tables were easy to mistake for one another. One table uses a standard collection of **abstract test pairings** (the standard basis of Cygan, Kratsch and Nederlof, using parity arithmetic); the other uses only **right-hand pieces the actual map allows**. The selected unwrapped four-column grid has one legal right-hand completion pattern at every even boundary width from 6, so the actual compatibility table has rank 1. At width 20 the preliminary screen still leaves **511 of 512** independent directions in the abstract table. The all-width argument proves both the cut shape and exactly one missing direction in that screened abstract table. It does not say all maps have only one meaningful state.

**SOURCE** ([0057][0057], [0059][0059], [0065][0065]). On a cylinder, begin from a partial cover already known to complete. Can small legal changes reach all the other such covers? At width 6, all **158** completing covers were isolated if two-edge moves had to keep completion at each step. You can sometimes do better by allowing intermediate covers that are not known to complete, but there is still a barrier. A count of crossings of the seam, even or odd, explains why a fixed maximum move length cannot join everything at arbitrarily wide cylinders. A whole lap appeared to fix it at widths 6, 8 and 10; width **12** disproved that guess, with one isolated cover and a connected group of **3,183**. Width 14 had two isolates.

**SOURCE** ([0067][0067]). A six-edge change around a small rectangle, without wrapping the cylinder, is the shortest possible repair at those isolates. Keeping that extra move and the winding moves connects every completing cover at widths 12, 14 and 16. A proof constructs this type of isolate and its repair at each even width from 12. It does not yet account for all wider isolates or prove that the entire repaired space always connects.


### 6. Let proved decisions ripple, but keep their inputs straight

**SOURCE** ([0030, ripple][0030t3], [0033][0033]). If a city only has two roads left, both must be used. That can force or forbid more roads elsewhere. Repeating the basic logical checks until nothing changes proved **4,914** additional exclusions on the development bench, without losing a protected road. In that logical system the final answer did not depend on scan order. Some adaptive choices about which bound to recalculate *did* make order matter. Also, rebuilding an old fitted rule's measurements on the reduced map is not the same as merely asking it about fewer candidate roads. That substitution made thousands of optional and required roads trigger in a control. No rule was applied.

### 7. Use changes that cannot affect the answer to catch false rules

**SOURCE** ([0036][0036], [0041][0041], [0045][0045], [0054][0054], [0060][0060]). Add a chosen amount to each road at a city. Every trip pays that amount twice, so the set of best trips stays the same. Fitted ranks and thresholds can still move. An exact normalization removed that particular dependence, but **9 of 14** locked invariant rules were still refuted. The ten-city check left base multi-01 with 76 correct firings and no false hit across 8,179 protected edge exposures, and base multi-04 with a particularly important unresolved required edge. Later exact checks refuted **both**: each would delete a road in the unique cheapest trip. For multi-04 the cheapest trip costs 37 through the edge, while avoiding it costs 42; for multi-01 the prices are 47 and 52 on a related cost map. These examples target the specified base rules, not every similarly named expanded rule.

**INFERENCE.** “Unchanged when the answer is unchanged” is good discipline, not a reason the score must know the answer. Even zero mistakes in a finite run is not the same claim as zero possible mistakes.

### 8. Find exactly where local moves and LP bounds disagree

**SOURCE** ([0035][0035], [0038][0038], [0046][0046], [0055][0055], [0061][0061]). Many trials suggested that if every trip through an edge can be improved by a 2-opt move, a forced LP would always certify that edge out. This weaker premise (called X2) lets the improved trip **keep** the edge. A six-city integer metric refutes it. Under the stronger premise that the improving move must **remove the edge itself**, the least counterexample has **seven cities**. One checked example has forced fractional bound 72, best trip 72, and best trip using the edge 73. In an exact variant the forced LP says 143, the actual best trip costs 144, and the best trip through the marked edge costs 145. All 120 marked tours admit strict direct deletion in both examples. The proof covers all six-city costs in the stated model, not just a list of candidate graphs. The seven-city fractional point was already in the literature; the cited note does not claim priority for the marked-edge threshold merely because it was not found there.

**SOURCE** ([0046][0046]). There is a useful repair: if *even one* optimum of the forced LP is a whole trip, not fractional, this particular gap disappears. That says when the LP can match the relevant combinatorial conclusion. It does not require all solutions to be whole trips.

### 9. Ask how much local comparison can determine the whole answer

**SOURCE** ([0042][0042], [0047][0047], [0053 proof note][0053]). In a complete symmetric map with at least four cities, a precise answer is **W(n) = 2n − 4**, where n is the number of cities. Here W counts edge traversals in one closed walk that alternately adds and subtracts edges. If you know the signs of **all** these cost comparisons up to that length (including ties), they determine which tours are optimal. Below the threshold there are maps with the same shorter comparison signs but different optimal tours. The fixed checks through 10 cities corroborate the proof; they are not what extends it to every size.

**INFERENCE.** The number measures the amount of information in a specified kind of comparison. It is not a prescription for finding the answer quickly. The previously known exact-neighborhood exchange radius of n − 2 counts *replaced edges*, not all walk traversals. The two measures should not be quoted as if they were the same theorem.

### 10. Give each one-way road its own test

**SOURCE** ([0043][0043], [0058][0058], [0063][0063], [0066][0066]). For one-way roads, the easiest relaxation can cover every city with several small loops instead of a single trip. Requiring connections across cuts helps. On six eight-city controls with balanced yes/no answers about whether any full trip exists, the directed cut and subtour checks closed **59 of 60** ineligible roads the assignment screen left open. One road was still allowed by a fractional solution in a graph with no full trip. A known directed inequality, **D4+**, ruled it out by limiting which patterns a single trip can use across four named cities. Forgetting the directions in that case would erase the very fact needed: the direction-free weights really are the average of two legal undirected tours.

**SOURCE** ([0066][0066]). In a later 40-graph comparison, D4+ added **five** checked exclusions, all on two deliberately planted fractional traps. There were no false exclusions, and eight ineligible roads still passed it. That supports keeping this as a second check for cases like the traps, not assuming it is worth always turning on.

### 11. Find the information limit, then test a safe local rule

**SOURCE** ([0064][0064], [0012 lemma][012lemma]). Look only at the costs of roads touching the marked road's two endpoints. Under 0064's stated invariance and integer-metric assumptions, the same observations can come from two maps of the same size where the road is required in one and excluded in the other. This is an information limit for those **two endpoint views**, not a refutation of every invariant rule. A third city gives a known safe rule: in every possible continuation through that city, require both ways of reconnecting the two removed roads to cost strictly less. Whichever reconnection gives one tour then defeats the marked trip. A fit may nominate the city; the checker must still verify every case on the original costs.
**SOURCE.** The follow-up card 0068 is testing this rule against the refuted examples and the original ten-city schedule. No published result was available at this explainer's evidence cutoff.

## What we have learned overall

**INFERENCE.** Exact bounds, local exchange proofs, and logical follow-on deductions are reliable when their evidence checks; each can prove things another misses. The grid theorem and the cylinder counterexample show why it matters to ask exactly which connections are realizable, and exactly what a move is allowed to preserve. The useful lessons were often **separations**: a good relaxation can still leave a truly impossible road alive; a good ranking can still delete a required road; a local view can fail because the decisive information was never available to it.

**INFERENCE.** The fit program is not dead. Its strongest current role is to propose where to look or which explanation to try. It has not established a general safe deletion rule from fitted numbers, nor a robust incremental advantage over all strong controls. “More columns” is only useful if the added structures reveal information the current measurements lack, on cases where that information would change a decision.

## What is planned, and what I would try first

**SOURCE** ([project plan][plan], [B2 program and experiments][0030t0]). The agreed direction is a common exact bench (**W0**), stronger checked certificate rungs and advice for picking them (**W1**), better search over combinations of statistics from different fits (**W2**), propagation to a stable set of facts (**W3**), transfer of cut and boundary ideas between the tracks (**W4**), and more structure kinds (**W5**). The committed plan also calls for a short vertex-cover or set-cover study after B3, not for assuming that the TSP results transfer. The intended next experiments continue regression and rule derivation alongside LP techniques. Examples of kinds to expand are **polyhedral** views (where fractional solutions press against a constraint), **tropical** views (building costs by choosing the cheapest among simpler descriptions), and **algebraic low-rank** views (representing many costs by a few shared patterns). The cards already tried individual examples of some of these ideas; extending the catalogue is not evidence of their usefulness.

**PROPOSED.** Start with a small panel that *deliberately contains edges the best cheap proof cannot decide*. Tag what actually stopped the proof: was the available tour too expensive, was the relaxation intrinsically too optimistic, or did the search just fail to find the right certificate? Then let a few distinct fits and LP statistics choose the next proof attempt. Compare against original costs, the LP's own information, and cheap tie and graph features at the **same proof budget**. Check whether the improvement repeats on a new family. This is more informative than another broad ranking exercise on edges the old screen already settles.

**PROPOSED.** The breakthrough to look for is a repeatable combination that predicts **which specific reason** will prove an edge out, or a finite separating example that makes a new mechanism visible. The deciding step is a proof, independently checkable against the original matrix, that applies to a clearly described family and explains why existing views miss it. A large score on one panel, a fast run on one grid, or a rule that has not failed yet would not count.

## Timeline

**SOURCE.** Selected landmarks. The first row is a recorded plan decision; other times are the pinned delivery commits, in UTC, not experiment start times. The last column gives the relevant card sources.

| Card | Date and time (UTC) | In one line |
|---|---|---|
| B1 plan | 2026-12-16 | Set the TSP milestone order and a later second test bed. [plan][plan], [readme][readme] |
| 0012–0016 | 2026-12-19 00:34 to 01:26 | Build checked exchanges and forced bounds; the combined small-panel result reaches 10,213 exclusions. [0012][0012], [0016][0016] |
| 0017–0021 | 2026-12-19 01:44 to 03:41 | Candidate rules fail; exploratory ranking lead fails against the stronger tie control. [0017][0017], [0019][0019], [0021][0021] |
| 0022–0027 | 2026-12-19 03:42 to 06:16 | Boundary pilots check exactly; 1,000-column rankings show gains whose attribution is limited. [0022][0022], [0025][0025], [0027][0027] |
| 0030–0036 | 2026-12-19 09:58 to 12:22 | Shared development bench, mixed rules, propagation, cuts and first potential-shift gate. [0030][0030t0], [0033][0033], [0036][0036] |
| 0038–0047 | 2026-12-19 13:24 to 19:48 | Local improvement separates from forced LP; all-size walk threshold closes; ten-city gate leaves an open row. [0038][0038], [0045][0045], [0047][0047] |
| 0052–0057 | 2026-12-19 20:16 to 21:32 | Status map, exact walk note, base multi-04 counterexample, seven-city minimum and cylinder seeds. [0052][0052], [0053][0053], [0054][0054], [0055][0055], [0057][0057] |
| 0058–0061 | 2026-12-19 21:36 to 21:42 | Directed controls, wider cylinder moves, base multi-01 counterexample and strict seven-city variant. [0058][0058], [0059][0059], [0060][0060], [0061][0061] |
| 0062–0065 | 2026-12-19 21:50 to 21:52 | All-width unwrapped grid theorem; direction and local-information limits; first winding isolate. [0062][0062], [0063][0063], [0064][0064], [0065][0065] |
| 0066–0067 | 2026-12-19 22:00 to 22:03 | Larger directed panel and shortest cylinder repair. [0066][0066], [0067][0067] |

Full pinned source index: [REFERENCES.md](REFERENCES.md).

[plan]: https://github.com/Gregory-Cross/SkeinLab/blob/60ac02ffb430e2ae2a4be1aad87bf79f1e055f0a/PLAN.md
[readme]: https://github.com/Gregory-Cross/SkeinLab/blob/60ac02ffb430e2ae2a4be1aad87bf79f1e055f0a/README.md
[0025]: https://github.com/Gregory-Cross/SkeinLab/blob/f4b9c2e12dc2b16a7cebd99ee40a37e03100a9c2/dot-deliveries/2026-12-19-DOT-SKEINLAB-FULL-CATALOGUE/RESULTS.md
[0033]: https://github.com/Gregory-Cross/SkeinLab/blob/e9b2c88c583195f3ed526226c0f27a002175d35a/dot-deliveries/2026-12-19-DOT-SKEINLAB-B2-ROUND-2/REPORT.md
[mainbexact]: https://github.com/Gregory-Cross/SkeinLab/blob/60ac02ffb430e2ae2a4be1aad87bf79f1e055f0a/handoffs/TRACKB-EXACT.md
[0052]: https://github.com/Gregory-Cross/SkeinLab/blob/4a9753f7517fa2d93dedb6a5081a377482b04b87/dot-deliveries/2026-12-19-DOT-SKEINLAB-B2-STATUS-MAP/REPORT.md
[0012]: https://github.com/Gregory-Cross/SkeinLab/blob/903d8d04b73c7e9a61c64da509f82ec823c08730/dot-deliveries/2026-12-19-DOT-SKEINLAB-EXCHANGE-CHECK/RESULTS.md
[025fits]: https://github.com/Gregory-Cross/SkeinLab/blob/f4b9c2e12dc2b16a7cebd99ee40a37e03100a9c2/dot-deliveries/2026-12-19-DOT-SKEINLAB-FULL-CATALOGUE/FITS.md
[027audit]: https://github.com/Gregory-Cross/SkeinLab/blob/4efe3a35dffbffd2cb762767569d917d78a12adb/dot-deliveries/2026-12-19-DOT-SKEINLAB-ATTRIBUTION/AUDIT-RESULTS.md
[0030t0]: https://github.com/Gregory-Cross/SkeinLab/blob/28dab15174caa3fd73d207a4192d1d9b1e5a2f46/dot-deliveries/2026-12-19-DOT-SKEINLAB-B2-T0/REPORT.md
[0013]: https://github.com/Gregory-Cross/SkeinLab/blob/2f37d08607f0de8b8e63d7d0fac475b9612f90db/dot-deliveries/2026-12-19-DOT-SKEINLAB-WIDER-EXCHANGE/RESULTS.md
[0014]: https://github.com/Gregory-Cross/SkeinLab/blob/66223387298d504ea0df7b81ce2cdef71bff4574/dot-deliveries/2026-12-19-DOT-SKEINLAB-ONE-OBLIGATION/RESULTS.md
[0015]: https://github.com/Gregory-Cross/SkeinLab/blob/9236d8b17534bcbb810bdffba5dd49527524e400/dot-deliveries/2026-12-19-DOT-SKEINLAB-FORCED-EDGE-BOUNDS/RESULTS.md
[0016]: https://github.com/Gregory-Cross/SkeinLab/blob/3306a723d4619aa48ca616c7c32fb9c6f6fe52ee/dot-deliveries/2026-12-19-DOT-SKEINLAB-PIPELINE/RESULTS.md
[0017]: https://github.com/Gregory-Cross/SkeinLab/blob/a88d838cd9e69fdbfe338c7da337d08dd87a3d1b/dot-deliveries/2026-12-19-DOT-SKEINLAB-RULE-DISCOVERY/RESULTS.md
[0020]: https://github.com/Gregory-Cross/SkeinLab/blob/e79d6077b547524aece676ca3bfebef9ab6116ef/dot-deliveries/2026-12-19-DOT-SKEINLAB-OBSTRUCTIONS/RESULTS.md
[0018]: https://github.com/Gregory-Cross/SkeinLab/blob/6146a20060eaf7062fdb69d0acd975b55779202f/dot-deliveries/2026-12-19-DOT-SKEINLAB-FITS-AT-SCALE/RESULTS.md
[0019]: https://github.com/Gregory-Cross/SkeinLab/blob/2f3b328eb2790997efc613cfca0108219057e6b0/dot-deliveries/2026-12-19-DOT-SKEINLAB-COMPLETE-LABELS/RESULTS.md
[0021]: https://github.com/Gregory-Cross/SkeinLab/blob/82457890015df80034237feacc2a69232a0d276c/dot-deliveries/2026-12-19-DOT-SKEINLAB-OPTIONAL-REQUIRED/RESULTS.md
[025stats]: https://github.com/Gregory-Cross/SkeinLab/blob/f4b9c2e12dc2b16a7cebd99ee40a37e03100a9c2/dot-deliveries/2026-12-19-DOT-SKEINLAB-FULL-CATALOGUE/STATS.md
[0027]: https://github.com/Gregory-Cross/SkeinLab/blob/4efe3a35dffbffd2cb762767569d917d78a12adb/dot-deliveries/2026-12-19-DOT-SKEINLAB-ATTRIBUTION/RESULTS.md
[0022]: https://github.com/Gregory-Cross/SkeinLab/blob/13b0146e8b1e43e04745c6750f87595b0eabd60d/dot-deliveries/2026-12-19-DOT-SKEINLAB-BOUNDARY-STATES/RESULTS.md
[0023]: https://github.com/Gregory-Cross/SkeinLab/blob/0a6bffb0f049b511fc55241db40e98735b1620c8/dot-deliveries/2026-12-19-DOT-SKEINLAB-BOUNDARY-WIDTH/RESULTS.md
[0026]: https://github.com/Gregory-Cross/SkeinLab/blob/352ca1d92b61448e8af8341456c1026c091771a9/dot-deliveries/2026-12-19-DOT-SKEINLAB-FEASIBILITY-DECOMPOSITION/RESULTS.md
[0031]: https://github.com/Gregory-Cross/SkeinLab/blob/d1e51d930ed5a58335aca705fe63bc21087eb48f/dot-deliveries/2026-12-19-DOT-SKEINLAB-WIDE-BOUNDARY/REPORT.md
[0044]: https://github.com/Gregory-Cross/SkeinLab/blob/d177d692a40abe440e7912bbd05b6a9415e0b63a/dot-deliveries/2026-12-19-DOT-SKEINLAB-DEFICIENCY-BY-CUT/REPORT.md
[0056]: https://github.com/Gregory-Cross/SkeinLab/blob/cca0b595fc295e5f64aa33dda3af5e9bb7c8e8b4/dot-deliveries/2026-12-19-DOT-SKEINLAB-SELECTOR-GEOMETRY/REPORT.md
[0062]: https://github.com/Gregory-Cross/SkeinLab/blob/185c3e6d459ddd9f126a1cb260a4cd517d8a273e/dot-deliveries/2026-12-19-DOT-SKEINLAB-SELECTOR-SUPPORT/REPORT.md
[0057]: https://github.com/Gregory-Cross/SkeinLab/blob/47adad6c9ee574f5b57b7f9c75df8cd4b281caa7/dot-deliveries/2026-12-19-DOT-SKEINLAB-COMPLETABLE-SEED/REPORT.md
[0059]: https://github.com/Gregory-Cross/SkeinLab/blob/c20ca78e80d922fc1e6cec784f9c115fe9d08cfd/dot-deliveries/2026-12-19-DOT-SKEINLAB-PARITY-MOVES/REPORT.md
[0065]: https://github.com/Gregory-Cross/SkeinLab/blob/43496036e0309b324706a72827edd511f128c8d7/dot-deliveries/2026-12-19-DOT-SKEINLAB-WINDING-MOVES-NOTE/REPORT.md
[0067]: https://github.com/Gregory-Cross/SkeinLab/blob/255e286e0e89fb989dcc149fa934b4cfab1f0ea0/dot-deliveries/2026-12-19-DOT-SKEINLAB-WIDTH-12-ISOLATE/REPORT.md
[0030t3]: https://github.com/Gregory-Cross/SkeinLab/blob/28dab15174caa3fd73d207a4192d1d9b1e5a2f46/dot-deliveries/2026-12-19-DOT-SKEINLAB-B2-T3/RESULTS.md
[0036]: https://github.com/Gregory-Cross/SkeinLab/blob/3fda0c1d9e6b0a2b40c624c4cee6ef081f4d29b7/dot-deliveries/2026-12-19-DOT-SKEINLAB-POTENTIAL-GATE/REPORT.md
[0041]: https://github.com/Gregory-Cross/SkeinLab/blob/303ac972d2c5855d1a20938a1f4ef445b58441ab/dot-deliveries/2026-12-19-DOT-SKEINLAB-INVARIANT-RULES/REPORT.md
[0045]: https://github.com/Gregory-Cross/SkeinLab/blob/4e6d523a59c8e5e72c1a9b6984bb014b42a1f49e/dot-deliveries/2026-12-19-DOT-SKEINLAB-N10-GATE/REPORT.md
[0054]: https://github.com/Gregory-Cross/SkeinLab/blob/baea6a3681e009dca14c8ed829078f166d35eedb/dot-deliveries/2026-12-19-DOT-SKEINLAB-PROTECTED-ROW/REPORT.md
[0060]: https://github.com/Gregory-Cross/SkeinLab/blob/6b2cd978bd6bd29fbd3773fe96a5385ddb66cded/dot-deliveries/2026-12-19-DOT-SKEINLAB-MULTI-01-SOUNDNESS/REPORT.md
[0035]: https://github.com/Gregory-Cross/SkeinLab/blob/c831e9cfad31bf0313c1021ad55085efbece349d/dot-deliveries/2026-12-19-DOT-SKEINLAB-TWO-OPT-VS-DUAL/REPORT.md
[0038]: https://github.com/Gregory-Cross/SkeinLab/blob/4860e4d650c31fb4b6d933124545caed54433b4e/dot-deliveries/2026-12-19-DOT-SKEINLAB-TWO-OPT-LP/REPORT.md
[0046]: https://github.com/Gregory-Cross/SkeinLab/blob/0776ac029bb87e924bd15dd146a391de71ac4a70/dot-deliveries/2026-12-19-DOT-SKEINLAB-INTEGRAL-FACE/REPORT.md
[0055]: https://github.com/Gregory-Cross/SkeinLab/blob/2f703ab4d59058e8d0e100491c858c95982671d4/dot-deliveries/2026-12-19-DOT-SKEINLAB-SIX-CITY-DELETION/REPORT.md
[0061]: https://github.com/Gregory-Cross/SkeinLab/blob/bfd18091b26d57e1a97db094f7a86118471a7dfc/dot-deliveries/2026-12-19-DOT-SKEINLAB-SEVEN-CITY-NOTE/REPORT.md
[0042]: https://github.com/Gregory-Cross/SkeinLab/blob/9a94e80baef4459b6e5e6d211ed6f903c6f6f3e4/dot-deliveries/2026-12-19-DOT-SKEINLAB-LOCALITY-CHECK/REPORT.md
[0047]: https://github.com/Gregory-Cross/SkeinLab/blob/a30300099eaa6fc35085ea7b18cef2536757e315/dot-deliveries/2026-12-19-DOT-SKEINLAB-ADJACENT-SHARE-TWO/REPORT.md
[0053]: https://github.com/Gregory-Cross/SkeinLab/blob/bda8fe60b4ba6a4bfe5c86d8e71b5df383c614df/dot-deliveries/2026-12-19-DOT-SKEINLAB-EXACT-NEIGHBOURHOOD-NOTE/NOTE.md
[0043]: https://github.com/Gregory-Cross/SkeinLab/blob/39b54fc8a53552236f847878608d4794906316d7/dot-deliveries/2026-12-19-DOT-SKEINLAB-HC-RUNGS/REPORT.md
[0058]: https://github.com/Gregory-Cross/SkeinLab/blob/057cf1883af346bc34d811917d08a534bf21e62b/dot-deliveries/2026-12-19-DOT-SKEINLAB-DIRECTED-BALANCED/REPORT.md
[0063]: https://github.com/Gregory-Cross/SkeinLab/blob/5e8e684d18fb1e380fabf1f2355781d2cff33fa9/dot-deliveries/2026-12-19-DOT-SKEINLAB-LAST-NO-ARC/REPORT.md
[0066]: https://github.com/Gregory-Cross/SkeinLab/blob/daa1132e51cd559bac4209e43c40f68ebd4edc26/dot-deliveries/2026-12-19-DOT-SKEINLAB-DIRECTED-PANEL/REPORT.md
[0064]: https://github.com/Gregory-Cross/SkeinLab/blob/489bf0ac0605cd0fd0f59951c881441c277c6de7/dot-deliveries/2026-12-19-DOT-SKEINLAB-INVARIANT-OBSTRUCTION/REPORT.md
[012lemma]: https://github.com/Gregory-Cross/SkeinLab/blob/903d8d04b73c7e9a61c64da509f82ec823c08730/dot-deliveries/2026-12-19-DOT-SKEINLAB-EXCHANGE-CHECK/LEMMA.md
