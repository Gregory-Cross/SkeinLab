# Replay a card 0026 receipt without rerunning the solver

SOURCE. The library archive shards have disjoint relative paths. Extract them into one new directory; part 01 has MEMBER-BINDINGS.json, and PRIVATE-ARCHIVES.md binds each whole shard. Case inputs include the graph, independently checked reference tour and potentials, the separate DP incumbent, four exact root-fixed orders and native widths, and original 0023 input digest when applicable. Input files never existed in the public tree.

Examples after extraction:

    PYTHONPATH=sealed26 python -B replay26.py trial/archive/grid-w20.input.json.gz trial/archive/grid-w20.M-F-rank.receipt.json.gz trial/archive/grid-w20.M-F-rank.record.json
    PYTHONPATH=sealed26 python -B replay26.py trial/fresh/grid-w16.input.json.gz trial/fresh/grid-w16.O-rank.receipt.json.gz trial/fresh/grid-w16.O-rank.record.json

The former independently replayed optimum 678, the latter a candidate-capped prefix only. The benchmark's independent checker also reconstructed per-stage profile counts, t, post-feasibility transfer attempt counts, and W_k bounds. A timing repeat separately redoes order selection; the logged charge is not estimated from state counts. The exact original feasibility and representation postimages are inert .txt in GitHub.

SOURCE. All 70 available original raw/rank archive control runs exactly matched pinned 0023's run status, optimum or absence, geometric width, verified t, candidate/kept/rank-drop counts and replayed stage count. The eight raw/rank twisted controls had no predecessor. No withheld logs used.
