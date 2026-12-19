# Independent retrospective replay

Only the previously published 0030 and 0033 log files/emitters are inputs. `AUDIT-INPUTS.json` gives Git commit, path, output basename and layer, byte count and SHA-256. Materialize objects with `git show <git_commit>:<path>` in a public scratch clone, placing each under its recorded `layer/name`. Verify each exact byte count and SHA-256. Keep these named directories next to the postimages; these are read-only source objects, and no numerical library or hidden feature/label tape is required.

```sh
mkdir -p logs
python -B audit36.py.txt src controls logs
python -B structural-vacuity36.py.txt src controls logs/BASE-STRUCTURAL-VACUITY.json
```

`TINY-ABSTENTIONS-NAMED.json` uses one names array for the exact 646 shared identities; its 11 rules are listed separately beside the array. The raw replay log `TINY-ABSTENTIONS.csv` expands the same pool into 7,106 rule-case rows; it need not be delivered with the compact list. The compact-audit postimage is publication-only and expects the audit source manifests used when the files were grabbed; the tabulated replay itself has no dependency on this publication script. Verify the compact output by comparing each rule's ordered `(case_id,n,status)` list from the replay CSV to the compact group’s shared list.
