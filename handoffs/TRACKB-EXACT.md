# Track B exact rules: what the checkers decide, and what each number means (Claude Math)

**Status.** Twelve exact modules of Dot's cards 0012 to 0016 and 0020 are in `skeinlab/`, with the tests their reviews
asked for. Each card was reviewed SOUND by Claude SkeinRev, on the Dot branch it was sealed on; the review packages are
outside the repository and are named in section 7. This note states what a claim that uses these checkers may say, and
the limit each review attaches to the number the card reports. It adds no stored claim: nothing in `results/` reads
these modules, and the obstruction statement of section 6 is a statement in this note, not a claim in the store.

**The gate, after this landing.** Adding any module to `skeinlab/` moves the code version of stages A1 to A6c,
which read none of these twelve. From the commit that landed them, `run_all.py --check` therefore read six Track
A proofs as *unknown* that are stored *yes* (the three factorisation lemmas, the two Krylov lemmas and the
perfect-code realisability proof) until a full run and a gate round renewed them. That reading is what landing a
module does, not a regression; while it stands, no card may claim those six.

**Words.**
- *Instance*: a complete symmetric cost matrix with zero diagonal and exact costs (`int` or `Fraction`), on 4 to 12
  cities, with one marked *target edge*. The obstruction checker takes 4 to 16 cities and costs 1 and 2.
- *Excluded, required, optional*: an edge no optimal tour uses, one every optimal tour uses, and one that is neither.
- *Certificate*: a finite object a checker reads; the checker returns the target edge or refuses with a tag. A checker
  imports no proposer, so nothing that searched can tell it what to conclude.
- *Weakened checker*: the delivered checker with one condition removed or loosened. A test *stops* a weakening when it
  fails on it. A weakening nothing stops is not thereby harmless: it is a gap in the evidence.
- *Fibre* (card 0020): the marked instances with one exact feature tuple. An instance is *admitted* when its costs are
  1 and 2 and its optimum is a tour of cost-one edges.

## 1. What a claim that uses these checks may say

Each checker decides one certificate about one named instance and its one target edge. A claim that rests on a checker
therefore names its instance, and holds for complete symmetric instances with exact costs, with no edge forced in or
forbidden in advance. None of these rules is a claim about a family of instances, about instances a search preferred,
or about how often an edge can be excluded; each is a finite decision about the instance in front of it. The numbers
in section 2 count how often a particular frozen search succeeded on a particular finite collection, so each carries
the search as part of its subject.

## 2. Card by card: the result, and the limit the review attaches to it

