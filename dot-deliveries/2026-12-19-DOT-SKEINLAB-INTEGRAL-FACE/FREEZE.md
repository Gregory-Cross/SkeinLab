# Card 0046 freeze: forced integral optima

PROPOSED. Test: if edge e satisfies 0035's X2 strict exchange property and the subtour LP face x_e=1 has an integral optimum, then LP_e>OPT. Keep distinct: existence of one integral optimum, all optima integral, and every vertex of the face integral. A tie does not explain an exclusion.

PROPOSED panel. For each n=7,8,9: 12 matrices of independent integer weights uniform 0..5; 12 uniform 0..25; 12 metric matrices from Manhattan distances of n distinct grid points in [0,9]^2; Python Random seed 4607, cohort order as listed, lexicographic edges. Zero and ties are intentional in first two cohorts. Score only fully checked X2 instances; use full anchored tour enumeration or an independent existing exact subset DP, and require strict rational LP comparisons with replayed primal and dual witnesses. Record unresolved in the denominator; an integral primal at optimum proves existence, a fractional primal alone never proves absence. Classify absence of integral optimum by exact value below the exhaustive forced tour optimum. Cap 60 seconds per matrix, report distinct coverage and failures. No changes to 0038 branch; only errata on this branch.

SOURCE. Read pinned 0035 X2 definition and 0038 review claims; no novel general solver construction. Computational panel not generated before this freeze.
