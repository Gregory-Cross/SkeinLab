# Card 0019 external tool provenance

Rebuilt from the same [Concorde 03.12.19](https://www.math.uwaterloo.ca/tsp/concorde/downloads/downloads.htm) and [QSopt_ex 2.6](https://www.math.uwaterloo.ca/~bico/qsopt/ex/) official source archives used in 0018, accessed 2026-12-19 UTC. The academic/research permissions are scoped to this external author study; no source binaries are redistributed in SkeinLab. Used the hash-checking build-solver18.sh recipe from card 0018. Directly checked both input source digests before extraction and compatible LP builds. The preregistered primary flags were simple DFS (-d -y -U), but the observed primary launcher used the default branching; see EXECUTION-NOTE.md for the deviation, corroboration and no source changes. The same-known binary with explicit simple DFS is used for the restricted-graph side study and auxiliary corroboration. Abnormal executions supply no solver label. A normal checked Hamilton permutation and reported exact optimum are solver evidence, not a separately verified Concorde branch tree. Repricing a tour verifies feasibility. Strict original-cost lower-bound receipts independently govern bound exclusions.

Actual local rebuild hashes:

    c3650a59c8d57e0a00e81c1288b994a99c5aa03e5d96a314834c2d8f9505c724  co031219.tgz
    5949c65a8528fc170371d6f99461280f79313da91b1bc6d71d792c51601fa6bb  QSex090408.tgz
    0ba6bb3893b895bd674827def0477b699fc78d34c1d9223571e578807d67f4ec  concorde
    a700444c94c28bb693d05d96dbba3cea767c5f278c1cd0f0d001c82db1ddf91a  QSopt_ex.a

Runtime versions:

    git version 2.56.1
    gcc (Debian 14.2.0-19) 14.2.0
    3.12.16 2.3.5 1.17.0 1.8.0
