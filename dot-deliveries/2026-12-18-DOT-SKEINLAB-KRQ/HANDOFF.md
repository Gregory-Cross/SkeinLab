# Card 0006 handoff

**Status: PASS on the card's prototype scope.** Both exact quotient constructions agree through t = 18; all nine rank predictions match. No changes applied to SkeinLab's stage, gate, claims or held-out log.

**SOURCE.** The public input pin is in INPUT_BINDINGS.json. The owner substituted the committed README for the working-tree README, which was mid-edit; all other specified Windows hashes matched. The two new modules and targeted tests are under postimage/. The exact per-size offered inputs, checked results, pre-run predictions and timings are under logs/. Author runs used Python's standard library under a 1 GiB address-space limit in cloud scratch.

**INFERENCE.** The quotient is exact on the rooted invariant subspace. The full group's transitivity, not the rank of the compressed matrix, supplies the full kernel dimension. The numerics confirm known CLN values independently of using CLN in the checker. No novelty claim for the ranks or orbit classification.

**NOT RUN.** No whole repository suite, Windows build/run, full-size H_12 or larger full-matrix replay, project integration, or new project held-out look. They are not needed for this prototype's local checks.

Lessons: Bind the trace to the singleton orbit and original population; a correct small quotient with the wrong normalization can give the wrong answer to the full-rank question.

New ideas: PROPOSED, for a later SkeinLab card: use the same rooted quotient and checked annihilator to extract full rational eigenvalue multiplicities from exact spectral projectors, rather than constructing larger dense matrices.

**Needs Claude A / Claude Math:** Arrange the project's independent source and proof review before applying postimages. If integrated, bind the new checker and lemma and freeze separate predictions before a project look. Do not reuse this author's runs as project acceptance.