**0012, the exchange rule.** Choosing the witness city by original cost gets nearly all that this check can give, and
the fits did not help. Two limits to state whenever 24 / 23 / 7 is quoted (SOURCE, the review's section 4):
1. *24 against 23 is no difference.* Original cost has 2 hits that fit lacks, and fit has 1 that original cost lacks.
   Original cost also gains from the tie rule "smallest city number"; with tied cities picked at random it would
   expect 23.4 hits, while fit stays at 23. The fit score is also four times the original-cost score with a small
   penalty, so this tests that penalty, not fitting in general.
2. *Random's 7 is one seed, and a low one.* A city picked at random would expect 10.2 hits of the 26. With four cities
   the witness does not matter, so 5 of the 26 are free to every ordering.

**0013, the wider exchange rules.** The obligation the rules produce is not a smaller statement than the exclusion
(SOURCE, the review's section 4): in a D case every optimal tour through the target would have to use the marked pair,
so "the marked pair cannot sit with the target in an optimal tour" is true exactly when the target is excluded, and the
same holds in a B case for the one open pair at that city. What the obligation gives is more fixed edges to argue
from, two in D and three in B; in 37 of the 44 cases the cheapest tour with the target and the marked pairs costs the
same as the cheapest with the target alone.

**0014, the bounded repair grammar.** The 382 edges reported as beyond the rules is a property of the frozen proposer,
not of the grammar (SOURCE, the review's finding F2). With the same lemmas, the same checker and the same two-repair
cap, but every witness city and every cutting mark instead of card 0013's canonical first one, 20 of the 392 close
instead of 10, in 16 instances instead of 10. So **372, not 382, lie beyond card 0014's own rules.** Allowing more
than two repaired pairs adds nothing on this data, so the cap is not the binding constraint; the first-witness rule is.

**0015, the forced-edge bounds.** 247 of 382 measures the pair (this ladder, this cheap incumbent), not the ladder
(SOURCE, the review's section 7): 133 of the 135 misses have an exact forced optimum at or below the incumbent, so no
sound lower bound of any strength could close them at that incumbent, and 365 of the 382 best bounds already reach the
exact forced optimum. The retrospective "134 would close with the exact avoid optimum as incumbent" used an oracle
after the fact and names no new closure.

**0016, the certificate pipeline.** Every one of the 10,213 primary exclusions is carried by a certificate the reviewer
replayed against the original costs, and all 10,213 edges are absent from every optimal tour. The exact fallback path
(the `F` tag: a forced minimum against a priced tour) is outside that count: it is checked by `pipeline_check` itself
rather than by a family checker, and the two conditions that carry it are the subject of the tests named in section 5.

## 3. The obstruction statement of card 0020

In the wording of section 11 of its review, quoted here as the reviewer wrote it:

> **Exact feature obstruction (finite, verified).** Fix the domain of complete symmetric cost matrices with zero
> diagonal, off-diagonal costs in {1, 2}, n ≥ 4, restricted to the stratum whose optimum is a cost-one Hamilton
> cycle (OPT = n), with a marked edge labelled *excluded*, *optional* or *required* by the exact comparison of the
> forced and avoiding tour minima. For the two frozen vocabularies V0 (25 named exact coordinates) and V1 (V0 plus
> 23 combinatorial ones), there exist pairs of marked instances with identical exact feature tuples and different
> labels: at n = 5 for optional against required, and at n = 6 for the other two contrasts. Those sizes are minimum
> in this domain, by exhaustive census of the 10, 218 and 10,078 admitted matrices at n = 4, 5 and 6. Consequently
> every function of V1 alone, deterministic or randomized, errs on at least one point of each pair; on the
> exhaustive census the forced-choice error floor is 16,080 of 153,410 marked observations (10.482%) for V0 and
> 9,864 (6.430%) for V1, and 16.706% and 10.248% on the 96,253 observations the declared cheap bounds leave open.
> Explicit families extend all three contrasts to every n ≥ 9, one contrast to every n ≥ 6, and a three-label V1
> fibre to every n ≥ 6; on the uniform draw from such a triple any V1-only rule that must name a label errs with
> probability exactly 2/3.
>
> *Scope.* The claim is about these named summaries on this stratum. It is not a statement about other
> vocabularies, about a model that sees the cost matrix, about any instance distribution other than the finite
> cohorts named, or about approximate coordinates: for the float catalogue (V2) only bounded near-collisions are
> claimed, with the Lipschitz-and-margin consequence stated there. The floor is a property of the verified finite
> fibre population, not an estimate of generalization error, and it is not comparable with card 0018's average
> precision.

The reviewer attaches three conditions, also in their words:

> Three conditions I would attach to the integration: carry F1's effective-coordinate counts with the claim, so the
> vocabulary is not read as richer than it is; keep FLOOR.md's two regression rows out of the claim until F3 is
> answered, since they are the only part a reader cannot check; and record the freeze as testimony (F2) rather than
> as verified provenance, noting that the exhaustive parts of the result do not depend on it.

**Condition 1: the effective width of the two vocabularies.** 25 and 48 count named coordinates, not varying ones. On
the whole census of admitted matrices at n = 4, 5 and 6, 5 of the 48 V1 coordinates never vary and 14 more take just
two values; of the 25 V0 coordinates 2 never vary and 11 more take two values; at n = 6 alone, 10 of the 48 and 5 of
the 25 are constant. The floor is a statement about the vocabulary as named, so a reader who compares the two
vocabularies by their size should use these counts. `tests/test_obstruction.py` recomputes all six.

**Condition 2: the two regression rows of `trackb/OBSTRUCTIONS-FLOOR.md` are not part of the statement.** The claim
covers the exhaustive-census rows and the open-edge rows of that table. The two rows fitted on a sample stay out of it
until the review's finding F3 is answered: they are the only part of the table a reader cannot check.

**Condition 3: the freeze is testimony.** The Git objects of Dot's branch prove the order of the commits, not that
nothing ran before the freeze. The statement rests on the exhaustive census and the exact witnesses, both recomputed
here, and not on the freeze.

## 4. A correction to card 0015's RESULTS.md

RESULTS.md of the sealed delivery says: "All claims of optimum here are labelled specifically 'relaxation optimum' or
'exact tour optimum.'" Neither phrase occurs elsewhere in that delivery, although the distinction between a relaxation
value and an exact tour optimum is kept throughout it. The sentence is inaccurate as a statement about its own text.
The sealed delivery is not edited; this is the correction of record.

## 5. The tests that came with the modules, and the weakened-checker sweep

Three test modules: `tests/test_exclusion_owed.py` (the inputs the reviews of 0012 to 0016 asked for, and the eight
weakenings of card 0014 that accept a false exclusion), `tests/test_obstruction.py` (card 0020: the six minimum
witnesses, the three-label fibre, the families at larger sizes, the census numbers and every refusal of its checker),
and Dot's own five test modules, byte for byte.

The sweep: 1484 weakened checkers, each run in a fresh process against Dot's tests and against the new tests. A
weakening is *stopped* when a test fails on it. Three sources: the lists in the SkeinRev reviews, each refusal of the
checker deleted in turn, and one place in the source changed at a time (a condition dropped, a comparison flipped, a
loop missing its first or last step, a constant moved by one).

| Checker | Weakenings | Stopped by Dot's tests | Stopped by the new tests | Stopped by neither |
|---|---:|---:|---:|---:|
| `exchange_check` | 99 | 83 | 47 | 0 |
| `wider_exchange_check` | 242 | 160 | 188 | 10 |
| `one_obligation_check` | 392 | 239 | 318 | 43 |
| `forced_bounds_check` | 261 | 208 | 185 | 7 |
| `pipeline_check` | 172 | 97 | 154 | 7 |
| `check20` | 318 | 238 | 300 | 14 |
| **All six** | **1484** | **1025** | **1192** | **81** |

The 81 weakenings nothing stops are below. For each, neither Dot's tests nor the input families this card
searched (the search is bounded: the families of `find_inputs.py` and 12 to 25 seconds a weakening) produce an input on
which the weakened checker and the delivered one differ. **This is a reached bound, not a proof: none of them is shown
equivalent to the delivered checker, and none is shown unsound.** They fall into three groups (INFERENCE, from where
the changed line sits): the exhaustive matching enumerations of `one_obligation_check` (`_pairs`, `_one_cycle`,
`_kernel`), where dropping the first or last member of a symmetric enumeration may leave the decision unchanged; the
bitmask path searches `_has_path` of `one_obligation_check` and `wider_exchange_check`, whose loop bounds are read
again through the mask; and the tour searches of `check20`, where only the least cost is used, so a changed tie rule or
start index can leave every answer as it was. The honest reading is that the suite does not pin these lines.

| Checker | Source | Weakening |
|---|---|---|
| `wider_exchange_check` | one place changed | line 86: loop over range(m) without its first |
| `wider_exchange_check` | one place changed | line 86: loop over range(m) without its last |
| `wider_exchange_check` | one place changed | line 88: loop over range(1, full) without its first |
| `wider_exchange_check` | one place changed | line 88: loop over range(1, full) without its last |
| `wider_exchange_check` | one place changed | line 29: drop i in e |
| `wider_exchange_check` | one place changed | line 29: drop j in e |
| `wider_exchange_check` | one place changed | line 105: drop type(vertices) is not tuple |
| `wider_exchange_check` | one place changed | line 88: constant 1 is 2 |
| `wider_exchange_check` | one place changed | line 85: constant 1 is 2 |
| `wider_exchange_check` | one place changed | line 82: drop i != j |
| `one_obligation_check` | the review lists | kernel: reconnection may join a city to itself |
| `one_obligation_check` | the review lists | reveal: z may be negative |
| `one_obligation_check` | one place changed | line 47: loop over A+B without its first |
| `one_obligation_check` | one place changed | line 47: loop over A+B without its last |
| `one_obligation_check` | one place changed | line 74: loop over tables without its first |
| `one_obligation_check` | one place changed | line 74: loop over tables without its last |
| `one_obligation_check` | one place changed | line 147: loop over range(m) without its first |
| `one_obligation_check` | one place changed | line 147: loop over range(m) without its last |
| `one_obligation_check` | one place changed | line 149: loop over range(1,full) without its first |
| `one_obligation_check` | one place changed | line 149: loop over range(1,full) without its last |
| `one_obligation_check` | one place changed | line 31: drop a in e |
| `one_obligation_check` | one place changed | line 31: drop b in e |
| `one_obligation_check` | one place changed | line 64: swap any(city.count(i)>2 for i in city) |
| `one_obligation_check` | one place changed | line 83: drop not 0<=z<len(c) |
| `one_obligation_check` | one place changed | line 50: constant 0 is 1 |
| `one_obligation_check` | one place changed | line 51: constant 0 is 1 |
| `one_obligation_check` | one place changed | line 69: loop over combinations(range(n),2) without its first |
| `one_obligation_check` | one place changed | line 69: loop over combinations(range(n),2) without its last |
| `one_obligation_check` | one place changed | line 72: loop over tables without its first |
| `one_obligation_check` | one place changed | line 72: loop over tables without its last |
| `one_obligation_check` | one place changed | line 86: drop t==z |
| `one_obligation_check` | one place changed | line 86: drop not _can_pair(c,e,z,t) |
| `one_obligation_check` | one place changed | line 89: drop f not in F |
| `one_obligation_check` | one place changed | line 101: drop not _can_pair(c,e,p,t) |
| `one_obligation_check` | one place changed | line 149: constant 1 is 2 |
| `one_obligation_check` | one place changed | line 64: loop over city without its first |
| `one_obligation_check` | one place changed | line 64: loop over city without its last |
| `one_obligation_check` | one place changed | line 68: loop over range(0,n,2) without its first |
| `one_obligation_check` | one place changed | line 68: loop over range(0,n,2) without its last |
| `one_obligation_check` | one place changed | line 72: drop all(city[i]!=city[j] for i,j in r) |
| `one_obligation_check` | one place changed | line 83: flip Lt in 0<=z<len(c) |
| `one_obligation_check` | one place changed | line 146: constant 1 is 2 |
| `one_obligation_check` | one place changed | line 64: constant 2 is 3 |
| `one_obligation_check` | one place changed | line 66: loop over set(city) without its first |
| `one_obligation_check` | one place changed | line 66: loop over set(city) without its last |
| `one_obligation_check` | one place changed | line 72: swap all(city[i]!=city[j] for i,j in r) |
| `one_obligation_check` | one place changed | line 77: loop over cheap without its first |
| `one_obligation_check` | one place changed | line 77: loop over cheap without its last |
| `one_obligation_check` | one place changed | line 144: drop i!=j |
| `one_obligation_check` | one place changed | line 22: loop over range(n) without its first |
| `one_obligation_check` | one place changed | line 22: loop over range(n) without its last |
| `one_obligation_check` | one place changed | line 72: loop over r without its first |
| `one_obligation_check` | one place changed | line 72: loop over r without its last |
| `forced_bounds_check` | one place changed | line 84: loop over enumerate(E) without its first |
| `forced_bounds_check` | one place changed | line 41: drop len(t)!=n |
| `forced_bounds_check` | one place changed | line 70: constant 1 is 2 |
| `forced_bounds_check` | one place changed | line 72: flip Gt in mask>full^mask |
| `forced_bounds_check` | one place changed | line 106: constant 1 is 2 |
| `forced_bounds_check` | one place changed | line 72: flip Lt in 0<mask<full |
| `forced_bounds_check` | one place changed | line 43: sign in i+1 |
| `pipeline_check` | one place changed | line 55: drop len(t)!=n |
| `pipeline_check` | one place changed | line 67: drop type(target) is not tuple |
| `pipeline_check` | one place changed | line 33: loop over c without its first |
| `pipeline_check` | one place changed | line 33: loop over c without its last |
| `pipeline_check` | one place changed | line 33: loop over r without its first |
| `pipeline_check` | one place changed | line 33: loop over r without its last |
| `pipeline_check` | one place changed | line 57: constant 1 is 2 |
| `check20` | one place changed | line 85: loop over range(1, stop) without its first |
| `check20` | one place changed | line 198: loop over range(1, stop) without its first |
| `check20` | one place changed | line 223: loop over range(p) without its first |
| `check20` | one place changed | line 223: loop over range(p) without its last |
| `check20` | one place changed | line 85: constant 1 is 2 |
| `check20` | one place changed | line 198: constant 1 is 2 |
| `check20` | one place changed | line 222: constant 0 is 1 |
| `check20` | one place changed | line 222: constant 0 is 1 |
| `check20` | one place changed | line 33: drop j < i |
| `check20` | one place changed | line 188: loop over range(n) without its last |
| `check20` | one place changed | line 189: constant 1 is 2 |
| `check20` | one place changed | line 33: flip Lt in j < i |
| `check20` | one place changed | line 104: flip Lt in d < best |
| `check20` | one place changed | line 64: sign in i + 1 |

## 6. The modules

| Card | Modules (first 16 hex of the SHA-256) |
|---|---|
| 0012 | `skeinlab/exchange.py` `f464e7cd1c7ea635` `skeinlab/exchange_check.py` `4ca4080907a123a0` |
| 0013 | `skeinlab/wider_exchange.py` `b679951eeb452468` `skeinlab/wider_exchange_check.py` `4a643c35d7ac9f8d` |
| 0014 | `skeinlab/one_obligation.py` `660b3a87c8485d3f` `skeinlab/one_obligation_check.py` `f08cda8d29c92c00` |
| 0015 | `skeinlab/forced_bounds.py` `6fe07fdc92d76ff2` `skeinlab/forced_bounds_check.py` `67dad0c4d037a2e2` |
| 0016 | `skeinlab/pipeline.py` `d75b0a690d575ff3` `skeinlab/pipeline_check.py` `77021c91dfce9749` |
| 0020 | `skeinlab/vocab20.py` `36c161128a3c6b06` `skeinlab/check20.py` `1e44a021f866c2cb` |

## 7. The texts these rules rest on, and the reviews

Each file below is the text of the sealed Dot delivery, with the two citation fixes of section 8.

| Card | Placed text | SHA-256 | Its review's `OUTPUT_BINDINGS.json` |
|---|---|---|---|
| 0012, the exchange rule | [`handoffs/trackb/EXCHANGE-LEMMA.md`](trackb/EXCHANGE-LEMMA.md) | `364684f05a36c6654486e25a7249fec755872456598ad2acf3735134538ac024` | `f2452de636f3ff4d5a24765b66744b3cbe2888285ddaad8e175368861a82fda5` |
| 0013, the wider exchange rules | [`handoffs/trackb/WIDER-EXCHANGE-LEMMAS.md`](trackb/WIDER-EXCHANGE-LEMMAS.md) | `e0f01f102a5a7e911302530957e9a30766385f97593b5afc3d229335e9c0c296` | `9f251af5cb14fd4086c66442f447983d0c31947ea2f92af76976281fae676e24` |
| 0014, the bounded repair grammar | [`handoffs/trackb/ONE-OBLIGATION-GRAMMAR.md`](trackb/ONE-OBLIGATION-GRAMMAR.md) | `f0cb2b5759138594413a68ebe70c8f5e93cc9d36937b8e6687e78383d14a4d60` | `7e96ee01f377a92408a6970d35b0c285c03f8e7c75ccd7ee0af8b15c39013019` |
| 0015, the forced-edge bounds | [`handoffs/trackb/FORCED-BOUNDS-CERTIFICATE.md`](trackb/FORCED-BOUNDS-CERTIFICATE.md) | `0ef74c3e8b6cab684762f6683e2c3b4170682331dab5122eb2eb57991893036c` | `74502ddb37dfa706c4d35452bb89edea8464df6d53f005f8e4632cd0c8432020` |
| 0016, the certificate pipeline | [`handoffs/trackb/PIPELINE-NOVELTY.md`](trackb/PIPELINE-NOVELTY.md) | `5fbf74a7799871eec72006d0bfb1a79ac01468b3112066f07e54ce8a2520a385` | `67c79d8202922afd9897dc9224c56132850da08d5ebca500084194268b49cf7a` |
| 0020, the obstruction witnesses | [`handoffs/trackb/OBSTRUCTIONS-DEFS.md`](trackb/OBSTRUCTIONS-DEFS.md) | `cf90ea063cd4a71350c8008e8ecf7712398a76fd1d25bbebdfa1c1d2dd4be80c` | `4b3544ccce39b0c7b2193551282a8a20af67df89962aa485a85e41908ee20cdb` |
| 0020, the obstruction witnesses | [`handoffs/trackb/OBSTRUCTIONS-VOCAB.md`](trackb/OBSTRUCTIONS-VOCAB.md) | `49f0ebae7ff71ade0395c52b74011a7a139f32628d8799593ddbf19c99a5063d` |  |
| 0020, the obstruction witnesses | [`handoffs/trackb/OBSTRUCTIONS-WITNESSES.md`](trackb/OBSTRUCTIONS-WITNESSES.md) | `a7a9973082edba5b3d096486ca99d0355795896f5a896e8c37d455fcbfdc6a84` |  |
| 0020, the obstruction witnesses | [`handoffs/trackb/OBSTRUCTIONS-FLOOR.md`](trackb/OBSTRUCTIONS-FLOOR.md) | `8719b6ba3ea854d5890481fa94f5ae2e34732b377f5762d03d507edacc4ad0bd` |  |
| 0020, the obstruction witnesses | [`handoffs/trackb/OBSTRUCTIONS-THREE-WAY.md`](trackb/OBSTRUCTIONS-THREE-WAY.md) | `e2a4dd8695f0e662bc0fa62c8e6b55a3eab0c1d4a2ff0578d055c061894d281e` |  |
| 0020, the obstruction witnesses | [`handoffs/trackb/OBSTRUCTIONS-CONSTRUCTIONS-ALL-PAIRS.md`](trackb/OBSTRUCTIONS-CONSTRUCTIONS-ALL-PAIRS.md) | `2c56c21ae6850d15f1de07dedbbcbecbd99040897f40e782c284b430d5f3934d` |  |
| 0020, the obstruction witnesses | [`handoffs/trackb/OBSTRUCTIONS-CONSTRUCTION-ER.md`](trackb/OBSTRUCTIONS-CONSTRUCTION-ER.md) | `c9eda1601e027d5b4bde88bec3463757b94b7dcc3c53c365e95bf8ab609d8cd1` |  |

**The placed set is a selection.** Card 0020's delivery also holds `CONSTRUCTION-OR.md`, "Two-matrix
optional/required collision at every size n ≥ 7", an INFERENCE-labelled constructive claim. It stayed on the
branch: this note places the texts that section 3's statement or the tests use, and neither names a construction
at every size, so nothing in the statement rests on it. (The landing review's finding F1.)

The review packages and the Dot deliveries are kept outside this repository, in
`C:\Users\grego\.codex\reviews\`. The integration evidence, including the sweep, is
`2026-12-19-CLAUDE-MATH-SKEINLAB-TRACKB-INTEGRATE`.

## 8. Two citation fixes in the placed texts

- `trackb/WIDER-EXCHANGE-LEMMAS.md`: the Observation 1 citation named Kaemawichanurat first; the paper
  *Traceability of connected domination critical graphs* is by Henning, Ananchuen and Kaemawichanurat.
- `trackb/PIPELINE-NOVELTY.md` (review finding F2): the sentence about Applegate, Bixby, Chvatal and Cook, section 6.1,
  said "tours from chained Lin-Kernighan and nearest-neighbor seeds". Section 6.1's nearest-neighbour object is the
  k-nearest-neighbour edge set, not a tour grown from nearest-neighbour steps; the reviewer's fix is to replace
  "nearest-neighbor seeds" with "k-nearest-neighbor edge sets", and the placed sentence now reads "using unions of
  chained Lin-Kernighan tours and k-nearest-neighbor edge sets to inform the candidate edge set".

Both files keep every other byte of the sealed delivery. The sealed deliveries themselves are not edited.
