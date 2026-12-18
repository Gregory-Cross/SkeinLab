# SkeinLab prototype

SkeinLab is the long-term research aim of [Loom](https://github.com/Gregory-Cross/LoomLang), an unfinished research language. Loom's design describes it as "the lab, a client of the SRE. It seeks mathematical signals and connections for hard problems. A fit can have value in its own right."

This repository is a small, standalone prototype of that idea. It does not use the Loom compiler. It tests one question on small, fully checkable cases: given tables of exact answers about small objects, can a program find structure nobody put in, and report it honestly, with its scope and evidence?

**Status:** milestones A0 to A6 are built (2026-12-15).
- A0 is the skeleton: the census, the claim store, the status reader, the held-out protocol and the report.
- A1 is the gluing tables, with exact ranks. Each rank is certified twice and re-checked by separate code.

A2 adds three things:
- a discovery basis for each table, with exact coordinate vectors;
- the gluing algebras, with closure checked exactly;
- witness pairs showing that storing only a piece's count is not enough.

The **first genuinely held-out test** comes with the A2 review fixes. For each k, 150 new 6-vertex pieces are generated only after the prediction is frozen. On these new pieces, the nine structured parameters predicted every pair exactly: 0 failures in about 2.6 million exact checks. So no new rank appeared for those pieces at any k ≤ 4. The random control failed every pair. An independent review of the checkers found no blocking or important problem left.

A3 searches for exact linear identities among local edits of a graph: deleting an edge, contracting it, deleting its ends, and so on. It searched all graphs up to 6 vertices with no identity coded in, and found:
- **Colourings (q = 2, 3, 4):** deletion–contraction, which was the finish check. It passed.
- **Spanning trees** (with parallel edges kept) and **acyclic orientations** (with parallel edges merged): deletion–contraction.
- **Matchings:** the usual edge recurrence.
- **Independent sets, perfect matchings and Hamiltonian cycles:** short identities. Each has an elementary proof, written in the A3 handoff.
- **The random control:** none.

Every identity was frozen as a conjecture, then held on 300 new 7-vertex instances generated only after freezing. A planted false identity held on every graph up to 6 vertices and was refused by the held-out check. All of these are known or elementary facts, rediscovered from tables alone. None is claimed as new.

The A3 identities were later checked on every 7-vertex instance, all 24,416 of them, with no failures.

A4 is the control closest to the travelling salesman problem. Cygan, Kratsch and Nederlof (STOC 2013) showed that the "matchings connectivity matrix" H_t, which records when two perfect matchings form one Hamiltonian cycle, has rank 2^(t/2−1) over GF(2). That small rank is what makes their Hamiltonicity algorithm fast. Here the program built H_t from its definition for t = 4, 6, 8 and 10, which gives 3, 15, 105 and 945 matchings. Its certified GF(2) ranks are 2, 4, 8 and 16, as the paper says. Over ℚ, the same matrices have full rank. The basis it found is printed in the report.

A5 asks which ranks stay put as the pieces grow. It built tables from pieces with up to 3 interior vertices. Between the two largest sizes, no rank grew for any of the nine structured counts, and 150 new, larger pieces per k checked after freezing gave 0 failures. The random control failed every check.

Three findings stand out:
- **Spanning trees** give ranks 1, 2, 5 and 14 for k = 1 to 4. These are the Catalan numbers, not the Bell numbers (1, 2, 5, 15).
  - A short count of the boundary partitions that two spanning forests can join into one tree bounds the rank above by 1, 2, 5, 14, 42 and 132 for k = 1 to 6. That is the coordinator's INFERENCE, computed by separate code.
  - So 14 is exact at k = 4. This is very likely already known, and it awaits a literature check.
- **Hamiltonian cycles** stay at 29 for k = 4.
- **The mod-2 Hamiltonian table** reproduces the A4 ranks, and the A4 basis appears in it.

At k = 3 and 4, the largest census leaves out boundary edges on its top layer, for reasons of time. Those ranks are still lower bounds.

A6 is the first step aimed at results that may be new. Its three targets were chosen by the owner after a short literature check. For each count, the program builds a finite "state matrix" W. W describes how a partial structure can cross the boundary, and its rank bounds the connection rank from above. Realisable pieces then bound the rank from below. Where the two bounds meet, the rank is exact.

Every exact rank below rests on a "factorisation lemma" for its count: a hand proof that the count of a glued graph factors through W. The lemmas, and the A6 results, have been independently reviewed (REVIEW-A6, then REVIEW-A6-R1 for the later perfect-code result). Each lemma, and the every-k realisability argument, is stored as a `proof` claim. It reads yes only while its named review binds the exact proof text and the source and values of the definitions it is about (REVIEW-A6-R2 and -R3). Since card S1-R4 it also binds its stage's code version and the files the stage read. No review has read those yet, so for now these proofs, and the exact ranks that rest on them, read unknown, pending the next review. A stored reading holds as of the run that wrote it; `python run_all.py --check` reads every proof again against the code, files and reviews on disk now (card S1-R5). A literature check beyond abstracts found none of the sequences below published as connection ranks, but novelty is not established. All values hold for this convention: simple pieces, with parallel edges counted as distinct.

**Candidates:**
- **Hamiltonian cycles:** exact ranks over ℚ of 2, 3, 8, 29, 112 and 437 for k = 1 to 6. This says the standard boundary-state space is already minimal over ℚ, which may be known. Over GF(2) the ranks are 2, 3, 8, 28, 102 and 366, which follows from Cygan, Kratsch and Nederlof's rank of H_t. That row is a literature comparison, not a new result.
- **Maximal independent sets:** 3^k for every k, by hand proof. Certified for k = 1 to 5.
- **Perfect codes:** 3, 11, 48, 241 and 1358 for k = 1 to 5, certified over ℚ and GF(2). Small "gadget" pieces realise every boundary state, so the rank equals the number of states for every k (hand proof, reviewed). That number is OEIS A367874, with exponential generating function exp(x(2+e^x)). It grows faster than c^k for every c.

The identity search found no new identities for these counts. On 100 new, larger pieces per k, checked after freezing, there were 0 failures. The random control fails the check of W at every k.

**Track B, first milestone (B1).** B1 gives a baseline of exact answers for 945 small travelling-salesman instances. They come in eight families plus hard and tie-rich cases, at n = 4 to 60, and none repeats another up to relabelling.
- Up to n = 15 every optimum is exact, and the optimal tours are listed: all of them, except on a few tie-rich instances where the list stops at 10,000 tours and says so.
- Up to n = 12 every edge gets two costs: the best tour that uses it, and the best tour that avoids it.
- Every bound carries a certificate, re-checked in exact rational arithmetic (dynamic-program potentials, subtour-LP duals, 1-trees).
- Larger instances report the gap between their best tour and their best bound.

The lemmas that make those checkers sound are in [handoffs/B1-LEMMAS.md](handoffs/B1-LEMMAS.md). An independent review cleared them, and each lemma claim is bound to the exact text and checker source that review read: if either changes, the lemma and every bound that rests on it read unknown again, at once in the live reading (`python run_all.py --check`) and in `results/` from the next run. Since card S1-R4 each lemma also binds the stage's code version and the files it read. No review has read those yet, so for now the lemmas, and the bounds that rest on them, read unknown, pending the next review. `results/UNKNOWNS.json.gz` lists every open statement.

`python run_all.py` rebuilds every result in about 80 minutes, and [results/REPORT.md](results/REPORT.md) shows them. See [PLAN.md](PLAN.md) for what comes next, and the notes in [handoffs/](handoffs/) for details.

**First finish check: passed.** The certified ranks of the q-colouring tables equal the number of partitions of the k boundary vertices into at most q blocks, for q = 2, 3, 4 and k = 1 to 4. That is the value theory predicts. Each rank is exact for its finite table. A finite table only bounds the true connection rank from below.

## Running it

Python 3 with the standard library only (tested on Python 3.14):

    python run_all.py                          # about 80 minutes; writes results/
    python run_all.py --stage B1               # one stage and the ones after it, reusing hash-checked outputs
    python run_all.py --check                  # the live reading of results/: is each stored proof still reviewed?
    python -m unittest discover -s tests       # 417 tests

## Two tracks

- **Track A: gluing algebras.** Small graphs with marked boundary vertices are glued in pairs. For each gluing the program tabulates a count, such as proper colourings, matchings or Hamiltonian cycles. It then finds each table's exact rank, a basis, and identities, all with checkable certificates. First it must rediscover known results from the tables alone; only then is it pointed at cases whose algebra is not in the literature. This is Loom's proposed "counting demonstration".
- **Track B: fits that reveal.** Small travelling-salesman instances are solved exactly (B1) and then fitted to richer structures: embeddings, tree metrics and curves (B2 onward). The program then looks for signals in where a fit and the problem disagree. A fit need not be cheaper, or even exact, to be worth finding.

## Ground rules

- **Proposers are untrusted, and checkers are small and exact.** Searches and fits only propose; no code uses floating point, fits included (they are integer fixed-point). Every claim is re-checked with exact integer or rational arithmetic.
- **Every result is a claim.** A claim records its statement, its scope (the census it was found on), its kind and its evidence. Its status is *yes*, *no*, *unknown* or *conflict*, worked out when asked. Running out of budget gives *unknown*, never *no*. The store is `results/claims.jsonl` for Track A and `results/claims/<stage>.jsonl` for each Track B stage, read in stage order as one store.
- **No claim reaches beyond its census without a proof.** An identity found on small graphs is reported as a conjecture.
- **Held-out data gets one look.** Candidate signals are frozen before the held-out set is examined, and the look is logged.
- **Rerunnable.** One command rebuilds every result from scratch.
- **Evidence is bound to what ran.** A claim's code version hashes the project's source bytes as the process loaded them, and names the Python interpreter, whose own files are not hashed, with its hash seed and optimisation level; `run_all.py` always runs with hash seed 0 and no optimisation, starting itself again that way if needed. Each Track B stage runs in an interpreter of its own and its version covers only the files it can import, so an edit elsewhere cannot reach it. A stage reads files only through the project's recorded reads: the code checks refuse every other way of looking at a file in the code a stage runs, and a run that opens a project file some other way while a stage computes is refused. A proof is written *yes* only when its stage's code version and the files the stage has read match what its review read (recorded in `reviews/gate.json`). What `results/` stores holds as of the run that wrote it: `python run_all.py --check` is the live reading, which checks every stored proof again against the code, the files and `reviews/gate.json` as they are now, so after any edit a proof reads *unknown* there at once (and in `results/` from the next run) until it is reviewed again. It first verifies the whole tree (every stage named in order, the last included, and every stored line accounted for) and builds its report from those same verified lines, so a tree that has lost part of its record is refused, not read in part; a proof whose evidence cannot be read now reads *unknown* with the reason, and `--report` refuses a destination inside `results/`, beside it or inside the repository (card S1-R6), or wherever a link or junction inside them leads (card S1-R7), and it is refused whenever that cannot be established, by a listing that fails or a walk that reaches its bound (card S1-R8). Names in the code a stage runs are judged by what they denote, so an alias of a refused way to look at a file is refused too, also when a class body reads it before binding the same name (card S1-R7) or a comprehension reads it in the index of a target, whatever names nested scopes there bind (cards S1-R8, S1-R9), and wherever the compiled code reads the name from the module (card S1-R10; card S1-R11: by an allow-list of this Python's instructions, with only the exact command-line entry and housekeeping bodies exempt; card S1-R12: and only while no decorator, value or second binding can reach those bodies; card S1-R13: attributes refused by family as well as by name, in every spelling, dotted or a class pattern's keyword, and checked again on the compiled code), and a data file under `reviews/` is bound like any other: only the gate's own reads of `reviews/gate.json` and the reviews it names are kept apart. A stage is reused only when its record of the files it read, or found missing, is complete and they are unchanged. One run at a time may write `results/`, and it replaces the folder only when every stage has finished and a last check, after the report, finds every file read, every code file and every proof's review entry as the stages found them. These checks guard against accidental drift: a file saved mid-run, two runs at once, a stale cache, a shadowed module. They do not guard against a hostile author, who could edit the checkers too; review of the checkers covers that (see [PLAN.md](PLAN.md), section 5).

## License

MIT. See [LICENSE](LICENSE).
