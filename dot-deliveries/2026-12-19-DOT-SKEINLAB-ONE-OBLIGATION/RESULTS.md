# PASS: 9 of the 44 targeted exclusions closed, plus 1 of the 348

**SOURCE.** The frozen grammar certified **9/44**: **5/18** of the B-near cases and **4/26** of the D-near cases. It certified **1/348** in the follow-on measurement. Independently recomputed the exact with-edge and without-edge optima for all ten closures. No optional or required edge was excluded under the same search on all **6,484 protected edges across all 660** symmetric labelled public B1 instances. **382 true exclusions** from the 0013 frontier remain unproved by these rules. No fresh look or integrated claim.

| Known public cohort | B certificates | D certificates | Both | Distinct closed | Not closed |
|---|---:|---:|---:|---:|---:|
| B-near (18) | 4 | 4 | 3 | 5 | 13 |
| D-near (26) | 0 | 4 | 0 | 4 | 22 |
| Targeted total (44) | 4 | 8 | 3 | 9 | 35 |
| Multi-obligation follow-on (348) | 1 | 0 | 0 | 1 | 347 |
| Optional/required control (6,484) | 0 | 0 | 0 | 0 | 6,484 protected |

**SOURCE / interpretation.** On the B-near cohort, the two methods tied at four, with one different success each. On D-near, four D successes and no B successes reflect a prespecified, label-selected group and different bounded rules, not a general performance comparison. The 348 measurement adds one, not evidence of broad leverage. One- or two-count differences are no practical difference. We ran no random comparator. All 13 certificate-arm receipts include a four-edge leaf; no direct triple-only repair closed an entire certificate. This is consistent with the distinct structural failure of one-reveal D3 in GRAMMAR, but does not prove all possible triple-based policies are useless.

## Costs and refusal reasons

**SOURCE.** One instrumented Linux CPython 3.13.5 run, equal cohorts and bounded grammar, not equal operation counts. One-time port matching setup 1.07 ms; times below are **total search and positive checks** on that cohort divided by that arm's certificates, excluding setup, prior baseline filters, data intake, and exact optimum recomputation. The kernel call count includes memo hits. No solver speed or prospective generalization claim. [Raw measurements](logs/outcomes.json).

| Cohort | B cost / certificate | D cost / certificate | B / D kernel invocations |
|---|---:|---:|---:|
| 18 B-near | 2.51 ms | 4.73 ms | 120 / 151 |
| 26 D-near | undefined (0) | 9.22 ms | 31 / 426 |
| 44 pooled | 3.92 ms | 6.97 ms | 151 / 577 |
| 348 follow-on | 233 ms | undefined (0) | 160 / 0 |
| Protected control | undefined (0) | undefined (0) | 3,338 / 6,957 |

**SOURCE.** B failed on a tested pair in 14 of the 18 B-near cases. On the D-near 26, 21 were outside B's two-pair repair budget and five still had a blocked pair. D had no applicable single mark in nine B-near cases and could not prove its first mark in five others. In D-near it found single marks but failed a required reveal branch at both endpoints in 22 cases. On the 348 follow-on, no compatible spanning path could be killed by one marked-edge removal under this frozen search, so D made zero K calls. B was over two pairs in 330, blocked in 17, certified in one. A blocked branch or unproved first mark is not an impossibility result for deeper or different grammar choices.

## Verification and standing

**SOURCE.** Remote grammar `3fab7a90c51860a6892cbd9352c43db66f9554df` committed **18:54:26 CT**, freeze `b784cfeacf6bcc2245dc49f4e57888a98f4ba505` **18:56:29 CT**, successful public comparison **18:57:01–18:57:06 CT** (2026-12-18 local dates). The start before that failed in scratch imports before any predictions; materialized the two unchanged prior postimages, then restarted exact frozen bytes. Git proves commit ancestry, not the absence of an earlier computation; these execution times are author logs. The public case labels and earlier counts were already known. Verified both predecessor seals. Targeted guards: 49 tests, 48 passed, one out-of-scope built claims-index scan skipped. Checker module closure contains only itself and package init, no proposer. Of 21 refusal deletions 21 matched a failing behavioral test, 16 admitted the specimen and five changed to another named refusal, no crash. Case-level evidence [ledger](logs/frontier.tsv), [serialized certificates](logs/certificates.jsonl) and [replay](logs/certificate-replay.txt).

**NOT RUN.** Asymmetric instances, fresh/hidden evaluation, integration, Windows project gates for the new modules, project claims, run_all.py, full suite and stage gate. Author evidence only; 0013 was not accepted by review as part of this card.
