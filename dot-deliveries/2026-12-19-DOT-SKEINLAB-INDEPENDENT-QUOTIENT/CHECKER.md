# Independent labeled spectral checker

`checker.py` uses Python's standard library and exact rational arithmetic.
It does not construct the matching-connectivity quotient, solve its
eigenproblem, orthogonalize a basis, or use any contents-product formula.

## Input and replay

One JSON object with fields:

- `m`: positive integer (the original matching has `2*m` endpoints).
- `quotient`: raw, unnormalized, nonnegative integer matrix. Rows and columns
  are in ascending lexicographic order on decreasing partitions of `m`.
- `rows`: one object per such partition, in any order. Each object has
  `shape` (a decreasing list of positive integers), `coefficients` (the
  labeled zonal's power-sum coefficients in the same column order, encoded
  as JSON integers or exact strings such as `"-3/2"`), `eigenvalue`
  (integer), and `dimension` (positive integer).
- `rank`: the claimed dimension-weighted rank (integer).

Additional metadata is not interpreted. Duplicate JSON keys are refused.

    python -B checker.py CERT.json
    python -B -m unittest discover -s . -p test_checker.py -v
    python -B checker.py CERT_WITH_COINCIDENCE.json --mutation-tests

The first command verifies every condition, returning a JSON pass summary or
a nonzero exit with the first refusal. The third runs all checks on the genuine
base and then three checker-sensitivity controls on private copies:

1. Change one nonzero eigenvalue, preserving rank support.
2. Move one unit of dimension between two labels in the same support class,
   preserving both the dimension total and the reported rank.
3. Swap only the power-sum vectors of two labels with the same eigenvalue.
   Neither shape, eigenvalue, dimension, nor the vector multiset changes.

Each control requires the full checker to refuse at the targeted condition
and the checker with *only* that condition omitted to accept. There is no CLI
flag for disabling a condition in ordinary verification. The collision
control needs a base with a repeated eigenvalue; the small handmade unit bases
alone do not exercise that control.

## Why the checks identify labels

The coefficient of `m_tau` in `p_mu` is the number of partitions of the
**labeled** positions of `mu` into blocks with multiset of sums `tau`,
times the factorial of the multiplicity of each repeated exponent in
`tau`, multiplied over exponents. The checker builds this positive map
directly. After processing a position, it may start a new block or add
to an existing block, with multiplicity for equal current totals. This
counts all choices of actual blocks even though the state is only their
sorted totals. The factorials assign those blocks to the corresponding
indices of a fixed target monomial.

Each supplied vector must have its own nonzero leading monomial,
support only on partitions at or below its label in dominance, first
power-sum coefficient 1, and pairwise orthogonality for the alpha=2
power-sum inner product. Any total order extending dominance makes the
preceding vectors a triangular basis of the earlier span; orthogonality
in the next enlarged span determines a one-dimensional line, and
normalization chooses its unique vector. Thus the test assigns
the mathematical zonal label even when the quotient's eigenvalues
coincide. Normalized coefficients divided by orbit sizes give the exact
candidate spherical vector. The checker verifies the eigen-equation at
every quotient row. Since a rational eigenvalue of an integer matrix is
an integer, the required integer format does not exclude a rational
eigenvalue from this normalized basis.

Hook dimensions, the sum of *all* dimensions, and the sum on nonzero
eigenvalue labels are checked separately. The full matching-space rank
conclusion uses the multiplicity-free representation decomposition and
spherical transform from the theory lock. The checker also verifies
quotient dimensions, nonnegativity, identity row, row sums, and weighted
reversal, but does **not** thereby establish that the raw quotient was
computed from the intended matchings. That is a separate provenance
and cross-check obligation.
