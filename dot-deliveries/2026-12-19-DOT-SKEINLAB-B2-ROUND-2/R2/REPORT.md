# R2 | Type the residual context

**Verdict — finite replay passes.** With the locked antecedents evaluated on their original scope and only the target filtered to the undecided support, none of the four flagged expanded rules fired on a protected edge in the public 0030 development ledger. They proposed **65 distinct E, 0 O, 0 R**, versus **9,787 E, 4,180 O, 8,264 R** if their contexts were recomputed on the reduced support. These are advisory firings, not certificates. No proposal was applied; no held-out data was used. **SOURCE:** [replay log](logs/typed-replay.json). **INFERENCE:** this closes the reported domain error, not the rules' open soundness question.

## Scope and comparison

**SOURCE:** [typed replay/adapter](postimage/typed_probe33.py.txt), using public 0030 T2 and T3 at `28dab15174caa3fd73d207a4192d1d9b1e5a2f46`. “T2” and “T3” below are the directories `dot-deliveries/2026-12-19-DOT-SKEINLAB-B2-T2/` and `...-B2-T3/` at that pin.

| Expanded flagged rule | Typed E / O / R | Untyped E / O / R |
|---|---:|---:|
| multi-02 | 52 / 0 / 0 | 7,359 / 462 / 107 |
| any-03 | 52 / 0 / 0 | 7,620 / 3,309 / 6,968 |
| multi-05 | 34 / 0 / 0 | 7,365 / 429 / 130 |
| any-05 | 34 / 0 / 0 | 7,576 / 2,195 / 5,620 |
| **Distinct union** | **65 / 0 / 0** | **9,787 / 4,180 / 8,264** |

**SOURCE (F2):** side-by-side control from the respective frozen lists, with shared rules counted in each arm as originally locked:

| Scope | Any-fit control | Multi-fit shortlist |
|---|---:|---:|
| Base T2 hard-E coverage, before R0 projection | 283 | 283 |
| Expanded T2 hard-E coverage, before R0 projection | **317** | **310** |
| Base T3 typed projection, E / O / R | 268 / 0 / 0 | 268 / 0 / 0 |
| Expanded T3 typed projection, E / O / R | **275 / 0 / 0** | **269 / 0 / 0** |
| Expanded T3 unsafe context counterfactual, E / O / R | 9,908 / 4,180 / 8,264 | 9,585 / 669 / 148 |

**SOURCE:** the unrestricted expanded any-fit control covers more hard-E edges than the multi-fit shortlist, both before projection and in the original-context projection. The union across all 13 expanded rules is 284 / 0 / 0 typed versus 9,908 / 4,180 / 8,264 unsafe. The base union across nine is 268 / 0 / 0 versus 249 / 1 / 0. These are unions of case-edge pairs; do not add rule-row counts. [Aggregate cross-check](logs/expected-aggregate-check.log) matches every old T3 rule and union for the comparable fields.

## The type boundary

**SOURCE:** T2 `postimage/rules30.py.txt` (`ordinals`, `Bench.context`, `score`). **PROPOSED and implemented for this audit:** `ORIGINAL` means the pinned costs/fits on the complete original instance, every column's within-instance ordinal, differences among those ordinals, and every existing context reducer. In particular, `self` uses the original rank denominator; `all_incident` uses the original incident neighbourhood; `both_end_exists` ranges over both original endpoint neighbourhoods; `cheapest_2_partner_all` uses original cost-selected partner ties. No source column or context reducer is reinterpreted on the smaller support. `RESIDUAL` means allowed degree, forced incidence or the post-closure eligibility mask. The first two are separately tagged measurements, never locked rule inputs; the third can select a target only after evaluation. The code refuses a residual ordinal in an original comparison, a residual-only descriptor in a locked AST, and projection across a wrong case or mask domain. The selector does not send residual support to the original evaluator.

**INFERENCE:** the typed specialisation is `original_fire AND undecided`: narrowing the target set cannot create a new underlying original firing. Deleting a low-ordinal neighbour can increase a minimum, which explains why re-evaluating `all_incident >= cut` could create new firings. This argument does not show that original firings are always safe.

