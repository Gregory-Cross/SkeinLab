# External solver build and scope

**SOURCE.** Academic/research source-only use. The primary [Concorde 03.12.19 release page](https://www.math.uwaterloo.ca/tsp/concorde/downloads/downloads.htm) and [QSopt_ex 2.6 (090408) release page](https://www.math.uwaterloo.ca/~bico/qsopt/ex/) were read 2026-12-19 UTC. Direct official downloads and manifest checks:

| Input | SHA-256 |
|---|---|
| [co031219.tgz](https://www.math.uwaterloo.ca/tsp/concorde/downloads/codes/src/co031219.tgz) | `c3650a59c8d57e0a00e81c1288b994a99c5aa03e5d96a314834c2d8f9505c724` |
| [QSex090408.tgz](https://www.math.uwaterloo.ca/~bico/qsopt/ex/QSex090408.tgz) | `5949c65a8528fc170371d6f99461280f79313da91b1bc6d71d792c51601fa6bb` |
| Card 0018 `author/build-solver18.sh.txt` | `77d24eb87dcbc1e42589236f03e14dadec6b86f5758c410e586c97a71bc5ae1c` |

The recipe matches the public 0018 delivery's binding and performs its own pre-extraction integrity check. Both archive digests match card 0019's TOOLS.md. Repo source, downloaded archives, and compiled binaries are not published as a new delivery. No system package installation or owner-PC execution. Exact pinned recipe, without changes: GCC 14.2.0 / GNU Make 4.4.1 / GNU ld 2.44, GMP 6.3.0, Linux 6.18.64 x86-64. Low-priority one-core build to reduce overlap.

**INFERENCE.** Concorde uses the QSopt_ex double API during LP steps; this is not a rational LP replay or an independently verified Concorde branch tree. Independent tour repricing checks feasibility and the claimed integer objective. A normal return with an explicit exact optimum is external solver evidence. Restricted-support no-tour declarations rely on the pinned nonnegative penalty inequality, not on a timeout. The standalone rational QSopt smoke tests exact arithmetic in that CLI, not in every Concorde LP step.

## Native verification

**SOURCE.** Eight feasible TSP controls (default and simple DFS, n=8 and 10, complete and single-cycle support) agreed with independent anchored exhaustive permutation enumeration / explicit single-cycle repricing. Complete optima: 52/61. Restricted cycle optima: 128/166. Four corresponding path-only controls independently have no cycle; both solver launchers correctly reported the penalized threshold infeasible on both sizes. All solver calls independently checked normal optimum output, permutation, exact tour cost and original legal support. The two-constraint LP had double value 0.666667 and rational value exactly 2/3; adding its inequalities gives x+y≥2/3, attained at (1/3,1/3). The first handcrafted LP spelling of lower bounds was refused by the antique LP parser; the corrected fixture uses the default nonnegative domain and the same two constraints. No study case was used for these controls. Build/verification finished at 2026-12-19T04:10:25Z.

This is the same source and recipe, not an identical executable. Its compiled binaries contain build context including timestamps. The Concorde static library did reproduce the 0018 hash, whereas the main CLI and QSopt binaries did not reproduce their previous byte hashes. Report actual binary digests below; keep solver provenance with any scale or archive result.


```
77d24eb87dcbc1e42589236f03e14dadec6b86f5758c410e586c97a71bc5ae1c  build-solver18.sh
c3650a59c8d57e0a00e81c1288b994a99c5aa03e5d96a314834c2d8f9505c724  source/co031219.tgz
5949c65a8528fc170371d6f99461280f79313da91b1bc6d71d792c51601fa6bb  source/QSex090408.tgz
929783a888b23f5f468ccd50e115082e74ac8b393b1392b0625cde10af9ccbb5  source/concorde/TSP/concorde
adee07b1f6a2ff725a8ac0f492c1a40c2a0afa9e51cec743a2709b45bfee60dc  source/concorde/concorde.a
e3325f132b9b1e1f238f671e27f27ee197599fb8f796c3cccf386e23036887e2  source/QSex090408/lib/QSopt_ex.a
00206127ed739e53880c52c91d627f4e58096b206a8a9a60d401c6cb4fb97295  qsopt-double
38e854fcb01b4c7593fc0d9183b987ae656d9bf2f8e8fdb2967bba357d2f8bdc  qsopt-rational
1d905afd73d59381e59b05347ecce9ca71b67925ec20d149014ccf841f4541fa  concorde-dfs
e1b87366189477614913d8e8effd915a8f1d4f96e02268f7367abb222d81197a  qscompat/qsopt.h
920917151033322a60336f65074b0eeb4ce7b2f985a534ab61d5529f7b2c1d0b  source/concorde/config.sub
35281eb10a044c00203e71b3921d63753b06229557769611470734ece54d4ed8  source/QSex090408/EG/eg_lpnum.c
fb6d2722a62a11cba68e2dcf6dbedd3318e75b8073a678d165412e8a389ac921  build.log
2749aef488ecb8e79914a4352460102ebba999cfc17f3b89dec559b8b5771a1d  smoke/run_smoke.py
97d26953ab66355ac88b5ee1e58484c48663b33824915345f2a52942327dd77a  smoke/concorde-results.json
4758df56e52dd0d1736e83e6b52a470b57720529af32a3cc89341a41fbcf1dae  smoke/two_thirds_rev.lp
3442efa65ce0671966b5cd0ecb82b25397ca21aba6abc053c2e464c71025142e  smoke/qsopt-double-rev.log
b5c5c0a98dceb1b87afbed0c88895fa087328a1c27d5dd550113d9e064969564  smoke/qsopt-rational-rev.log
be12a7423c715472ec696656bfeb1c1f89e7f28935d16e6004960948f0b55bee  smoke/unnamed.sol
```
