"""Card S1-R4: a stand-in for reviews/gate.json in tests. Shipped code reads every proof as unknown ("re-review")
until a review of S1-R4's bytes writes the gate file; tests of what a reviewed proof does read the code version and
inputs a first pass bound (harvest) and run again with stagekit.gate_entry giving them back (reviewed).

Card S1-R5: a proof's read record must show its review file read (stagekit.proof_record_refusal), so the stand-in
records a read of reviews/REVIEW-STAND-IN.md with the stand-in's SHA-256, as gate_entry's read of a real review file
would be recorded (card S1-R6: in the gate reader's log, util.gate_reads_since), and within the block
run_all.input_unchanged takes that file to be as recorded (it does not exist on disk). values may be changed inside
the block (a revocation): later readings follow it.

Card A6-R4: once reviews/gate.json exists (REVIEW-B1-R2 approves B1's nine lemmas), the proof id of a Track B stage
(run_all.TRACK_B_CODE) that the stand-in is not given reads the real gate file (stagekit.gate_entry as shipped), as
that stage's worker, in its own interpreter where the stand-in does not reach, reads it; otherwise the run's last
check, in this process, would read differently from the worker. Card A6-R4-R1 (REVIEW-A6-R2's F1): every other proof
id is read in this process, and the stand-in is authoritative for it: an id given reads the values given, and an id
not given has no entry, whatever the real gate file holds. So a test that means "no entry" gets none."""
import contextlib
import os

from skeinlab import stagekit, util

STAND_IN_FILE = "reviews/REVIEW-STAND-IN.md"
STAND_IN_REVIEW = {STAND_IN_FILE: "ab" * 32}


def harvest(pairs):
    """{proof id: gate values} from (proof id, bound) pairs, as a review that read those bytes would write them."""
    return {pid: {stagekit.CODE_KEY: b[stagekit.CODE_KEY], stagekit.INPUTS_KEY: b[stagekit.INPUTS_KEY]}
            for pid, b in pairs}


@contextlib.contextmanager
def reviewed(values):
    """Within the block, each proof id in `values` reads as reviewed at those gate values, by the stand-in review."""
    import run_all
    saved = stagekit.gate_entry, run_all.input_unchanged
    shipped = saved[0]
    path = os.path.join(stagekit.ROOT, *STAND_IN_FILE.split("/"))
    real = run_all.input_unchanged

    def entry(proof_id):
        if proof_id in values:
            # as gate_entry records a real review's read: card S1-R6, in the gate reader's log
            util._record(path, STAND_IN_REVIEW[STAND_IN_FILE], gate=True)
            return dict(values[proof_id]), dict(STAND_IN_REVIEW), None
        if proof_id.split(":", 1)[0] in run_all.TRACK_B_CODE:
            return shipped(proof_id)        # card A6-R4: the real gate file, as the stage's worker reads it
        return None, {}, None               # card A6-R4-R1: an in-process id not given has no entry

    def unchanged(p, mark):
        if os.path.normcase(os.path.abspath(p)) == os.path.normcase(path):
            return mark == STAND_IN_REVIEW[STAND_IN_FILE]
        return real(p, mark)

    stagekit.gate_entry, run_all.input_unchanged = entry, unchanged
    try:
        yield
    finally:
        stagekit.gate_entry, run_all.input_unchanged = saved
