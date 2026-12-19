# Solver termination audit, 0025 Addendum A

**SOURCE.** This audit reclassified preserved Card 0025 scale attempts; Concorde was not rerun and no labels changed.

| Attempt | Archived | Normal verified | Timeout-only | Fatal without timeout | Timeout plus fatal | Other / unavailable |
|---|---:|---:|---:|---:|---:|---:|
| reference | 45 | 36 | 4 | 0 | 5 | 0 |
| conditional | 144 | 122 | 16 | 0 | 6 | 0 |

**SOURCE — receipt labels versus diagnoses.**
- Reference: original receipt counts 36 optimal, 9 timeout; no labels were upgraded on diagnostic evidence.
- Reference fatal-handler signal codes, counted per attempt: SIGABRT: 5.
- Conditional: original receipt counts 122 optimal, 22 timeout; no labels were upgraded on diagnostic evidence.
- Conditional fatal-handler signal codes, counted per attempt: SIGABRT: 6.

**SOURCE — audit correction.** The first auditor expected n vertices when checking a forced conditional receipt, but the exact 0019 transform inserts one dummy vertex. The corrected check requires n+1 on forced conditionals and n otherwise; it does not change original solver results or the fatal/timeout test.

**INFERENCE — why both labels can be true.** The driver really can time out while a fatal handler is already sleeping for debugger access. An elapsed time at the budget does not show whether that happened. The audit requires both an original subprocess timeout receipt and fatal diagnostic evidence for the combined category. An ordinary timeout is “no fatal diagnostic observed”, not “a crash proven impossible”.

**SOURCE — 0018 historical caveat.** SkeinRev’s owner-bound 0018 review §7 describes 19 aggregate fatal diagnostics among 24 unfinished side runs: nearest 9/9, alpha 4/5, model 6/10. The archived side JSONL does not map diagnoses to attempt rows, so those rows remain unreclassified. The separately scoped eight fatal diagnostics in the 0018 defensive audit are not added to or substituted for the 19.

Private per-attempt audit SHA-256: `7193b07c0ba1155323909b877afef02233bf2ef81e365151683b4a5c834978b7`. It retains the receipt and stdout/stderr hashes separately. The public aggregate gives original status-by-fate and size splits without instance IDs.
