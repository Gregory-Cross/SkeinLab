# Grid cuts: the one-dimensional loss depends on which rows are counted

**FINITE RESULT.** At each of the five selected cuts in the unmodified four-column grids, raw prefix rank is full, the inherited necessary feasibility screens reduce it by one, and genuine completion leaves one prefix descriptor and rank one. The one-missing-coordinate pattern holds for the screened observation only. On genuinely completable rows the first break already occurs at **t=6**, nullity three; on raw rows it also already differs at **t=6**, nullity zero.

| t | Prefix side decision nodes | Prefix concrete covers | Prefix descriptors | Raw CKN rank | Screened descriptors | Screened CKN rank | True descriptors / rank | True CKN right-nullity | Suffix nodes / covers | Screened right-kernel generator (hex) |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|:--|
| 6 | 215 | 43 | 5 | 4 | 3 | 3 | 1 / 1 | 3 | 6 / 1 | 6 |
| 8 | 965 | 189 | 13 | 8 | 8 | 7 | 1 / 1 | 7 | 9 / 1 | e8 |
| 10 | 4,216 | 826 | 34 | 16 | 21 | 15 | 1 / 1 | 15 | 12 / 1 | 6880 |
| 12 | 18,280 | 3,606 | 89 | 32 | 55 | 31 | 1 / 1 | 31 | 15 / 1 | e8808000 |
| 14 | 79,242 | 15,741 | 233 | 64 | 144 | 63 | 1 / 1 | 63 | 18 / 1 | 6880800080000000 |

All ten side enumerations exhausted under their frozen caps (10 million decision nodes per side). The t=14 selected geometry is identical to the committed 0031 input, and its c,p,k,D survivor count/rank recover 144 / 63. The rejected prefix descriptors all fail precisely the possible-connectivity check (counts: 2, 5, 13, 34, 89); none fail the earlier capacity/static-parity checks, or the later positive-demand parity check. Across these five cuts the counts of concrete prefix covers compatible with the unique suffix are 10, 20, 40, 80, 160. None of these numeric patterns are asserted to continue beyond the panel.

## Why suffix rank collapses here

Let t denote the number of grid rows and write the vertex in column c and row r as ct+r, with columns and rows numbered from zero. At every chosen event in this panel the reserved edge is (0,1), and the boundary is {0,1} ∪ {2t+3,...,3t−1} ∪ {3t+2}. The future edges are the spokes (2t+r,3t+r), r=3,...,t−1, and the path edges (3t+r,3t+r+1), r=2,...,t−2. The future degree quota of every non-anchor boundary vertex is one, and every one has only one future edge, so all these edges are forced. Vertex 3t+3 then has degree two through the spoke and the first path edge, forbidding its next path edge. Each of 3t+4 through 4t−1 still needs one edge, and their even path has a unique perfect matching by peeling leaves. Thus there is one concrete suffix cover, adding the reserved edge as one of its boundary-to-boundary paths. The direct proof applies whenever this geometry and degree profile occur, not whenever the selector is run on any larger or different grid.

A prefix and suffix give a tour exactly when their matching layers form one alternating cycle: each side is a spanning set of vertex-disjoint paths on its region with endpoints exactly the common boundary, the interior regions are disjoint, and degrees add to two. Contracting side paths preserves the component structure, including a pair of parallel descriptor edges if both sides connect the same two endpoints. Thus a suffix matching determines which prefixes complete, but cannot by itself guarantee only one prefix descriptor completes. For this latter statement the exhaustive prefix census and directly checked compatibility are the evidence. The actual prefix-by-suffix matrix in this panel has one column, rank one and right-nullity zero. It is **not** the CKN-coordinate matrix on the completable row set, whose right-nullity is 2^(t/2−1)−1.

## Exhaustivity and kernel certificate

At each side node, an undecided vertex of remaining demand one or two is selected deterministically. All choices of exactly that number of incident edges to other positive-demand vertices are recursively tried; in a feasible completion its incident set is exactly one such choice. Revisiting a selected edge is impossible (the selecting vertex's demand is then zero). A cycle in selected path edges cannot disappear, so rejecting choices that create one cannot lose a legal side forest. Only side-owned edges can be selected; a separate path walk checks vertex quotas and absence of cyclic islands at each leaf. At a complete quota state every required vertex lies on a boundary-to-boundary path, and each path descriptor is counted once with a concrete witness, retaining the multiplicity of concrete covers. No cost, relaxation, optimum, objective, source solver or CKN rank influences stage selection or branch order.

CKN columns use ascending global boundary vertex IDs and bit orientation exactly as 0031. JSON kernel values are integer bit vectors written in hexadecimal, with bit i referring to column i. The computed basis uses one free column per vector and solves pivot equations backwards, so the vectors are independent and orthogonal to every observed row; dimension is number of columns minus rank. The full kernel bases for raw, screened, genuinely completable, suffix-projected, and restricted matrices are in out/summary.json. Explicit CKN columns, every distinct descriptor, concrete cover, multiplicity, screening result and first compatible suffix index are recorded by width in out/tNN-descriptors.json. Each geometry is recorded in out/tNN-cut.json. run.log records each run and side timing in UTC; tests.log verifies eight checks, including brute force of a tiny enumerator case and equality of **all** emitted CKN rows with 0031's independent alternate matching traversal.

Replay the frozen case with:

    python -B cut34.py --marker /tmp/d34/FREEZE_OK --out out --prior /tmp/d34/repo/dot-deliveries/2026-12-19-DOT-SKEINLAB-WIDE-BOUNDARY/logs/inputs-t14.json
    python -B test_cut34.py -v

Both commands were run only after the verified prospective freeze marker existed. The fixed marker governs authorized initial measurement; a reader replay can pass its own explicit marker path to the census script.
