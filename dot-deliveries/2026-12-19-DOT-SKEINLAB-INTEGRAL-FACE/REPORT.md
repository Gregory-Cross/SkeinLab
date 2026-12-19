# Card 0046: exact forced LP where an integral optimum exists

**Verdict: PROVED.** For the strict X2 predicate, even one integral forced-LP optimum suffices for LP_e > OPT. The entire forced face need not be integral, and the solver need not return an integral point. The frozen panel checked all 1,416 X2 edge instances in 108 distinct matrices: every comparison was strict. No unresolved certificates.

## Frozen panel

SOURCE. All three cohorts at every size contained 12 matrices. Counts are edge instances, not independent instances; “exists” means an integral forced optimum exists. A counted LP value has independently replayed exact primal and dual witnesses. The separately enumerated forced tour minimum determines the existence classification by equality, not by the shape of the solver’s proposed point.

| n | Panel | X2 edges | Integral optimum exists | No integral optimum |
|:---:|---|---:|---:|---:|
|7|0–5|120|118|2|
|7|0–25|127|123|4|
|7|Manhattan|108|106|2|
|8|0–5|137|133|4|
|8|0–25|178|171|7|
|8|Manhattan|149|147|2|
|9|0–5|184|169|15|
|9|0–25|229|207|22|
|9|Manhattan|184|169|15|
|**Total**||**1,416**|**1,343**|**73**|

SOURCE. All 108 matrices have at least one X2 edge. The minimum certified LP_e−OPT margin on these edges is 1. The 73 without any integral forced optimum still satisfied the strict comparison; the hypothesis is sufficient, not necessary. In 35 instances a supplied primal is fractional at equality with the integral forced tour value. That count is about supplied primals, not all fractional optimal vertices.

SOURCE. Separation inside the frozen panel, n=7, 0–5 draw 3 (zero-based), e=36, lexicographic costs [5,1,0,5,5,5,4,0,3,2,5,3,0,4,4,0,2,5,2,1,2]. Unique global value OPT=6; LP_e=OPT_e=13. A forced optimal tour is 02415630. A co-optimal fractional vertex has half edges in triangles 013 and 456, ones at 02,15,24,36, zero elsewhere. Fix all its 0 and 1 entries to their active bounds. The degree equations determine the other six entries uniquely on the two triangles. The resulting singleton face proves it is a fractional vertex, not merely an optimal mixture of tours.

SOURCE. Proposal generation used an established LP package only to find candidates. Replay uses the original costs, exhaustive marked-tour enumeration and exact rational constraints, without that solver. Generation took 9.904 seconds, max 0.776 seconds per matrix, within the freeze. The first standalone replay hit a tuple/List representation mismatch; normalization fixed serialization only and replayed the unchanged certificate tape. Use the archived source and panel for replay.

INFERENCE. Do not infer from this small panel that every X2 edge has a strict bound without the hypothesis. The standing six-city counterexample remains; see ERRATA-0038.md.
