# Replaying Card 0067

**SOURCE.** This is author evidence, not team acceptance. Start in a new scratch directory beside the delivered postimages and the publicly pinned Card 0065 EVIDENCE.json as `EVIDENCE65.json`. Its exact byte SHA-256 is in SOURCE_BINDINGS.json. No existing SkeinLab file is changed.

```sh
c++ -x c++ -std=c++17 -Wall -Wextra -Werror -O3 check67.cc.txt -o check67
./check67 primary.txt
python -B audit67.py.txt primary.txt EVIDENCE65.json EVIDENCE.full.json
python -B motif67.py.txt EVIDENCE.full.json new-MOTIF.json
python -B compact67.py.txt EVIDENCE.full.json new-EVIDENCE.json
cmp new-MOTIF.json MOTIF.json
cmp new-EVIDENCE.json EVIDENCE.json
sha256sum -c EVIDENCE.sha256
```

**SOURCE.** The unshipped raw tape `primary.txt` has SHA-256 `ede6ca8ed58c24eec0bc8ddc3bf31611096bf25f39af06f44210d0cc66993a03`; the unshipped complete independent audit `EVIDENCE.full.json` has SHA-256 `ca09307f1d141d0d380c11cc36bff1f82ce0276b76abf20b0b3d6fbf3270e6ad`. The complete raw outputs are regenerable with the two commands above; the delivered compact evidence retains the exact checks and representative moves. Primary and audited executions are logged with clocks in PRIMARY.log, AUDIT.log, MOTIF.log and REPLAY.log, and the latter contains the final exact re-run with the extra completed-circuit shape histogram. Logs are evidence of run clocks, not performance claims.
