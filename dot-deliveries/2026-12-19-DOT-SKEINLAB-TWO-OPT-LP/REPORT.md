# Card 0038: minimum counterexample found

**REFUTED at n=6, the minimum size for Card 0035's X2 definition.** The explicit integer metric has forced subtour LP **47**, unrestricted optimum **48**, and forced tour optimum **49**. All 24 tours containing the target have a strict 2-opt improvement, though some improvements retain that edge.

The stronger condition, a strict 2-opt move deleting the target from every tour through it, also fails to imply LP exclusion: an eight-city integer metric gives forced LP **37½**, OPT **38**, forced tour optimum **39**, and direct target deletion in all **720** target-containing tours.

The 38 historical random 3-opt positive controls replayed exactly. The six frozen 2-opt replay points passed, as did 317 additional regenerated points. These samples do not contradict the explicit counterexamples and do not replay the original private X2 tape.

See PROOF.md for both constructions, the independent proof of the n≤5 lower boundary, rational evidence, and replay limits. This is author evidence for SkeinRev, not integration or a novelty claim.
