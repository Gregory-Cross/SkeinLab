# Card 0028 independent enumeration (a) and Jack seat R1

The only upstream scientific input to these implementations was the card's locked
`THEORY.md`. The enumerator and Jack construction were written in this seat.
Neither code path enumerates power sums via a contents product, invokes an
existing production builder, or uses a rank target.

## Reproduction

From this directory with a C++17 compiler and Python >= 3.10:

```sh
set -euo pipefail
g++ -std=c++17 -O2 -Wall -Wextra -Werror -pedantic enumerate.cpp -o enumerate
./enumerate out | tee enumeration.log
python -B zonal.py --out r1 --orbits out | tee spectral.log
```

`out/orbit-tN.json` contains `t`, the decreasing partitions of N/2 in ascending
lexicographic order, and the full unnormalized quotient matrix Q. The row is an
input representative, the column a target orbit, not a normalized coordinate.
Enumeration checks half-component partitions, orbit sizes, identity row, row
sums and weighted symmetry. At widths 4,6,8,10, separately generated perfect
matchings feed a union-by-size connectivity kernel, different from the
quotient's alternating walk. The resulting *full* adjacency is saved row-major
with one unsigned byte per entry (`adjacency-tN.u8`), with ordering, matching
partner arrays and bucket indices in `full-tN.json`. All rows' bucket vectors
are compared against Q; diagonal and symmetry are also checked.

R1 uses exact fraction arithmetic; monomial expansions sum partition-lattice
Möbius coefficients over set partitions of distinct exponent positions.
Gram–Schmidt in ascending lexicographic order produces a dominance-triangular
and orthogonal Jack basis at alpha=2; those properties and p_(1^m)=1 are
checked. The eigenvalue is read from the p_(m) coefficient because the identity
row is supported on orbit (m) and the quotient entry equals that orbit's
valency, which cancels the valency in the spherical transform. With a supplied
Q, R1 additionally checks all coordinates of every labeled Qω=θω. Hook
dimensions, the total dimension, and the first two adjacency moments are
checked as well. `r1/r1-tN.json` lists normalized power-sum coefficients ordered
as above, eigenvalues, hook dimensions, and the weighted rank. Preliminary
t16–20 records without Q do not imply that the full matrix equation was tested.

The t16 extension source is the same as `enumerate.cpp` except for its LIMIT
and run-width bounds. The t18 extension keeps the same walk, generating and
flushing a complete slab for every fixed partner of vertex 0, which bounds
memory while retaining exact exhaustive coverage. Reproduce and add quotient
files as follows:

```sh
g++ -std=c++17 -O2 -Wall -Wextra -Werror -pedantic enumerate_t16.cpp -o enumerate_t16
./enumerate_t16 extra
python -B zonal.py --out r1-t16-exact --orbits extra --require-q --widths 16
g++ -std=c++17 -O2 -Wall -Wextra -Werror -pedantic enumerate_t18.cpp -o enumerate_t18
./enumerate_t18 extra18
python -B zonal.py --out r1-t18-exact --orbits extra18 --require-q --widths 18
```

To use separately computed quotient matrices, provide their containing
directory as a repeatable `--orbits` argument. If two supplied quotients exist
for one width, their exact equality is checked before using the quotient:

```sh
python -B zonal.py --out verified-r1 --orbits out --orbits extra --orbits extra18 \
  --orbits FORMULA_DIR --require-q
```
