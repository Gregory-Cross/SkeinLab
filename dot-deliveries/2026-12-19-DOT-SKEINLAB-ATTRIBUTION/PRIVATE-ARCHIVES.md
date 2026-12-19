# Owner-private replay archive

SOURCE: `logs/SCORE-INDEX.json` binds the canonical, 546,878,854-byte `SkeinLab-0027-heldout-scores.npz`. Eleven private ZIP files wrap sequential pieces of that one file. `logs/SCORE-ARCHIVE-PARTS.json` binds each outer ZIP and inner chunk, in order; no pool or score is omitted. The separate models/inputs ZIP is 9,387,144 bytes, SHA-256 `d5d5805254363f604d52fa4b892b69df73bb1a786d491b5e572b204b0d87804e`. It holds the 15 models, four graph input files, replay code, the full input binding and supporting logs.

In the directory containing the eleven ZIPs, run:

```python
from pathlib import Path
from zipfile import ZipFile
import hashlib, shutil
name = "SkeinLab-0027-heldout-scores.npz"
with open(name, "wb") as fout:
    for i in range(1, 12):
        with ZipFile(f"SkeinLab-0027-scores-{i:02d}.zip") as z:
            with z.open(f"{name}.part{i:02d}") as src:
                shutil.copyfileobj(src, fout)
with open(name, "rb") as f:
    print(hashlib.file_digest(f, "sha256").hexdigest())
```

Expected SHA-256: `50c8698b2a0a675caad8ebe08bf0483de1bf64f7b1423673bbee980ec4d39287`. Open with NumPy `allow_pickle=False` and inspect `z.files` for the label, score, index and axis arrays. `pack_scores27.py.txt` documents the lossless construction and enforces data equality against all 272 source shards. The whole NPZ includes 56,134,875 original logits and 14,969,300 shifted logits. Aligned graph/edge offsets, pool/family/size, endpoints and exact classes bind the rows.

SOURCE: The supplementary `SkeinLab-0027-full-audit-logs.zip` (2,407,739 bytes; SHA-256 `1805e2f25b93c70965016e0458d8f46bb20902f08d752bf554dc19026da6bbea`) contains the full comparison, per-salt and independent replay tables behind the public summaries, including the exact duplicate-group listing.
