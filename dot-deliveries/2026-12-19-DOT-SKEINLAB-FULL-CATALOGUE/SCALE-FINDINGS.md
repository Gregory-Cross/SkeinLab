# Scale diagnostics (not a prediction study)

**SOURCE.** Each of the nine original 0019 sizes (50, 75, 100, 150, 200, 250, 300, 350, 400) has one candidate from each of five old families. All 45 retained their announced sizes. Public data [SCALE-COVERAGE.csv](logs/SCALE-COVERAGE.csv) lists each size/family separately, including timeouts. Card 0019 authored the original comparable family generator.

**SOURCE.** Under a 6-second per-reference cap, 36/45 produced a normally terminated external optimum and 9 timed out. The available cheap checked root bound did not equal the feasible incumbent in any scale case. Among 144 bounded forced/forbidden conditional solves (2 seconds each), 122 reported optimum normally and 22 timed out. Feasibility, exact input price, membership restriction and tie witnesses are independently checked; the external solver branch proof is not independently replayed.

**SOURCE.** After bounded work: 5,135 excluded; 5 optional; 56 required; 1,279,179 underdetermined at the E/O/R resolution. Of the last group, 6,464 are known to lie on a returned reference optimum, but lack a required/optional decision. The corrected count sums unknown labels **on** those exact reference rings. It does not use the locked driver's undercount-prone aggregate that additionally subtracted off-reference positives. No reference edge was excluded.

**INFERENCE.** These are timings and coverage, not a scale generalization result. The old 0017 feature path is deliberately cap-unavailable above 64 and old 0018 above 200; the largest cases still exercise 0019 advisory fits and many whole graph blocks. No scale case affected any trained coefficient, model choice, gate or small-n score.
