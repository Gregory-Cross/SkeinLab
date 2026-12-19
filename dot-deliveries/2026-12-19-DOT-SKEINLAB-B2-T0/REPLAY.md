# Replay T0

**SOURCE. Public count replay, no numerical dependencies.** Materialize postimage/author/replay_counts30.py.txt as replay_counts30.py. Pass logs/*-CENSUS-*.csv to it in any order; the script sorts names and checks consecutive edge offsets over every shard, expected edges per complete graph, E/O/R mass and cheap/hard partition. Result equals logs/REPLAY-COUNTS.json. These files name each complete case, not just a numerator.

**SOURCE. Numerical and exact replay.** Materialize the author scripts by removing only the last .txt; run in a new scratch. Use setup30.py with the public SkeinLab clone and a base directory next to the scripts; it checks the 0025 and legacy source bytes. Then use the commands in METHOD.md. Separate exact labels and cheap-screen certificate replay from the fixed float32 feature catalogue. Compare named results against logs/DEV-DIGEST-CHECK.json and the respective release-bytes manifests. Runtime metadata may differ across runs without implying any deterministic feature byte differs.

**SOURCE. Private archive replay.** The parts in logs/ARCHIVES.json contain no prior held-out data. Each downloadable ZIP is a standard container holding one raw consecutive segment of a single tar.zst stream. Verify each ZIP byte count and SHA-256, extract the one payload from each to a new empty directory, verify payload hashes, concatenate in ascending part suffix order, and verify the combined SHA-256. On a system with zstd and tar:

    cat SkeinLab-0030-T0-private.tar.zst.part-* > SkeinLab-0030-T0-private.tar.zst
    sha256sum SkeinLab-0030-T0-private.tar.zst
    mkdir t0-replay
    zstd -dc SkeinLab-0030-T0-private.tar.zst | tar -xf - -C t0-replay

Compare extracted files by relative path, byte count and SHA-256 to logs/ARCHIVE-MEMBERS-*.jsonl; the JSONL shards are individually bound in logs/ARCHIVE-MEMBERS-SEAL.json. dev/receipts contains a complete original exact label, incumbent and checked screen proof replay input per development graph. No credentials or saved session state are needed. The slice files in this repository are plaintext logs, not archive payloads.
