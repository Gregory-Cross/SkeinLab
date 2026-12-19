# Card 0025 generation parameters

**SOURCE.** Exact code and release lock are the replay authority. Each row describes the deterministic index-based parameter sweep; this is not a sweep selected from label statistics.

| Family | Frozen parameter sweep |
|---|---|
| uniform | uniform integer plane of side 80/160/320/640 |
| clustered | 2/3/4/6 cluster centres on radius 110 with Gaussian sigma 3/9/18 |
| gaussian | 2/3/5 overlapping centres, radius 9/18/27 and sigma 18/28/42 |
| grid | grid spacing 18/30/48, uniform coordinate jitter .10/.23/.39 times spacing |
| circle | independent angles, circle radii 40/90/180/320 and contrasts to equally spaced jittered angles |
| sphere | sphere radii 80/160/320 and z density uniform/equatorial/polar, great-circle lengths |
| torus | flat wrapped-square side 80/160/320 using Euclidean shortest periodic separations |
| road | exact shortest paths on planar integer lattice with random road deletion p=0,.18,.38,.55, contiguous retained spanning scaffold |
| obstacle | planar Euclidean integer-ceil visibility paths around open rectangle half-width 12/24/36 and half-height 25/40/70 |
| drill | anisotropic 12x10 drilling lattice with spindle factors (2,3)/(3,1)/(1,4)/(5,2) and positional jitter 0/1/2 |
| metric | shortest paths of positive random weights with density .35/.55/.75/1 and a guaranteed connecting ring |
| nonmetric | independent integer draws from uniform 80/240, bimodal, and heavy-tail-like integer mixture |
| kalmanson | weighted chord cuts of circular intervals; n/2n/3n cuts, weights 1..4, additive base 1, then edge perturbations 0/±1/±3/±7 |
| supnick | squared differences of increasing integer positions, gap limits 2/4/8/16, then edge perturbations 0/±1/±3/±7 |
| tie-rich | independent edge cost uniform 1..2/3/4/5 |
| annulus | positive radial thickness, tilted with uniform radius, uniform area or bimodal ring; inner-radius ratios .28/.43/.64 |
| checkerboard | balanced two colours, preferred within/between alternation, 2/3/4 bands, expensive edge surcharges 12/24/48 |

**SOURCE.** Costs are complete, symmetric nonnegative integers, with labelled vertices shuffled using the same tagged per-case RNG. Plane and sphere costs use the stated rounding; corresponding planar coordinates, if exposed, are native chart data and never inferred from labels. Road and obstacle instances are graph shortest-path metrics, not direct Euclidean costs. The binary {1,2} tied subdomain permits exact 0020 V1 only after tight opt=n is independently verified. Identifiers and conservative sorted-row fingerprints bind input data; a fingerprint is a dedup screen, not a test of graph isomorphism.

**INFERENCE.** Circular interval cut costs satisfy both Kalmanson row inequalities in the circular generation order; nonnegative weighted sums preserve them. For consecutive coordinate gaps a,b,c≥0 in the monotone ordering, the three opposing-pair sums for the squared-difference Supnick base are a²+c², (a+b)²+(b+c)², (a+b+c)²+b². Their successive differences are 2b(a+b+c) and 2ac, so the unperturbed ordered base satisfies A≤B≤Q. Index-based perturbation and shuffled labels may destroy these named-order properties; no shortcut is used to label the study.
