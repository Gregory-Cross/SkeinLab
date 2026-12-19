# CRI-025: when and where the transferred bound paid

SOURCE. The donor here is the boxed degree-reduced-cost part of the 0016 family already transferred by 0022, not a fresh subtour or 1-tree solve for each state. Each original cost contributes residual 2c(u,v)−π(u)−π(v) with π = minimum incident cost. With the already selected prefix and closing edge fixed, compute 2Σπ plus all fixed residuals plus min(0,residual) for unprocessed unfixed edges. In this minimum-price donor residuals are nonnegative; the general box formula handles signs. The checker reconstructs selected edges, bound and feasible incumbent's true cost; strict >2U only. The original U−Σπ at most n test is a coarse policy signal, not the actual gap to the optimum.

SOURCE. The policy was locked before development: edge events only, width at least 8, latter half of that closing branch's stages, and U−Σπ ≤ n. The independently weighted fresh pool tested the **same** rule, not a second selection. Complete-pair totals, including replay: unpreprocessed 4 paired completions; policy 1775.8 ms, rank 1728.5 ms; policy faster in 1; 4 paired completions; policy 1775.8 ms, transfer 1758.5 ms; policy faster in 2. Equal-preprocessed stress 6 paired completions; policy 510.7 ms, rank 516.7 ms; policy faster in 3; 6 paired completions; policy 510.7 ms, transfer 580.9 ms; policy faster in 3.

The following are **attempt statistics** in both complete and replayed prefixes, not substitute wall-time optima. Exact end-to-end time is summarized above. 'Near' counts scaled tested lower bound minus 2U between −2 and 0 inclusive; tight versus slack uses a checked realized reference gap of 1 for stratified analysis only. Policy does not read the reference.

