# Independent replay

**SOURCE.** The exact check is standard-library Python; the executable postimage is saved as text so the delivery is separate from package modules. Start from a fresh cloud scratch directory, with `replay62.py.txt` beside it. Fetch only the four public commits into a throwaway object store (no checkout, no writes to the public repository):

    mkdir source
    git -C source init --quiet
    for ref in \
        d1e51d930ed5a58335aca705fe63bc21087eb48f \
        39c49d82009fb2755a13a5d1962a3d5a25ea10f8 \
        d177d692a40abe440e7912bbd05b6a9415e0b63a \
        cca0b595fc295e5f64aa33dda3af5e9bb7c8e8b4
    do git -C source fetch --quiet --depth=1 https://github.com/Gregory-Cross/SkeinLab "$ref" || exit 1
    done
    python -B replay62.py.txt source out 2> replay.log

**SOURCE.** Compare `out/EVIDENCE.json` and `out/SOURCE_BINDINGS.json` byte-for-byte against the delivered counterparts. Replay clocks differ by design. The synthetic wrong-close and missing-tooth controls must refuse. No network reads occur during the Python run except accessing the already local object store; it does not execute any earlier source.

**INFERENCE.** The replay enumerates Dyck *words* and validates one cover per descriptor, rather than enumerating all concrete covers. Completeness of the descriptor description and the all-width claim are the hand proof in REPORT.md. Finite census comparisons are controls, not a substitute for that proof.