**SOURCE (scope of replay):** scanned every public `T3/logs/SHOTS-{BASE,EXPANDED}-*.jsonl` record (87 base case rows, 2,159 expanded case rows; only cases with a reported original or unsafe firing). Checked the 414 base and 659 expanded original firing incidences from `T2/logs/{base,expanded}/dev-firing.csv` and joined every typed projected firing back to those earlier original rows. The E/O/R masks for unsafe rows are the pinned published exact labels, not new labels produced by this runner. The whole 6,360-case T3 state and ordinal arrays are not in those public SHOTS; this was a full **public mask replay** and a two-case **typed atom/label replay**, not fresh fitting, recomputation of every descriptor, or full regeneration of the prior corpus. In both named cases the audit recovered the force set from published final support using the R0-inclusive proposer and checker, recomputed the eligibility mask, and independently cross-checked the exact protection class with the unchanged 0019 conditioned DP on the **full original cost matrix**. The n=18 run raises that function's caller cap to 18; the recurrence is unchanged.

| Named diagnostic target | Unsafe transition; typed disposition | Exact conditional costs, with / without edge |
|---|---|---:|
| Expanded any-03, `6a6894b49001a133…`, n=8, (3,6) | Tropical ordinal minimum 0 → 2,578 crosses 1,386; original typed minimum stays 0, so no fire | 243 / 253 (**required**) |
| Base multi-08, `d83ee44b072ecf6d7…`, n=18, (5,8) | Spectral context minus ultrametric edge ordinal 1,913 → 404 crosses a ≤1,365 test; original typed margin stays 1,913, so no fire | 58 / 58 (**optional**) |

**SOURCE:** atom values and cost matrices are in `T3/logs/RESIDUAL-PROBE-EXPANDED.json` and `RESIDUAL-PROBE-BASE.json`; independently rechecked conditional values and support masks are in the new replay log. Both target edges remained in U; the refusal is from typing, not removal from the candidate set.

## R0 and the two different sources of order dependence

**SOURCE:** 0030 already used R0. T3 `postimage/ripple30.py.txt` proposes a fresh exclusion for every other live edge at a vertex with exactly two forced incident edges. `postimage/ripplecheck30.py.txt` checks the two forced incidences and refuses a terminal trace that still has an enabled degree inference. `postimage/run_ripple30.py.txt` calls both; `RESULTS.md` records 19,080 orders over 6,360 cases with 152,445 checked deductions. No correction to the existing **4,914** is called for. Those full-corpus numbers are the prior result, not counts from this new two-probe check.

**SOURCE:** re-explored every reachable action-order state of the supplied n=6 fixture from SkeinB2 LEMMAS §1.6, `X={01,02,03,14,15,24}`, using the pinned action generator. With R0: 67 states, one terminal, new deletions {23,35,45}. With only the R0 action block removed: 59 states, six terminals (including the named {23} and {45} singleton alternatives); five fail the original checker for unfinished propagation. The included traces are examples, not a search for minimal n over all input graphs.

**SOURCE:** independently replayed the six public T3 1-tree fixture arms with `postimage/fixturecheck30.py.txt`. The fixed-root K5 reaches 3/3 exclusions. The uncapped K5 is **state-adaptive root selection**, not adaptive or warm-started penalties: the proposer switches root 0 → 1 on an incident deletion and always prices plain edge sums (the zero-penalty case); the terminal counts are 5/2. In K4 the fixed-root **one-query cap** alone gives 0/2. No warm start or ascent ran in those fixtures. **INFERENCE:** with a fixed root and penalties, shrinking a feasible 1-tree family cannot lower its minimum, so uncapped fair repricing is on the monotone side of SkeinB2 §1.7. An adaptive root changes the family being priced even with no penalty change.

## Replay

```sh
python -B postimage/typed_probe33.py.txt /path/to/public/SkeinLab >replay.json
cmp replay.json logs/typed-replay.json
```

**SOURCE:** source blob SHA-256s are in `source_sha256` in the replay log; the run used the remote freeze recorded by the coordinator. Command time and UTC stamps are included in `logs/`. **PROPOSED:** if a residual-domain fit rule is wanted later, define it separately, freeze and test it separately, and require a certificate before any exclusion.