| Panel/pool | arm / status / width / position / realized-incumbent gap type | Attempts | Strict drops | Near | Proposer bound loop ms |
|---|---|---:|---:|---:|---:|
| primary dev | transfer / candidate-cap / 12-15 / early / slack | 510,804 | 0 | 0 | 135.9 |
| primary dev | transfer / candidate-cap / 12-15 / early / tight | 318,720 | 0 | 0 | 79.6 |
| primary dev | transfer / candidate-cap / 12-15 / late / slack | 6,656 | 0 | 0 | 1.7 |
| primary dev | transfer / candidate-cap / 16+ / early / slack | 34,816 | 0 | 0 | 7.7 |
| primary dev | transfer / candidate-cap / 16+ / early / tight | 34,816 | 0 | 0 | 7.8 |
| primary dev | transfer / candidate-cap / 16+ / late / slack | 34,816 | 0 | 0 | 7.7 |
| primary dev | transfer / candidate-cap / 8-11 / early / slack | 195,524 | 22 | 60 | 59.8 |
| primary dev | transfer / candidate-cap / 8-11 / early / tight | 547,026 | 91 | 136 | 165.7 |
| primary dev | transfer / candidate-cap / 8-11 / late / slack | 145,892 | 180 | 618 | 44.5 |
| primary dev | transfer / candidate-cap / 8-11 / late / tight | 218,964 | 5,297 | 5,531 | 58.5 |
| primary dev | transfer / candidate-cap / lt8 / early / slack | 47,252 | 2 | 19 | 12.1 |
| primary dev | transfer / candidate-cap / lt8 / early / tight | 50,160 | 0 | 0 | 12.9 |
| primary dev | transfer / candidate-cap / lt8 / late / tight | 703 | 45 | 90 | 0.2 |
| primary dev | transfer / verified / 12-15 / early / tight | 14,304 | 0 | 0 | 3.1 |
| primary dev | transfer / verified / 12-15 / late / slack | 25,184 | 0 | 0 | 6.1 |
| primary dev | transfer / verified / 12-15 / late / tight | 18,432 | 0 | 0 | 4.0 |
| primary dev | transfer / verified / 8-11 / early / slack | 3,460 | 0 | 0 | 0.8 |
| primary dev | transfer / verified / 8-11 / early / tight | 6,071 | 0 | 0 | 1.3 |
| primary dev | transfer / verified / 8-11 / late / slack | 1,498 | 0 | 0 | 0.3 |
| primary dev | transfer / verified / 8-11 / late / tight | 2,281 | 0 | 1 | 0.5 |
| primary dev | transfer / verified / lt8 / early / slack | 646 | 0 | 0 | 0.2 |
| primary dev | transfer / verified / lt8 / early / tight | 14,558 | 593 | 611 | 4.4 |
| primary dev | transfer / verified / lt8 / late / slack | 102 | 0 | 0 | 0.0 |
| primary dev | transfer / verified / lt8 / late / tight | 21,989 | 3,687 | 3,335 | 5.9 |
| primary fresh | transfer / candidate-cap / 12-15 / early / slack | 510,804 | 0 | 0 | 136.7 |
| primary fresh | transfer / candidate-cap / 12-15 / early / tight | 318,720 | 0 | 0 | 77.6 |
| primary fresh | transfer / candidate-cap / 12-15 / late / slack | 6,656 | 0 | 0 | 1.4 |
| primary fresh | transfer / candidate-cap / 16+ / early / slack | 34,816 | 0 | 0 | 10.2 |
| primary fresh | transfer / candidate-cap / 16+ / early / tight | 34,816 | 0 | 0 | 8.8 |
| primary fresh | transfer / candidate-cap / 16+ / late / slack | 34,816 | 0 | 0 | 7.4 |
| primary fresh | transfer / candidate-cap / 8-11 / early / slack | 195,467 | 25 | 67 | 51.7 |
| primary fresh | transfer / candidate-cap / 8-11 / early / tight | 543,166 | 1,994 | 2,996 | 158.5 |
| primary fresh | transfer / candidate-cap / 8-11 / late / slack | 143,698 | 2,857 | 2,433 | 47.7 |
| primary fresh | transfer / candidate-cap / 8-11 / late / tight | 224,495 | 16,646 | 14,720 | 72.5 |
| primary fresh | transfer / candidate-cap / lt8 / early / slack | 47,312 | 0 | 0 | 11.1 |
| primary fresh | transfer / candidate-cap / lt8 / early / tight | 50,126 | 0 | 3 | 14.8 |
| primary fresh | transfer / candidate-cap / lt8 / late / tight | 407 | 59 | 112 | 0.1 |
| primary fresh | transfer / verified / 12-15 / early / tight | 14,304 | 0 | 0 | 3.2 |
| primary fresh | transfer / verified / 12-15 / late / slack | 25,312 | 0 | 0 | 6.7 |
| primary fresh | transfer / verified / 12-15 / late / tight | 18,432 | 0 | 0 | 4.1 |
| primary fresh | transfer / verified / 8-11 / early / slack | 3,460 | 0 | 0 | 0.9 |
| primary fresh | transfer / verified / 8-11 / early / tight | 5,856 | 64 | 125 | 1.4 |
| primary fresh | transfer / verified / 8-11 / late / slack | 1,498 | 0 | 0 | 0.3 |
| primary fresh | transfer / verified / 8-11 / late / tight | 1,558 | 80 | 255 | 0.4 |
| primary fresh | transfer / verified / lt8 / early / slack | 646 | 0 | 0 | 0.2 |
| primary fresh | transfer / verified / lt8 / early / tight | 14,735 | 421 | 521 | 3.2 |
| primary fresh | transfer / verified / lt8 / late / slack | 102 | 0 | 0 | 0.0 |
| primary fresh | transfer / verified / lt8 / late / tight | 19,208 | 3,067 | 2,861 | 4.7 |
| ports dev | transfer / verified / 12-15 / early / slack | 1,888 | 0 | 0 | 0.5 |
| ports dev | transfer / verified / 12-15 / early / tight | 1,800 | 0 | 0 | 0.5 |
| ports dev | transfer / verified / 12-15 / late / slack | 1,184 | 0 | 0 | 0.3 |
| ports dev | transfer / verified / 12-15 / late / tight | 232 | 0 | 0 | 0.1 |
| ports dev | transfer / verified / 16+ / early / slack | 1,616 | 0 | 0 | 0.5 |
| ports dev | transfer / verified / 16+ / early / tight | 544 | 0 | 0 | 0.1 |
| ports dev | transfer / verified / 16+ / late / slack | 5,824 | 0 | 0 | 1.7 |
| ports dev | transfer / verified / 16+ / late / tight | 1,328 | 0 | 0 | 0.3 |
| ports dev | transfer / verified / 8-11 / early / slack | 1,528 | 0 | 0 | 0.4 |
| ports dev | transfer / verified / 8-11 / early / tight | 1,452 | 0 | 0 | 0.5 |
| ports dev | transfer / verified / 8-11 / late / slack | 132 | 0 | 0 | 0.0 |
| ports dev | transfer / verified / 8-11 / late / tight | 108 | 0 | 1 | 0.0 |
| ports dev | transfer / verified / lt8 / early / slack | 906 | 0 | 0 | 0.3 |
| ports dev | transfer / verified / lt8 / early / tight | 906 | 0 | 0 | 0.3 |
| ports dev | transfer / verified / lt8 / late / slack | 51 | 0 | 0 | 0.0 |
| ports dev | transfer / verified / lt8 / late / tight | 45 | 2 | 12 | 0.0 |
| ports fresh | transfer / verified / 12-15 / early / slack | 1,888 | 0 | 0 | 0.6 |
| ports fresh | transfer / verified / 12-15 / early / tight | 1,800 | 0 | 0 | 0.5 |
| ports fresh | transfer / verified / 12-15 / late / slack | 1,192 | 0 | 0 | 0.4 |
| ports fresh | transfer / verified / 12-15 / late / tight | 224 | 0 | 0 | 0.1 |
| ports fresh | transfer / verified / 16+ / early / slack | 1,616 | 0 | 0 | 0.6 |
| ports fresh | transfer / verified / 16+ / early / tight | 544 | 0 | 0 | 0.1 |
| ports fresh | transfer / verified / 16+ / late / slack | 5,808 | 0 | 0 | 2.0 |
| ports fresh | transfer / verified / 16+ / late / tight | 1,328 | 0 | 0 | 0.3 |
| ports fresh | transfer / verified / 8-11 / early / slack | 1,528 | 0 | 0 | 0.6 |
| ports fresh | transfer / verified / 8-11 / early / tight | 1,445 | 8 | 14 | 0.6 |
| ports fresh | transfer / verified / 8-11 / late / slack | 128 | 0 | 0 | 0.0 |
| ports fresh | transfer / verified / 8-11 / late / tight | 98 | 4 | 6 | 0.0 |
| ports fresh | transfer / verified / lt8 / early / slack | 906 | 0 | 0 | 0.3 |
| ports fresh | transfer / verified / lt8 / early / tight | 906 | 0 | 0 | 0.3 |
| ports fresh | transfer / verified / lt8 / late / slack | 51 | 0 | 0 | 0.0 |
| ports fresh | transfer / verified / lt8 / late / tight | 41 | 0 | 8 | 0.0 |

INFERENCE. The stage-level counts are not randomized policy counterfactuals: each arm has a different predecessor frontier, and caps may be reached at different phases. This simple switch is useful only if its fresh solve-plus-replay totals or completion coverage justify it, not because it attempts fewer inequalities. The protected follow-up is to learn or use a tighter but independently certified donor only at cuts with enough within-profile competition and enough exact residual slack to pay the checking overhead. No universal switch claim.

INFERENCE from the paired totals: the frozen schedule did not increase the number of completed cases and was about 2.7% slower than rank alone on the four common primary fresh completions. On the six stress fresh completions the 1.2% aggregate apparent advantage over rank was split 3/6 and too small to make it the default. The always-on bound was slower than simply using rank for the stress fresh aggregate. Keep transfer optional for demonstrably tight incumbents or stronger donors, not a blanket enable.
