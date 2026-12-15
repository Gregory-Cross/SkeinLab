"""SkeinLab prototype, Track A (gluing algebras).

Vocabulary used across the package (defined once here, in mathematical words):

- boundaried graph: a finite simple graph on vertices 0..n-1 whose first k vertices are
  labelled 1..k (the boundary); the rest are unlabelled (the interior).
- gluing: disjoint union of two boundaried graphs with the same k, then identifying boundary
  vertex i of one with boundary vertex i of the other; the result is a multigraph (parallel
  edges are kept, never merged) whose boundary labels are then forgotten.
- census: a finite list of boundaried graphs, one per isomorphism class (isomorphisms fix
  every boundary label), with a record of how it was produced.
- table: for a graph parameter f and a census C, the square matrix T[G][H] = f(glue(G, H)).
- claim: a JSON record of a statement, its scope, its kind and its evidence (PLAN.md section 5).

No module here uses floating point; tests/test_float_guard.py enforces it.
"""
