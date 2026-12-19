"""One command: census -> tables -> certified ranks -> A2 (split, prediction, held-out looks,
algebra, refutation pairs) -> claims -> REPORT.md.

    python run_all.py                              full configuration, writes results/
    python run_all.py --config small --out DIR     small configuration (used by the tests)
    python run_all.py --stage A5                   reuse the earlier stages after checking their
                                                   recorded hashes, rerun A5 (see STAGES below)
    python run_all.py --check [--out DIR] [--report FILE]
                                                   card S1-R5: the live reading of a published tree
                                                   (live_main); writes nothing in it, takes no lock

Card S1-R5: the command line always runs pinned (hash seed 0, no optimisation, no PYTHON variable
but PYTHONHASHSEED; card D8-2: UTF-8 mode on); an interpreter started otherwise starts the same
command again pinned (launch). A stored claim is history, as of the run that wrote it; --check
reads every stored proof again (live_stale) against the code, files and reviews/gate.json as they are now.
Card S1-R6: --check first verifies the whole tree (every stage in order, every stored line accounted
for; check_reuse with whole) and builds its report from those verified lines; exit 0 as stored, 1 if
some proof reads otherwise now, 2 if the tree is incomplete or cannot be read (never a traceback).
--report FILE is refused inside the tree, beside it or inside the repository (report_refusal).
Card S1-R7: also wherever a link or junction inside them leads (protected_roots).
Card S1-R8: refused too when that cannot be established (a listing fails; the walk reaches its bound).
Card D8-2: --check also compares REPORT.md and UNKNOWNS.json.gz with the manifest and, while the code
that wrote them is this code, with the same files built again from the verified lines (rebuilt_refusal).

Deterministic: no clocks, no randomness, sorted keys, LF endings, gzip with mtime 0; two runs on one
Python build give byte-identical files. Two builds may carry different zlib versions, which can
compress the same content to different .gz bytes, so every record names a .gz file by the SHA-256 of
its decompressed bytes (card D8-2, util.content_sha256), which any platform can compare (a run's id,
from its process number and the operating system's random bytes, names only its lock and its folders,
never a result). One run at a time holds the output folder's lock, OUT.lock (card S1-R3); a run works in its own copy of the output folder beside it
(OUT.staging-<run id>), checks the reused stages in that copy, and replaces the output folder with
it only when every stage has completed (cards S1-R2, S1-R3) and its last check, after the report,
has passed (final_check, card S1-R5), so a refusal or an error inside a
stage leaves the output folder as it was. In that copy a fresh run deletes only the files this script writes
(claims.jsonl, claims/*.jsonl, REPORT.md, UNKNOWNS.json.gz, holdout_log.jsonl, stages.json, and *.json /
*.json.gz in census/, tables/, certs/, a2/, a3/, a4/, a5/, a6a/, a6b/, a6c/, b1/) and starts a fresh store and a fresh
held-out look log; it
says so when it replaces a previous look log. "One look" therefore means one look per run.
Exit status 1 if a coverage, symmetry, certificate, inverse or checker-control check fails.

Claims state positive propositions (review I4): the outcome is only in `gives`, measured counts
are in `evidence`, a refused certificate gives unknown (review I1).

Census sizes (full, card A02): every simple boundaried graph with n <= 5 vertices for k = 1..4
(N = 119, 290, 648, 1088). The random control, whose table has full rank, runs on the first
RANDOM_CAP = 300 graphs in census order when N > 300; its claims name that subset as scope.

Genuine held-out test (card A02-R1): FRESH_M new pieces per k with exactly n_max + 1 vertices
(census.FRESH_RULE). They exist only inside HeldOut.fresh(...).look(), which runs after the
predictions are frozen; their values are computed only after it, in a fresh value cache.
"""
import os
import sys
# card S1-R2 (finding F1), moved first by card S1-R3: this process reads no cached bytecode for any module imported
# after this line. Python trusts a cache file __pycache__/<name>.pyc when its recorded modification second and size
# match the source, so an edit in the same second that keeps the size would run the old code. The prefix lies inside
# a regular file, so no cache file can exist under it (none is written). The package's own modules never use a cache
# in any case (card S1-R3: skeinlab/__init__.py runs them from its snapshot).
sys.pycache_prefix = os.path.join(os.path.abspath(__file__), "no-bytecode-cache")

import copy  # noqa: E402
import gzip  # noqa: E402
import hashlib  # noqa: E402
import json  # noqa: E402
import shutil  # noqa: E402
import time  # noqa: E402
from fractions import Fraction  # noqa: E402

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)

# card S1-R5 (Codex Q's S1-R4 finding 3): the reads and the files opened other than through util from here to the end
# of this file's top level (DISPATCHER_READS, DISPATCHER_OPENS) are made while the dispatcher is imported, before any
# stage; every stage depends on them, so each counts them among its inputs, and an open of a repository file other
# than through util refuses the run
from skeinlab.util import opens_mark as _opens_mark, read_mark as _read_mark  # noqa: E402
_DISPATCHER_BEGIN = (_read_mark(), _opens_mark())

from skeinlab import algebra as A  # noqa: E402
from skeinlab import identities as I  # noqa: E402
from itertools import combinations  # noqa: E402

from skeinlab import scaling as S  # noqa: E402
from skeinlab import states as ST  # noqa: E402
from skeinlab import tsp as TSP  # noqa: E402
from skeinlab import krylov as KR  # noqa: E402
from skeinlab import krylov_check as KC  # noqa: E402
from skeinlab import krylov_orbit as KQ  # noqa: E402
from skeinlab import krylov_orbit_check as KQC  # noqa: E402
from skeinlab import stagekit as SK  # noqa: E402
from skeinlab.census import FRESH_RULE, GENERATOR, piece_class, burnside_count, census_id, census_record, enumerate_census  # noqa: E402
from skeinlab.claims import Store, make_claim  # noqa: E402
from skeinlab.graphs import BGraph, glue  # noqa: E402
from skeinlab.holdout import HeldOut  # noqa: E402
from skeinlab.linalg import P_LARGE, certify_rank, field_name  # noqa: E402
from skeinlab.linalg_check import check_certificate, det_nonzero_q  # noqa: E402
from skeinlab.params import PARALLEL_EDGE_CONVENTION, PARAM_BY_NAME, PARAMS, PARAMS_A6B, PARAMS_A6C  # noqa: E402
from skeinlab.report import BLOCK_WHAT, build_report, rank_text, unknown_statements  # noqa: E402
from skeinlab.report import build_report_from, unknown_statements_from  # noqa: E402
from skeinlab.status import StatusReader  # noqa: E402
from skeinlab.tables import (CompactValueCache, ValueCache, as_mgraph, build_value_table, is_symmetric,  # noqa: E402
                             project)
from skeinlab.util import canonical_json, code_version, file_sha256, loads_strict, sha256_of_obj, write_text  # noqa: E402
from skeinlab.util import DynamicImportRefused, read_bytes, sha256_hex, stage_code_version  # noqa: E402
from skeinlab.util import content_sha256, module_closure  # noqa: E402
from skeinlab.util import ABSENT, PRESENT, exists, read_mark, write_bytes  # noqa: E402
from skeinlab.util import gate_mark  # noqa: E402
from skeinlab.util import opens_mark, opens_since, peek_bytes, peek_exists, peek_sha256, reads_since  # noqa: E402
# card S1: the code every stage writes claims with lives in skeinlab/stagekit.py (so a Track B stage's code version
# covers it, not this dispatcher); these names are re-exported for Track A's stages and the tests
from skeinlab.stagekit import (MISSING_FILE_SHA256, Ctx as _StageCtx, Helpers as _B1Helpers,  # noqa: E402,F401
                               StageRefused, WORKER_FLAGS, gate_bound, inputs_map, interpreter,
                               loaded_origins_refusal, named_version, probe_call, proof_evidence, seconds,
                               source_digest, stage_reads, standard_module, write_json)
from skeinlab.stagekit import (foreign_opens, pinned_env, pinned_refusal, proof_record_refusal,  # noqa: E402
                               proof_staleness)
from skeinlab.stagekit import DIAGNOSTIC_CHARS, all_stage_reads  # noqa: E402
from skeinlab.stagekit import PINNED_FLAGS, pinned_interpreter, version_difference  # noqa: E402
from skeinlab.dispatchwalk import dispatcher_refusal  # noqa: E402
from skeinlab import changed_since_kept, keep_source  # noqa: E402
import subprocess  # noqa: E402
# Card S1-R4 (nit R3-N1): Python read this file itself, before any of the package ran. Its bytes are now read once into
# the package's snapshot (skeinlab.keep_source), and the code Python is running is compared with the code those bytes
# compile to, as skeinlab/__init__.py does for itself; util.code_version then hashes those bytes, so Track A's code
# version names the dispatcher that ran. main refuses to run if the two differ.
DISPATCHER_SELF_CHECKED = sys._getframe(0).f_code == compile(keep_source(__file__), __file__, "exec", dont_inherit=True)

CONFIGS = {
    "full": {1: 5, 2: 5, 3: 5, 4: 5},
    "small": {1: 3, 2: 3, 3: 3, 4: 4},
}
# Number of new pieces per k for the genuine held-out test. A run-time budget (card A02-R1:
# about 10 minutes in all), not a derived number.
FRESH_M = {"full": 150, "small": 12}
# A3 (card A03): discovery instances with 3 <= n <= A3_NMAX, held-out instances on A3_NMAX + 1
# vertices, A3_M of them. Budgets, not derived numbers.
A3_NMAX = {"full": 6, "small": 4}
A3_M = {"full": None, "small": None}   # None: every instance on A3_NMAX + 1 vertices (card A04)
# Literature comparisons for A3 (card A03). Used only after the search and the look, to label
# what was found; the search (skeinlab/identities.py) never sees these.
LITERATURE = (
    ("proper-colourings-q2", "edge", {"G": 1, "G-e": -1, "G/e kept": 1}, "deletion-contraction recurrence"),
    ("proper-colourings-q3", "edge", {"G": 1, "G-e": -1, "G/e kept": 1}, "deletion-contraction recurrence"),
    ("proper-colourings-q4", "edge", {"G": 1, "G-e": -1, "G/e kept": 1}, "deletion-contraction recurrence"),
    ("proper-colourings-q2", "non-edge", {"G": 1, "G+e": -1, "G/e kept": -1}, "addition-contraction recurrence"),
    ("proper-colourings-q3", "non-edge", {"G": 1, "G+e": -1, "G/e kept": -1}, "addition-contraction recurrence"),
    ("proper-colourings-q4", "non-edge", {"G": 1, "G+e": -1, "G/e kept": -1}, "addition-contraction recurrence"),
    ("spanning-trees", "edge", {"G": 1, "G-e": -1, "G/e kept": -1}, "deletion-contraction, parallel edges kept"),
    ("acyclic-orientations", "edge", {"G": 1, "G-e": -1, "G/e merged": -1}, "deletion-contraction, merged contraction"),
    ("matchings", "edge", {"G": 1, "G-e": -1, "G-u-v": -1}, "matchings recurrence on an edge"),
)
# A4 (card A04): the matchings connectivity matrix H_t for these t, ranks over these fields.
A4_T = {"full": (4, 6, 8, 10), "small": (4, 6)}
A4_FIELDS = (2, None, P_LARGE)
A4_DEFINITION = ("rows and columns are the perfect matchings of t labelled points, in lexicographic order; "
                 "H_t[M1][M2] = 1 if M1 + M2 is one cycle through all t points, else 0")
A4_SOURCE = ("Cygan, Kratsch and Nederlof, Fast Hamiltonicity checking via bases of perfect matchings, "
             "STOC 2013 / J. ACM 2018, arXiv 1211.1506")
RANDOM_CAP = 300
RANDOM = "random-control"
FIELDS = (None, 2, P_LARGE)
CONTROL_TARGETS = (("proper-colourings-q3", 4), ("hamiltonian-cycles", 4))
CONTROL_FIELDS = FIELDS
CHECKER = ("skeinlab.linalg_check.check_certificate (Bareiss determinant of the minor, over Q "
           "mod 2^31-1 with exact integer fallback; exact recombination of every row)")
PREDICTION = "f(glue(G, H)) = v(G) M^-1 v(H)^t, v(X) = (f(glue(X, B)))_{B in basis}, M = basis x basis table"


def stirling2(n, k):
    S = [[0] * (k + 1) for _ in range(n + 1)]
    S[0][0] = 1
    for i in range(1, n + 1):
        for j in range(1, k + 1):
            S[i][j] = j * S[i - 1][j] + S[i - 1][j - 1]
    return S[n][k]


def clean(out):
    log = os.path.join(out, "holdout_log.jsonl")
    if os.path.exists(log):
        print("replacing the previous run's held-out look log (SHA-256 " + file_sha256(log) +
              "); one look means one look per run", flush=True)
    for name in ("claims.jsonl", "REPORT.md", "holdout_log.jsonl", "UNKNOWNS.json.gz"):
        path = os.path.join(out, name)
        if os.path.exists(path):
            os.remove(path)
    d = os.path.join(out, "claims")      # card S1: Track B's store files
    if os.path.isdir(d):
        for name in os.listdir(d):
            if name.endswith(".jsonl"):
                os.remove(os.path.join(d, name))
    for sub in ("census", "tables", "certs", "a2", "a3", "a4", "a5", "a6a", "a6b", "a6c", "b1"):
        d = os.path.join(out, sub)
        if os.path.isdir(d):
            for name in os.listdir(d):
                if name.endswith(".json") or name.endswith(".json.gz"):
                    os.remove(os.path.join(d, name))


# ---------------------------------------------------------------------------------------------
# Outcome -> (gives, evidence extras). Statements never carry the outcome (review I4).

def rank_outcome(ok, why):
    """A refused certificate licenses nothing: kind estimate, gives unknown (review I1)."""
    if ok:
        return "computed", "yes", {}
    return "estimate", "unknown", {"stop": "checker refused: " + why}


def check_outcome(failures, unproved, what="pairs"):
    """A prediction or closure check: any failure is evidence against; else mod-p-only is unknown."""
    if failures:
        return "no", {}
    if unproved:
        return "unknown", {"stop": "agreement mod p only on " + str(unproved) + " " + what}
    return "yes", {}


def control_outcome(accepted):
    return "no" if accepted else "yes"


def recheck_outcome(good):
    return ("yes", {}) if good else ("unknown", {"stop": "independent recheck disagreed with the search"})


def corrupt_controls(T, cert):
    """Yield (name, table, certificate or None, note) for the four checker controls."""
    p = cert["p"]
    r = cert["rank"]
    R, C = cert["minor_rows"], cert["minor_cols"]
    zero = "0" if p is None else 0
    n = len(T)

    # 1. inflated rank: one more row and column in the minor; coefficients padded with 0,
    #    so only the minor check can refuse it.
    x = next((i for i in range(n) if i not in R), None)
    y = next((j for j in range(n) if j not in C), None)
    if x is None or y is None:
        yield "inflated-rank", T, None, "table has full rank; no larger minor exists"
    else:
        bad = copy.deepcopy(cert)
        bad["rank"] = r + 1
        bad["minor_rows"] = R + [x]
        bad["minor_cols"] = C + [y]
        bad["basis_rows"] = R + [x]
        bad["coefficients"] = [[i, cs + [zero]] for i, cs in cert["coefficients"] if i != x]
        yield "inflated-rank", T, bad, "rank r+1 claimed with a minor that must be singular"

    # 2. wrong coefficient: first coefficient of the first non-basis row, plus one.
    if not cert["coefficients"]:
        yield "wrong-coefficient", T, None, "no non-basis row"
    else:
        bad = copy.deepcopy(cert)
        cs = bad["coefficients"][0][1]
        if p is None:
            cs[0] = str(Fraction(cs[0]) + 1)
        else:
            cs[0] = (cs[0] + 1) % p
        yield "wrong-coefficient", T, bad, "one coefficient changed by +1"

    # 3. corrupted minor index: replace minor row R[j] by a non-basis row x whose coefficient on
    #    basis row j is 0; by multilinearity the new minor is singular.
    found = None
    if cert["minor_rows"] == cert["basis_rows"]:
        for x, cs in cert["coefficients"]:
            j = next((t for t, c in enumerate(cs) if c in ("0", 0)), None)
            if j is not None:
                found = (j, x)
                break
    if found is None:
        yield "corrupted-minor-index", T, None, "no non-basis row has a zero coefficient"
    else:
        pos, i = found
        bad = copy.deepcopy(cert)
        bad["minor_rows"][pos] = i
        yield "corrupted-minor-index", T, bad, "minor row " + str(R[pos]) + " replaced by row " + str(i)

    # 4. perturbed table (review N5): the original certificate against T with 1 added to
    #    T[i][j], i the last non-basis row, j the last column outside the minor. The minor is
    #    unchanged, so only a recombination check that reads every entry of T can refuse it.
    nb = [i for i in range(n) if i not in set(cert["basis_rows"])]
    oc = [j for j in range(n) if j not in set(C)]
    if not nb or not oc:
        yield "perturbed-table", T, None, "no non-basis row or no column outside the minor"
    else:
        i, j = nb[-1], oc[-1]
        T2 = [list(row) for row in T]
        T2[i][j] += 1
        yield "perturbed-table", T2, cert, "original certificate; table entry (" + str(i) + ", " + str(j) + ") + 1"


class Ctx(_StageCtx):
    """What every stage needs (skeinlab.stagekit.Ctx), plus Track A's parameter index."""

    def __init__(self, config, out, store, log_path, version, command, t_start):
        super().__init__(config, out, store, log_path, version, command, t_start)
        self.pindex = {name: i for i, (name, _, _) in enumerate(PARAMS)}


# ---------------------------------------------------------------------------------------------
# Stages (card A05). A full run runs every stage in order. `--stage NAME` reuses the stages
# before NAME after checking every hash recorded for them in results/stages.json (each output
# file, and their segments of claims.jsonl and holdout_log.jsonl), refuses (exit 2, nothing
# changed) on any mismatch, and otherwise reruns NAME and every stage after it. Later stages are
# rerun rather than reused, so nothing kept can be stale relative to a rerun stage.

STAGES = ("A1-A2", "A3", "A4", "A5", "A6a", "A6b", "A6c", "B1")
STAGE_DIRS = {"A1-A2": ("census", "tables", "certs", "a2"), "A3": ("a3",), "A4": ("a4",), "A5": ("a5",),
              "A6a": ("a6a",), "A6b": ("a6b",), "A6c": ("a6c",), "B1": ("b1",)}
# Card S1 (B2-DESIGN Part II, D4). The claim store is results/claims.jsonl (Track A's stages, unchanged) and
# results/claims/<stage>.jsonl for each Track B stage, read in stage order as one append-only store. A Track B
# stage's code version is util.stage_code_version over the static import closure of the files named here, so an
# edit elsewhere (this dispatcher, report.py, another stage's module) does not change its claims; Track A's
# stages keep util.code_version over every source file. Card S1-R4: a Track B stage runs in an interpreter of its own
# (skeinlab/stagerun.py) started from its worker module, the one file named here, which runs no other project code,
# so its code version covers all the project code that ran; every code version also names the interpreter
# (stagekit.named_version).
TRACK_B_CODE = {"B1": ("skeinlab/stage_b1.py",)}
WORKERS = {"B1": "stage_b1"}
CLAIMS_DIR = "claims"
MANIFEST = "stages.json"
# Card S1-R5 (Codex Q's S1-R4 finding 3; skeinlab/dispatchwalk.py): the housekeeping functions, the only code of this
# file that looks at the file system other than through util's recorded reads or starts an interpreter. Everything
# else is stage code, checked when this file is imported (DISPATCHER_CODE_REFUSAL; main refuses to run if it fails):
# no other way to look at a file, and no call of a housekeeping function. Card S1-R6: names are judged by what they
# denote (every import resolved, aliases followed), and getattr is refused in stage code.
HOUSEKEEPING = ("clean", "store_paths", "_lines", "stage_files", "input_unchanged", "check_reuse", "_rewrite",
                "_siblings", "lock_holder", "take_lock", "release_lock", "_rename", "publish", "main", "_run_locked",
                "run_stages", "final_check", "live_stale", "live_main", "launch", "run_worker",
                "read_manifest", "input_differs", "_verified", "report_refusal", "live_reading",     # card S1-R6
                "rebuilt_refusal",                                                                  # card D8-2
                "protected_roots")                                                                  # card S1-R7


def stage_store(name):
    """The store file (relative to the output folder) that stage `name` appends to."""
    return CLAIMS_DIR + "/" + name + ".jsonl" if name in TRACK_B_CODE else "claims.jsonl"


def store_order():
    """Every store file, in stage order, each once."""
    seen = []
    for name in STAGES:
        if stage_store(name) not in seen:
            seen.append(stage_store(name))
    return seen


def stage_files_digest(name):
    """The digest of the files a stage's code version covers: a Track B stage's closure, or every package file and this
    one."""
    return stage_code_version(ROOT, TRACK_B_CODE[name]) if name in TRACK_B_CODE else code_version(ROOT)


def stage_version(name):
    """Card S1-R4: the stage's files' digest with the interpreter named (stagekit.named_version); card S1-R5: a Track B
    stage runs in its own interpreter, started pinned, so its version names the pinned interpreter."""
    return named_version(stage_files_digest(name), pinned=name in TRACK_B_CODE)


def stage_difference(name, version, it):
    """Card D8-2 (outside review, G4 and M3): which part of stage `name`'s code version differs now from `version`,
    recorded with the interpreter `it` (stagekit.version_difference)."""
    return version_difference(version, it, stage_files_digest(name),
                              pinned_interpreter() if name in TRACK_B_CODE else interpreter())


def check_versions(kept, versions, proofs):
    """Card S1-R1 (nit S1-N2): a reused Track B stage must have been produced by this run's version of its code,
    else StageRefused ("rerun it"), so stale Track B claims are never kept. For Track A the version is informational
    only: it is util.code_version over every source file, so any edit changes it, and a gate would force a full
    Track A rerun (about 70 minutes) on every edit; Track A is frozen, and main prints a note instead. Card S1-R4: a
    stage holding a claim of kind proof (`proofs`: the names of such stages) is gated whatever its track, since a
    proof reads yes only while its stage's code version matches what its review read. Card S1-R5 (Codex Q's S1-R4
    finding 2: refuse unverifiable prefixes): a stage that records no inputs (written before card S1-R3) is never
    reused, whether or not it holds a proof, since what it read cannot be checked again."""
    for s in kept:
        if "inputs" not in s:
            raise StageRefused("stage " + s["name"] + " was written before card S1-R3 and records no inputs, so what it "
                               "read cannot be checked again (card S1-R5: no unverifiable stage is reused" +
                               (", and it holds proofs" if s["name"] in proofs else "") + "); rerun it")
        if (s["name"] in TRACK_B_CODE or s["name"] in proofs) and s["code_version"] != versions[s["name"]]:
            raise StageRefused("stage " + s["name"] + " was produced by code version " + s["code_version"] +
                               ", not this run's " + versions[s["name"]] + " (what differs: " +
                               stage_difference(s["name"], s["code_version"], s.get("interpreter")) + "); rerun it")


def stage_records(kept, kept_claims):
    """Card S1-R5: (stage name, claim record) for every claim of the stages `kept` (manifest entries), in store order
    (each stage's claims are a segment of its store file, in stage order; kept_claims: {store file: its lines})."""
    out, offset = [], {}
    for s in kept:
        f = s["claims"].get("file", "claims.jsonl")
        c0 = offset.get(f, 0)
        for line in kept_claims.get(f, [])[c0:c0 + s["claims"]["lines"]]:
            out.append((s["name"], loads_strict(line.decode("utf-8"))))
        offset[f] = c0 + s["claims"]["lines"]
    return out


def proof_stages(kept, kept_claims):
    """Card S1-R4: the names of the kept stages whose claims include one of kind proof."""
    return {name for name, rec in stage_records(kept, kept_claims) if rec.get("kind") == "proof"}


def check_kept_proofs(kept, kept_claims):
    """Card S1-R5 (Codex Q's S1-R4 finding 2: positive evidence): StageRefused unless every proof claim of a kept stage
    carries a complete read record (stagekit.proof_record_refusal: the gate file observed, its review file and proof
    files read) and every read in that record is among its stage's recorded inputs, with the same mark. So a manifest
    that lost an input (reviews/gate.json, say) is refused, not trusted to have checked it."""
    entries = {s["name"]: s for s in kept}
    for name, rec in stage_records(kept, kept_claims):
        if rec.get("kind") != "proof":
            continue
        bad = proof_record_refusal(rec)
        pid = str(rec.get("evidence", {}).get("proof_id"))
        if bad:
            raise StageRefused("stage " + name + ": the proof " + pid + ": " + bad + "; rerun it")
        inputs = entries[name].get("inputs", {})
        reads = dict(rec["evidence"]["reads"]["inputs"], **rec["evidence"]["reads"]["gate"])
        for rel, mark in sorted(reads.items()):
            if inputs.get(rel) != mark:
                raise StageRefused("stage " + name + ": its recorded inputs do not hold " + rel + " as its proof " +
                                   pid + " read it (card S1-R5); rerun it")


def store_paths(out):
    """The store files that exist under `out`, in stage order (the report and UNKNOWNS read these)."""
    paths = [os.path.join(out, *rel.split("/")) for rel in store_order()]
    return [p for p in paths if os.path.exists(p)]
# card B1-build (O5): every open statement (unknown or conflict), with what it misses or the stop that left it
# open, read from the store after every stage, like REPORT.md
UNKNOWNS = "UNKNOWNS.json.gz"
# card D8-2 (outside review, M8): the files a run writes from the whole store. The manifest names each with its SHA-256
# ("outputs") and the Track A code version of the run that wrote them ("outputs_version"; their code is report.py's)
OUTPUTS = ("REPORT.md", UNKNOWNS)


def _lines(path):
    if not os.path.exists(path):
        return []
    return read_bytes(path).splitlines(keepends=True)       # card S1-R4: this file reads only through util


def _segment_sha(lines):
    return hashlib.sha256(b"".join(lines)).hexdigest()


def stage_files(out, name):
    files = {}
    for sub in STAGE_DIRS[name]:
        d = os.path.join(out, sub)
        if os.path.isdir(d):
            for fn in sorted(os.listdir(d)):
                if fn.endswith(".json") or fn.endswith(".json.gz"):
                    files[sub + "/" + fn] = file_sha256(os.path.join(d, fn))
    return files


def manifest_refusal(man):
    """Card S1-R2 (finding I3): None if the manifest holds every field check_reuse, check_versions and main read,
    each of the right kind (a stage's name and code version strings; its claims and look-log segments as a count and
    a SHA-256 string, the claims' file a string when present; its files as strings to strings); otherwise what is
    wrong, so a malformed manifest is refused before any file changes, never met as a KeyError midway."""
    def text(x):
        return isinstance(x, str)

    def count(x):
        return isinstance(x, int) and not isinstance(x, bool) and x >= 0

    # card S1-R6 (Codex Q's S1-R5 finding 1): the list of stages and the configuration must be present (a manifest
    # {} once read as one with no stages)
    if not isinstance(man, dict) or not isinstance(man.get("stages"), list) or not isinstance(man.get("config"), str):
        return "not an object with a configuration and a list of stages"
    for i, s in enumerate(man["stages"]):
        where = "entry " + str(i)
        if not isinstance(s, dict) or not text(s.get("name")) or not text(s.get("code_version")):
            return where + " lacks a name or a code_version string"
        c, log, files = s.get("claims"), s.get("log"), s.get("files")
        if not (isinstance(c, dict) and count(c.get("lines")) and text(c.get("sha256"))
                and text(c.get("file", "claims.jsonl"))):
            return where + " (" + s["name"] + ") has malformed claims fields"
        if not (isinstance(log, dict) and count(log.get("lines")) and text(log.get("sha256"))):
            return where + " (" + s["name"] + ") has malformed log fields"
        if not (isinstance(files, dict) and all(text(k) and text(v) for k, v in files.items())):
            return where + " (" + s["name"] + ") has malformed files"
        if "interpreter" in s and "inputs" not in s:    # card S1-R4 (finding R3-I3): written since card S1-R4
            return where + " (" + s["name"] + ") was written with an interpreter and no inputs"
        if "interpreter" in s and not isinstance(s["interpreter"], dict):
            return where + " (" + s["name"] + ") has a malformed interpreter"
        inputs = s.get("inputs", {})            # card S1-R3; absent in an entry written before it
        if not (isinstance(inputs, dict) and all(text(k) and text(v) for k, v in inputs.items())):
            return where + " (" + s["name"] + ") has malformed inputs"
        if not text(s.get("inputs_sha256", "")):    # card S1-R5; absent in an entry written before it
            return where + " (" + s["name"] + ") has a malformed inputs_sha256"
    outputs = man.get("outputs")                # card D8-2; absent in a manifest written before it
    if outputs is not None and not (isinstance(outputs, dict) and sorted(outputs) == sorted(OUTPUTS)
                                    and all(text(v) for v in outputs.values()) and text(man.get("outputs_version"))):
        return "its outputs are not " + " and ".join(OUTPUTS) + " with a SHA-256 each and an outputs_version"
    return None


def stage_inputs(out, reads):
    """Cards S1-R3 and S1-R4: the inputs of a stage run in this process (stagekit.inputs_map)."""
    return inputs_map(out, reads)


def input_unchanged(path, mark):
    """Card S1-R4: True if the file at path is as a stage found it: absent (util.ABSENT), present (util.PRESENT), or
    holding bytes with the SHA-256 `mark`. Card S1-R5: a check, not a read a computation depends on, so it is not
    recorded (util.peek_exists, util.peek_sha256): a run that reuses stages records the same inputs as one that does
    not."""
    if mark == ABSENT:
        return not peek_exists(path)
    if mark == PRESENT:
        return peek_exists(path)
    return peek_exists(path) and peek_sha256(path) == mark


def _said(exc):
    """Card S1-R6: an exception's class and text, in at most DIAGNOSTIC_CHARS characters."""
    text = type(exc).__name__ + ": " + str(exc)
    return text if len(text) <= DIAGNOSTIC_CHARS else text[:DIAGNOSTIC_CHARS] + "..."


def input_differs(path, mark):
    """Card S1-R6 (Codex Q's S1-R5 finding 3): None if the file at path is as a stage found it (input_unchanged), else
    why not, a file that cannot be read now included (a folder in its place, a file another program holds): so
    evidence that is unavailable gives an explained answer, never an exception."""
    try:
        same = input_unchanged(path, mark)
    except OSError as exc:
        return "cannot be read now (" + _said(exc) + ")"
    return None if same else "has changed since the run that wrote it"


def read_manifest(out):
    """Card S1-R6 (Codex Q's S1-R5 finding 3): the manifest of `out`, parsed and of the right form (manifest_refusal).
    StageRefused, never an exception of another sort, if it is missing, cannot be read, is not UTF-8 JSON without
    floats, or is malformed (a lone `{` once escaped as a JSONDecodeError)."""
    mpath = os.path.join(out, MANIFEST)
    if not os.path.exists(mpath):
        raise StageRefused("no " + MANIFEST + " in " + out + ": run the full pipeline first")
    try:
        man = loads_strict(read_bytes(mpath).decode("utf-8"))
    # UnicodeDecodeError, json.JSONDecodeError and util.FloatRefused are ValueErrors; RecursionError, nesting too deep
    except (OSError, ValueError, RecursionError) as exc:
        raise StageRefused(MANIFEST + " in " + out + " cannot be read (" + _said(exc) + "); run the full pipeline")
    bad = manifest_refusal(man)
    if bad:
        raise StageRefused(MANIFEST + ": " + bad + "; run the full pipeline")
    return man


def check_reuse(out, config, upto, check_inputs=True, whole=False):
    """({store file: claim lines}, log lines, manifest entries) of the verified prefix of stages STAGES[:upto];
    StageRefused if a recorded hash does not match, or if anything needed is missing. Each stage's claims are a
    segment of its store file (manifest key claims.file; an entry without it, written before card S1, names
    claims.jsonl), and the segments of one file follow each other from its first line. Card S1-R5 (Codex Q's S1-R4
    finding 2): an entry's inputs must hash to its recorded inputs_sha256 (an entry without one, written before card
    S1-R5, is refused: its inputs cannot be shown complete); with check_inputs False (the live reading, live_main) the
    files the stages read are not compared with the disk here.

    Card S1-R6 (Codex Q's S1-R5 findings 1 and 3): with whole True (the live reading and the last check before a
    publish), upto must be every stage, and the manifest must name exactly the stages of STAGES in order, the last one
    included; the segments must consume every store file and the look log through their last line; and no store file
    may lie in the tree that the manifest does not name. So the lines returned are the whole store, every one of them
    accounted for by the manifest, and a tree that lost an entry, the last one included, is refused rather than read
    in part. A rerun (whole False) reuses a verified prefix, as before. A file that cannot be read is a refusal, not
    an exception of another sort. Card D8-2 (outside review, M8): with whole True, REPORT.md and UNKNOWNS.json.gz must be
    as the manifest records them too."""
    man = read_manifest(out)
    if man["config"] != config:
        raise StageRefused("recorded configuration " + repr(man["config"]) + " differs from " + repr(config))
    recorded = man["stages"]
    if whole and (upto != len(STAGES) or [s["name"] for s in recorded] != list(STAGES)):
        raise StageRefused("the manifest records the stages " + (", ".join(s["name"] for s in recorded) or "(none)") +
                           ", not every stage " + ", ".join(STAGES) + " in order: the tree is incomplete")
    if [s["name"] for s in recorded[:upto]] != list(STAGES[:upto]):
        raise StageRefused("the manifest does not record the stages " + ", ".join(STAGES[:upto]) + " in order")
    try:
        verified = _verified(out, recorded, upto, check_inputs, whole)
        if whole:
            if "outputs" not in man:
                raise StageRefused("the manifest was written before card D8-2 and does not record " + " and ".join(OUTPUTS))
            for rel, sha in sorted(man["outputs"].items()):
                path = os.path.join(out, rel)
                if not peek_exists(path):
                    raise StageRefused(rel + " is missing: the tree is not as published")
                if peek_sha256(path) != sha:
                    raise StageRefused(rel + " does not match its recorded SHA-256: the tree is not as published")
        return verified
    except OSError as exc:
        raise StageRefused("a file of " + out + " cannot be read (" + _said(exc) + ")")


def _verified(out, recorded, upto, check_inputs, whole):
    """check_reuse's checks of the files, segments and inputs of recorded[:upto] (card S1-R6: split out so that an
    unreadable file is one refusal)."""
    log = _lines(os.path.join(out, "holdout_log.jsonl"))
    files, offset = {}, {}
    l0 = 0
    for s in recorded[:upto]:
        cfile = s["claims"].get("file", "claims.jsonl")
        if cfile != stage_store(s["name"]):
            raise StageRefused("stage " + s["name"] + ": its claims are recorded in " + cfile + ", not in " +
                               stage_store(s["name"]) + " (card S1); rerun it")
        if cfile not in files:
            files[cfile] = _lines(os.path.join(out, *cfile.split("/")))
            offset[cfile] = 0
        claims, c0 = files[cfile], offset[cfile]
        for rel, sha in sorted(s["files"].items()):
            path = os.path.join(out, *rel.split("/"))
            if not os.path.exists(path):
                raise StageRefused("stage " + s["name"] + ": missing " + rel)
            if file_sha256(path) != sha:
                raise StageRefused("stage " + s["name"] + ": " + rel + " does not match its recorded SHA-256")
        extra = sorted(set(stage_files(out, s["name"])) - set(s["files"]))
        if extra:
            raise StageRefused("stage " + s["name"] + ": unrecorded files " + ", ".join(extra))
        if "inputs" not in s or "inputs_sha256" not in s:
            raise StageRefused("stage " + s["name"] + " was written before card S1-R5 and records no digest of its "
                               "inputs, so they cannot be shown complete (card S1-R5: no unverifiable stage is reused); "
                               "rerun it")
        if sha256_of_obj(s["inputs"]) != s["inputs_sha256"]:
            raise StageRefused("stage " + s["name"] + ": its recorded inputs do not match their recorded SHA-256 (an "
                               "input was lost or added; card S1-R5); rerun it")
        for rel, mark in sorted(s["inputs"].items()) if check_inputs else ():     # card S1-R3: read outside `out`
            why = input_differs(os.path.join(ROOT, *rel.split("/")), mark)
            if why:
                raise StageRefused("stage " + s["name"] + " read " + rel + ", which " + why + " (card S1-R4: a file "
                                   "found absent now exists, or one found present is missing or other); rerun it")
        c1, l1 = c0 + s["claims"]["lines"], l0 + s["log"]["lines"]
        if len(claims) < c1 or _segment_sha(claims[c0:c1]) != s["claims"]["sha256"]:
            raise StageRefused("stage " + s["name"] + ": its " + cfile + " lines do not match their recorded SHA-256")
        if len(log) < l1 or _segment_sha(log[l0:l1]) != s["log"]["sha256"]:
            raise StageRefused("stage " + s["name"] + ": its holdout_log.jsonl lines do not match their recorded SHA-256")
        offset[cfile], l0 = c1, l1
    if whole:               # card S1-R6 (Codex Q's S1-R5 finding 1): every line accounted for, through each file's end
        for f in sorted(files):
            if offset[f] != len(files[f]):
                raise StageRefused(f + " holds " + str(len(files[f]) - offset[f]) + " lines after the last segment "
                                   "the manifest records, which no stage accounts for: the tree is not as published")
        if l0 != len(log):
            raise StageRefused("holdout_log.jsonl holds " + str(len(log) - l0) + " lines after the last segment the "
                               "manifest records, which no stage accounts for: the tree is not as published")
        named = set(store_order())
        cdir = os.path.join(out, CLAIMS_DIR)
        found = ["claims.jsonl"] if os.path.exists(os.path.join(out, "claims.jsonl")) else []
        found += [CLAIMS_DIR + "/" + fn for fn in sorted(os.listdir(cdir))] if os.path.isdir(cdir) else []
        stray = [rel for rel in found if rel not in named or rel not in files]
        if stray:
            raise StageRefused("the tree holds the store file " + stray[0] + ", which no stage of the manifest claims")
    kept = copy.deepcopy(recorded[:upto])
    for s in kept:                      # an entry written before card S1 names its file from now on
        s["claims"]["file"] = s["claims"].get("file", "claims.jsonl")
    return {f: files[f][:offset[f]] for f in files}, log[:l0], kept


def _rewrite(path, lines):
    write_bytes(path, b"".join(lines))


# card S1-R2 (finding F2), made per run by card S1-R3 (finding R2-F2): a run holds the lock OUT + LOCK (a file created
# only where none exists, holding the run's id) from its first check to its last act, works in OUT + STAGING + id, a
# copy of the output folder OUT, and replaces OUT with it only when every stage has completed, moving the old tree to
# OUT + PREVIOUS + id meanwhile. It never removes or renames a folder another run made. Card S1-R4 (finding R3-I1): a
# run that cannot remove its lock leaves OUT + LOCK + UNRELEASED + id beside it.
LOCK, STAGING, PREVIOUS, UNRELEASED = ".lock", ".staging-", ".previous-", ".unreleased-"
RELEASE_TRIES = 10          # card S1-R4: tries to remove the lock, a second apart (whole seconds: no float literal)


def _siblings(out, infix):
    """The entries beside out named out's name + infix + something (the folders runs make). Card S1-R4 (finding
    R3-I2): names are compared without case, so a folder spelled with other case, which on a case-blind file system
    (Windows, macOS) is the same folder, is found too; on a case-sensitive one this can only add a note or a refusal."""
    parent, base = os.path.split(os.path.abspath(out))
    if not os.path.isdir(parent):
        return []
    want = (base + infix).casefold()
    return sorted(os.path.join(parent, n) for n in os.listdir(parent) if n.casefold().startswith(want))


def lock_holder(out):
    """The run id in out + LOCK, or None if there is no lock."""
    try:
        return peek_bytes(out + LOCK).decode("utf-8").strip()      # card S1-R5: the lock is not an input
    except FileNotFoundError:
        return None


def take_lock(out, run_id):
    """Card S1-R3 (finding R2-F2): create out + LOCK holding run_id, only if no such file exists. None on success,
    else the id the lock holds."""
    parent = os.path.dirname(os.path.abspath(out))
    os.makedirs(parent, exist_ok=True)
    try:
        fd = os.open(out + LOCK, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    except FileExistsError:
        return lock_holder(out) or "(empty)"
    with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(run_id + "\n")
    return None


def release_lock(out, run_id):
    """Card S1-R4 (finding R3-I1): remove out + LOCK if it holds run_id; None, or a sentence for main to print. On
    Windows a file another process holds open cannot be removed (error 32, a sharing violation), for instance while a
    second run is reading the lock to say who holds it, so the removal is tried RELEASE_TRIES times. If it still fails,
    the lock stays and the marker out + LOCK + UNRELEASED + run_id says that this run has ended, so whoever finds the
    lock can tell a finished run from a running one. It never raises: a completed run's exit status stands."""
    try:
        if lock_holder(out) != run_id:
            return None
    except OSError as exc:
        return out + LOCK + " could not be read to release it (" + str(exc) + ")"
    last = None
    for attempt in range(RELEASE_TRIES):
        try:
            os.remove(out + LOCK)
            return None
        except FileNotFoundError:
            return None
        except OSError as exc:
            last = exc
            if attempt + 1 < RELEASE_TRIES:
                time.sleep(1)
    marker = out + LOCK + UNRELEASED + run_id
    try:
        write_text(marker, "run " + run_id + " has ended but could not remove " + out + LOCK + " (" + str(last) +
                   "); if no run is going, delete " + out + LOCK + " and this file\n")
    except OSError as exc:
        marker = "no marker either (" + str(exc) + ")"
    return (out + LOCK + " could not be removed (" + str(last) + "); this run has ended and its exit status stands; "
            "marker: " + marker)


def _rename(src, dst):
    """os.rename, retried for a few seconds: on Windows a virus scanner or indexer may hold a new file open."""
    for attempt in range(5):
        try:
            os.rename(src, dst)
            return
        except PermissionError:
            if attempt == 4:
                raise
            time.sleep(1)


def publish(work, out, run_id):
    """Card S1-R2 (finding F2), card S1-R3 (findings R2-F2, R2-I2): replace out with this run's completed folder work.
    out is renamed to out + PREVIOUS + run_id, work to out, and that old tree is removed. Returns None once out holds
    the new tree (a failure to remove the old tree afterwards is printed as a note: the new tree is live); otherwise a
    sentence saying what was not done and where each tree now is: out unchanged when the first rename failed or the
    second failed and was undone; out absent, with the old tree in out + PREVIOUS + run_id, when undoing failed too
    (main then refuses every later run until one of them is renamed to out)."""
    old = out + PREVIOUS + run_id
    had = os.path.exists(out)
    if had:
        try:
            _rename(out, old)
        except OSError as exc:
            return out + " could not be moved aside (" + str(exc) + "); it is unchanged, and this run is in " + work
    try:
        _rename(work, out)
    except OSError as exc:
        if not had:
            return work + " could not be renamed to " + out + " (" + str(exc) + ")"
        try:
            _rename(old, out)
        except OSError as exc2:
            return (work + " could not be renamed to " + out + " (" + str(exc) + "), nor the old tree back (" +
                    str(exc2) + "): " + out + " is absent, the old tree is in " + old + " and this run in " + work +
                    "; rename one of them to " + out)
        return work + " could not be renamed to " + out + " (" + str(exc) + "); " + out + " is unchanged"
    if had:
        try:
            shutil.rmtree(old)
        except OSError as exc:
            print("note: " + out + " holds this run; the old tree " + old + " could not be removed (" + str(exc) +
                  "); delete it", flush=True)
    return None


def live_stale(pairs, versions=None, entries=()):
    """Card S1-R5 (Claude A's lean on what a yes certifies: stored evidence is history, as of the run that wrote it; the
    live reading checks again): {claim id: why} for each proof claim among `pairs` ((stage name, record), as
    stage_records gives them) that reads yes as stored but would not be written so now: its read record is incomplete,
    its stage's code version is not this process's (versions: {stage: code version}, computed now when None), a file
    it read is not as it was (input_unchanged), or reviews/gate.json no longer holds the entry it read
    (stagekit.proof_staleness). status.StatusReader(records, stale) is then the live reading.

    Card S1-R6 (Codex Q's S1-R5 finding 3): evidence that cannot be had now gives an explained unknown, never an
    exception: a file of the record that cannot be read (input_differs), a review that cannot be read
    (stagekit.gate_entry), and a stage whose code version cannot be computed now (a module file missing or refused).

    Card D8-2 (outside review, G4): with entries, the manifest's stage entries, a code version that differs is explained:
    the code files, or the interpreter field by field (stage_difference)."""
    broken, differences = {}, {}
    if versions is None:
        versions = {}
        for name in STAGES:
            try:
                versions[name] = stage_version(name)
            except (DynamicImportRefused, StageRefused, OSError) as exc:
                broken[name] = "its stage's code version cannot be computed now (" + _said(exc) + ")"

    def differs(rel, mark):
        return input_differs(os.path.join(ROOT, *rel.split("/")), mark)

    for s in entries:
        if s["name"] in versions and s["code_version"] != versions[s["name"]]:
            differences[s["name"]] = stage_difference(s["name"], s["code_version"], s.get("interpreter"))
    stale = {}
    for name, rec in pairs:
        if rec.get("kind") == "proof" and rec.get("gives") == "yes":
            why = broken.get(name) or proof_staleness(rec, versions.get(name, ""), differs, differences.get(name))
            if why:
                stale[rec["id"]] = why
    return stale


def final_check(out):
    """Card S1-R5 (Codex Q's S1-R4 finding 1; card S1-R4's concurrent-change guard, moved): the last check before the
    publish, after the report and the manifest are written: every file a stage read (or found missing) is as it was,
    every code file this process kept is unchanged on disk, and every proof that reads yes in the store would still be
    written so (live_stale); otherwise StageRefused and nothing is published. A change after this check and before the
    rename is not caught here: the published claim is history, and the live reading (python run_all.py --check) sees
    the change.

    Card S1-R6 (Codex Q's S1-R5 finding 1): the tree is read as the live reading reads it, whole (check_reuse with
    whole True: every stage in the manifest, every file and segment as recorded, every store file and the look log
    accounted for through their last line), here with every stage's inputs compared with the disk too; the proofs
    checked are those of that verified record set."""
    man = read_manifest(out)
    try:
        kept_claims, _, kept = check_reuse(out, man["config"], len(STAGES), check_inputs=False, whole=True)
    except StageRefused as exc:
        raise StageRefused("the tree this run wrote does not verify whole (" + str(exc) + "); rerun it")
    for s in kept:
        for rel, mark in sorted(s["inputs"].items()):
            why = input_differs(os.path.join(ROOT, *rel.split("/")), mark)
            if why:
                raise StageRefused(rel + ", an input of stage " + s["name"] + ", changed while the run was going (it "
                                   + why + "); rerun it")
    moved = changed_since_kept()
    if moved:
        raise StageRefused(moved + " changed on disk while the run was going; rerun it")
    stale = live_stale(stage_records(kept, kept_claims), entries=kept)
    if stale:
        cid, why = sorted(stale.items())[0]
        raise StageRefused("the proof claim " + cid + " would not read yes now (" + why + "): something changed while "
                           "the run was going; rerun it")


# Card S1-R7: the most entries protected_roots walks (the repository holds about 1,700, a published tree about 520);
# reaching it is a refusal of the report, never a pass (card S1-R8: charged as each listing yields its entries)
REPORT_WALK_BOUND = 100000
REPARSE_POINT = 0x400           # FILE_ATTRIBUTE_REPARSE_POINT (Windows): a link, a junction or another reparse point
S_IFMT, S_IFDIR = 0o170000, 0o040000    # card S1-R8: stat.S_IFMT and stat.S_IFDIR, the kind bits of st_mode


def protected_roots(out):
    """Card S1-R7 (Codex Q's S1-R6 finding 2): ([(folder, what it is)], None), or (None, why it cannot be known): the
    folders, as resolved paths (os.path.normcase of os.path.realpath), under which every file the live report must not
    touch lies: the published tree out, the entries beside it (its lock, staging and previous folders), the repository
    (the evidence: the stages' inputs, the code, the reviews), and wherever a link, a junction or another reparse point
    inside any of them leads (Q's outward junction: out/claims leading to D makes D/B1.jsonl a file of the tree). Each
    is walked without following any link, and each place a link leads is added and walked in turn, at most
    REPORT_WALK_BOUND entries in all. By induction on a protected file's path, its resolved path lies under one of
    these folders. A folder that cannot be listed, an entry that cannot be examined, or the bound reached means the
    coverage cannot be established, and the report is refused.

    Card S1-R8 (Codex Q's S1-R7 findings 2 and 3): the result is (roots, None, charged) or (None, why, charged), where
    charged counts the entries read. Nothing that fails is taken as empty or as "not a folder": a parent of the named or
    resolved tree that cannot be listed, a protected path whose kind cannot be had (os.stat, which reports its own
    errors; only a path found absent is taken to hold nothing), and an entry that cannot be examined each refuse. Every
    entry is charged as the listing yields it, the listings of the tree's parents included, and the walk refuses on
    reaching REPORT_WALK_BOUND, before reading further; only a listing already charged in full is sorted."""
    roots, todo, seen, charged = [], [], set(), [0]

    def listing(folder, what):
        """(the entries of folder, sorted by name, None) or (None, why): each entry charged as the listing yields it."""
        got = []
        try:
            with os.scandir(folder) as it:
                for e in it:
                    charged[0] += 1
                    if charged[0] >= REPORT_WALK_BOUND:
                        return None, ("what " + what + " covers cannot be established: the walk reached its bound of "
                                      + str(REPORT_WALK_BOUND) + " entries")
                    got.append(e)
        except OSError as exc:
            return None, ("what " + what + " covers cannot be established: " + folder + " cannot be listed ("
                          + _said(exc) + ")")
        got.sort(key=lambda e: e.name)
        return got, None

    def add(path, what):
        real = os.path.normcase(os.path.realpath(path))
        roots.append((real, what))
        if real not in seen:
            seen.add(real)
            todo.append((real, what))

    add(out, "the published tree " + out)
    for named_out in sorted({os.path.abspath(out), os.path.realpath(out)}):
        parent, stem = os.path.split(named_out)
        found, why = listing(parent, "the folder " + parent + ", which holds the published tree and its siblings,")
        if why:
            return None, why, charged[0]
        for e in found:
            if os.path.normcase(e.name).startswith(os.path.normcase(stem) + "."):
                add(e.path, "the entry " + e.path + " beside the published tree")
    add(ROOT, "the repository " + ROOT + ", whose files are evidence")
    while todo:
        folder, what = todo.pop()
        try:
            mode = os.stat(folder).st_mode
        except FileNotFoundError:
            continue                    # nothing lies there now; the path itself stays protected
        except OSError as exc:
            return None, ("what " + what + " covers cannot be established: " + folder + " cannot be examined ("
                          + _said(exc) + ")"), charged[0]
        if mode & S_IFMT != S_IFDIR:
            continue                    # a file: protected itself, with nothing beneath it
        found, why = listing(folder, what)
        if why:
            return None, why, charged[0]
        for e in found:
            try:
                st = e.stat(follow_symlinks=False)
            except OSError as exc:
                return None, ("what " + what + " covers cannot be established: " + e.path + " cannot be examined ("
                              + _said(exc) + ")"), charged[0]
            if e.is_symlink() or e.is_junction() or getattr(st, "st_file_attributes", 0) & REPARSE_POINT:
                add(e.path, os.path.normcase(os.path.realpath(e.path)) + ", where the link or junction " + e.path
                    + " in " + what + " leads")
            elif st.st_mode & S_IFMT == S_IFDIR:
                key = os.path.normcase(e.path)
                if key not in seen:
                    seen.add(key)
                    todo.append((e.path, what))
    return roots, None, charged[0]


def report_refusal(dest, out):
    """Card S1-R6 (Codex Q's S1-R5 finding 4): None if the live report may be written to the file dest; else why not.
    Refused: a destination inside the published tree out or equal to it, beside it (a name that begins with out's own
    and a dot: its lock, staging and previous folders), or inside the repository (its files are the evidence: the
    stages' inputs, the code, the reviews); each compared both as named, with its folder's links and junctions
    followed, and as the file it resolves to (os.path.realpath); and a destination that exists but is not a regular
    file, is a link, or has more than one hard link (another name for bytes that may lie in the tree). Checked before
    the report is opened for writing, so a refused destination is never touched.

    Card S1-R7 (Codex Q's S1-R6 finding 2): the folders compared are protected_roots(out), which adds wherever a link
    or junction inside the tree, beside it or in the repository leads; if what they cover cannot be established, the
    report is refused. An ordinary external destination stays allowed, also when the tree holds a link."""
    named = os.path.normcase(os.path.join(os.path.realpath(os.path.dirname(dest)), os.path.basename(dest)))
    resolved = os.path.normcase(os.path.realpath(dest))
    roots, unknown, _ = protected_roots(out)
    if unknown:
        return dest + " cannot be shown to lie outside the evidence (" + unknown + ")"
    stems = {os.path.normcase(os.path.abspath(out)), os.path.normcase(os.path.realpath(out))}
    for where in (named, resolved):
        for root, what in roots:
            if where == root or where.startswith(root if root.endswith(os.sep) else root + os.sep):
                return dest + " lies inside " + what
        if any(where.startswith(stem + ".") for stem in stems):
            return dest + " lies beside the published tree " + out + ", where its lock and run folders go"
    if os.path.lexists(dest):
        if os.path.islink(dest) or not os.path.isfile(dest):
            return dest + " exists and is not a regular file"
        if os.stat(dest).st_nlink > 1:
            return dest + " has more than one hard link, so writing it could change another file"
    return None


def rebuilt_refusal(man, store, log_data):
    """Card D8-2 (outside review, M8): (refusal, note) for the published REPORT.md and UNKNOWNS.json.gz, whose recorded
    SHA-256 the tree already matches: both are built again from the verified lines (store: [(store file, its bytes)];
    log_data: the look log's bytes) and must have the recorded SHA-256, so that an edit of one of them together with its
    line in the manifest is refused too. They are built again only while the code that wrote them (outputs_version) is
    this process's, since another report.py may word them otherwise; if it is not, the note says so."""
    try:
        version = stage_version(STAGES[0])
    except (DynamicImportRefused, StageRefused, OSError) as exc:
        return None, "the code version cannot be computed now (" + _said(exc) + ")"
    if man["outputs_version"] != version:
        return None, "the code that wrote them is another version"
    built = {"REPORT.md": build_report_from(store, log_data) + "\n",
             UNKNOWNS: canonical_json(unknown_statements_from(store)) + "\n"}
    for rel in OUTPUTS:
        if sha256_hex(built[rel]) != man["outputs"][rel]:
            return rel + " is not what this code writes from the claims of the tree: the tree is not as published", None
    return None, None


def live_main(out, report):
    """Card S1-R5: python run_all.py --check [--out DIR] [--report FILE] (live_reading). Card S1-R6 (Codex Q's S1-R5
    finding 3): exit 1 means only that some proof reads otherwise now; anything that stops the reading, expected or
    not, is exit 2 with one line saying what, never an exception."""
    try:
        return live_reading(out, report)
    except Exception as exc:        # anything unforeseen: the reading cannot be given, which is exit 2, not 1
        print("REFUSED: the live reading stopped (" + _said(exc) + "); its result is not known", flush=True)
        return 2


def live_reading(out, report):
    """Card S1-R5: reads the published tree out, prints each proof's stored and live reading and how many statements
    read otherwise now, and with a report file writes REPORT.md's text with the live readings to it. Writes nothing
    else and takes no lock. Exit 0 if every proof reads as stored, 1 if some proof that reads yes as stored does not
    now, 2 if the tree cannot be read.

    Card S1-R6 (Codex Q's S1-R5 findings 1, 3 and 4): the tree is read once and verified whole (check_reuse with whole
    True: the manifest names every stage in order, the last included; every file and segment is as recorded; every
    store file and the look log are accounted for through their last line), and the live readings, the summary and
    the report all come from that one verified record set: the report is built from the verified lines in memory
    (report.build_report_from), never by reading the store files again. An incomplete or unreadable tree is exit 2
    before any reading is printed. The report's destination is checked first (report_refusal). Card D8-2 (outside review,
    M8): REPORT.md and UNKNOWNS.json.gz are verified too (check_reuse, then rebuilt_refusal)."""
    it = interpreter()
    print("live reading of " + out + " (hash seed " + it["hash_seed"] + ", optimisation " + str(it["optimize"]) + ")",
          flush=True)
    bad = report_refusal(report, out) if report is not None else None
    if bad:
        print("REFUSED: --report " + bad + "; nothing was read or written", flush=True)
        return 2
    if os.path.exists(out + LOCK):
        print("note: " + out + LOCK + " exists; a run may be replacing " + out, flush=True)
    try:
        man = read_manifest(out)
        if man["config"] not in CONFIGS:
            raise StageRefused(MANIFEST + " records the configuration " + repr(man["config"]) + ", which is not one of "
                               + ", ".join(sorted(CONFIGS)))
        kept_claims, log_lines, kept = check_reuse(out, man["config"], len(STAGES), check_inputs=False, whole=True)
        pairs = stage_records(kept, kept_claims)
    except StageRefused as exc:
        print("REFUSED: " + str(exc), flush=True)
        return 2
    except (ValueError, RecursionError) as exc:      # a line whose recorded SHA-256 matches but is not a claim
        print("REFUSED: a claim line of " + out + " cannot be read (" + _said(exc) + ")", flush=True)
        return 2
    store = [(rel, b"".join(kept_claims[rel])) for rel in store_order() if rel in kept_claims]
    bad, note = rebuilt_refusal(man, store, b"".join(log_lines))        # card D8-2 (outside review, M8)
    if bad:
        print("REFUSED: " + bad, flush=True)
        return 2
    if note:
        print("note: " + " and ".join(OUTPUTS) + " match the manifest; they were not built again to compare: " + note,
              flush=True)
    stale = live_stale(pairs, entries=kept)
    text = None
    if report is not None:      # from the verified lines, the same records as the readings below
        text = build_report_from(store, b"".join(log_lines), stale) + "\n"
    for name, rec in pairs:
        if rec.get("kind") != "proof":
            continue
        ev = rec.get("evidence", {})
        stored = rec["gives"] + ("" if rec["gives"] == "yes" else " (" + str(ev.get("stop")) + ")")
        live = ("unknown (live: " + stale[rec["id"]] + ")") if rec["id"] in stale else "as stored"
        print("proof " + str(ev.get("proof_id", rec["scope"])) + " (stage " + name + "): stored " + stored + "; now " +
              live, flush=True)
    records = [rec for _, rec in pairs]
    then, now = StatusReader(records), StatusReader(records, stale)
    sids = sorted({rec["statement_id"] for rec in records})
    changed = [sid for sid in sids if then.read_statement(sid).value != now.read_statement(sid).value]
    print(str(len(stale)) + " proofs and " + str(len(changed)) + " statements read otherwise now than as stored",
          flush=True)
    if text is not None:
        bad = report_refusal(report, out)       # again, at the moment of writing
        if bad:
            print("REFUSED: --report " + bad + "; the report was not written", flush=True)
            return 2
        write_text(report, text)
        print("live report written to " + report, flush=True)
    return 1 if stale else 0


def main(argv):
    begin = (read_mark(), opens_mark())     # card S1-R5: the reads of main before the first stage count for every stage
    out = os.path.join(ROOT, "results")
    config = "full"
    stage = None
    check, report = False, None
    args = list(argv)
    while args:
        a = args.pop(0)
        if a == "--out":
            out = os.path.abspath(args.pop(0))
        elif a == "--config":
            config = args.pop(0)
        elif a == "--stage":
            stage = args.pop(0)
            if stage not in STAGES:
                raise SystemExit("unknown stage " + stage + "; stages: " + ", ".join(STAGES))
        elif a == "--check":                # card S1-R5: the live reading
            check = True
        elif a == "--report":
            report = os.path.abspath(args.pop(0))
        else:
            raise SystemExit("unknown argument " + a)
    if report is not None and not check:
        raise SystemExit("--report FILE goes with --check")
    if check:
        return live_main(out, report)
    command = "python run_all.py" + ("" if config == "full" else " --config " + config)
    t_start = time.perf_counter_ns()
    start = 0 if stage is None else STAGES.index(stage)
    run_id = str(os.getpid()) + "-" + os.urandom(4).hex()      # names this run's lock and folders only
    held = take_lock(out, run_id)
    if held is not None:
        ended = out + LOCK + UNRELEASED + held
        print("REFUSED: " + out + LOCK + " is held by run " + held + "; one run at a time may use " + out +
              (" (that run has ended but could not remove its lock; it left " + ended + "; delete both if no run is "
               "going)" if os.path.exists(ended) else " (delete the lock only if no run is going)"), flush=True)
        return 2
    status = 2
    try:
        status = _run_locked(out, config, start, run_id, command, t_start, begin)
    finally:            # card S1-R4 (finding R3-I1): releasing never changes the status of a completed run
        note = release_lock(out, run_id)
        if note:
            print("note: " + note, flush=True)
    return status


def _run_locked(out, config, start, run_id, command, t_start, begin=None):
    """main, holding the lock: cards S1-R1 to S1-R5. Every refusal comes before out changes."""
    begin = (read_mark(), opens_mark()) if begin is None else begin
    try:
        if not DISPATCHER_SELF_CHECKED:         # card S1-R4 (nit R3-N1)
            raise DynamicImportRefused("run_all.py: the code Python ran is not the code of the file's bytes")
        if DISPATCHER_CODE_REFUSAL:             # card S1-R5 (Codex Q's S1-R4 finding 3)
            raise DynamicImportRefused(DISPATCHER_CODE_REFUSAL)
        # card D8-2 (outside review, M1): the module walk over every package file, so that a Track A module that looks
        # at a file other than through util (an os.path.exists in params.py, say) is refused here, before any stage, as
        # a Track B stage's closure always was; before, only the tests walked the modules Track B does not import
        module_closure(ROOT, ["skeinlab/" + fn for fn in sorted(os.listdir(os.path.join(ROOT, "skeinlab")))
                              if fn.endswith(".py")])
        versions = {name: stage_version(name) for name in STAGES}
        refusal = loaded_origins_refusal(ROOT)
        if refusal:
            raise DynamicImportRefused(refusal)
        left = _siblings(out, PREVIOUS)
        if left and not os.path.exists(out):
            raise StageRefused(", ".join(left) + " exists and " + out + " does not: a publish was interrupted; "
                               "rename it back to " + out)
        # card D8-2 (outside review, M9): an entry of the store folder no stage writes (an editor's swap file, say) would
        # be refused only by the last check, after every stage had run
        cdir = os.path.join(out, CLAIMS_DIR)
        written = [rel.split("/")[1] for rel in store_order() if "/" in rel]
        stray = sorted(set(os.listdir(cdir)) - set(written)) if os.path.isdir(cdir) else []
        if stray:
            raise StageRefused(cdir + " holds " + ", ".join(stray) + ", which no stage writes (the store files there are " +
                               ", ".join(written) + "); move it out of the folder and start again")
    except DynamicImportRefused as exc:
        print("REFUSED: a stage's code cannot be bound: " + str(exc), flush=True)
        return 2
    except StageRefused as exc:
        print("REFUSED: " + str(exc), flush=True)
        return 2
    others = _siblings(out, STAGING) + _siblings(out, PREVIOUS)
    if others:
        print("note: left by earlier runs, not touched: " + ", ".join(others), flush=True)
    work = out + STAGING + run_id
    try:
        if os.path.isdir(out):
            shutil.copytree(out, work)
        else:
            os.makedirs(work)
    except OSError as exc:      # card D8-2 (outside review, M9): shutil.Error, a dangling link among them, is an OSError
        shutil.rmtree(work, ignore_errors=True)                         # this run's own copy; nothing has run in it
        print("REFUSED: " + out + " cannot be copied to work in (" + _said(exc) + "); it is unchanged", flush=True)
        return 2
    kept, kept_claims, log_lines = [], {}, []
    try:                    # card S1-R3: the copy is what is checked, so a later change to out cannot slip in
        if start > 0:
            kept_claims, log_lines, kept = check_reuse(work, config, start)
            check_versions(kept, versions, proof_stages(kept, kept_claims))
            check_kept_proofs(kept, kept_claims)        # card S1-R5
    except StageRefused as exc:
        shutil.rmtree(work)                             # this run's own copy; nothing has run in it
        print("REFUSED: " + str(exc), flush=True)
        return 2
    try:
        status = run_stages(work, config, start, kept, kept_claims, log_lines, versions, command, t_start, begin)
        refusal = loaded_origins_refusal(ROOT)          # modules the stages loaded on the way
        if refusal:
            raise DynamicImportRefused(refusal)
        if lock_holder(out) != run_id:
            raise StageRefused(out + LOCK + " no longer holds this run's id " + run_id)
        final_check(work)                               # card S1-R5: the last check, beside the publish
    except (DynamicImportRefused, StageRefused) as exc:
        print("REFUSED: " + str(exc) + "; " + out + " is unchanged; the unfinished run is in " + work, flush=True)
        return 2
    failed = publish(work, out, run_id)
    if failed:
        print("NOT PUBLISHED: " + failed, flush=True)
        return 2
    return status


def run_stages(out, config, start, kept, kept_claims, log_lines, versions, command, t_start, begin=None):
    """Run STAGES[start:] into out (main's staging folder) after the verified prefix `kept`, write the report, the
    open statements and the manifest; 1 if a check failed, else 0. Card S1-R5: begin, the read-log and open-log
    positions where main began; the reads since then and those made while this file was imported are the startup
    reads every stage counts among its inputs, and a stage that opened a repository file other than through util is
    refused."""
    begin = (read_mark(), opens_mark()) if begin is None else begin
    log_path = os.path.join(out, "holdout_log.jsonl")
    if start == 0:
        clean(out)
        for name in (MANIFEST,):
            if os.path.exists(os.path.join(out, name)):
                os.remove(os.path.join(out, name))
    else:
        nfiles = sum(len(s["files"]) for s in kept)
        print("reusing stages " + ", ".join(STAGES[:start]) + " after checking " + str(nfiles) + " file hashes and "
              "their claim and look-log segments; rerunning " + ", ".join(STAGES[start:]), flush=True)
        old_log = _lines(log_path)
        if len(old_log) > len(log_lines):
            print("replacing " + str(len(old_log) - len(log_lines)) + " look-log lines of the rerun stages; one look "
                  "means one look per run of a stage", flush=True)
        for rel in store_order():
            path = os.path.join(out, *rel.split("/"))
            if rel in kept_claims:
                _rewrite(path, kept_claims[rel])
            elif os.path.exists(path):
                os.remove(path)
        _rewrite(log_path, log_lines)
        for name in STAGES[start:]:
            for sub in STAGE_DIRS[name]:
                d = os.path.join(out, sub)
                if os.path.isdir(d):
                    for fn in os.listdir(d):
                        if fn.endswith(".json") or fn.endswith(".json.gz"):
                            os.remove(os.path.join(d, fn))
        for name in ("REPORT.md", MANIFEST, UNKNOWNS):
            if os.path.exists(os.path.join(out, name)):
                os.remove(os.path.join(out, name))
        stale = [s["name"] for s in kept if s["code_version"] != versions[s["name"]]]
        if stale:
            print("note: the reused Track A stages " + ", ".join(stale) + " were produced by another code version than "
                  "this run's (informational for Track A; the report lists every version)", flush=True)
    ctx = Ctx(config, out, None, log_path, None, command, t_start)
    runners = {"A1-A2": stage_a1a2, "A3": stage_a3, "A4": stage_a4, "A5": stage_a5, "A6a": stage_a6a,
               "A6b": stage_a6b, "A6c": stage_a6c}
    manifest = {"config": config, "stages": list(kept)}
    order = store_order()
    store = None
    startup = list(DISPATCHER_READS) + reads_since(begin[0])        # card S1-R5
    early = foreign_opens(out, DISPATCHER_OPENS)
    if early:
        raise StageRefused("run_all.py opened " + early[0] + " other than through util while it was imported, so the "
                           "file is not among any stage's inputs (card S1-R5); read it through util.read_bytes")
    for name in STAGES[start:]:
        rel = stage_store(name)
        path = os.path.join(out, *rel.split("/"))
        prior = [os.path.join(out, *r.split("/")) for r in order[:order.index(rel)]]
        fresh = start == 0 or rel not in kept_claims
        ctx.version = versions[name]
        c0, l0 = len(_lines(path)), len(_lines(log_path))
        if name in WORKERS:             # card S1-R4: a Track B stage runs in an interpreter of its own
            res = run_worker(name, ctx, path, prior, fresh)
            store = Store(path, prior=prior)
            inputs, interp = res["inputs"], res["interpreter"]
            print(name + " done: %d claims [%s]" % (res["claims"], seconds(t_start)), flush=True)
        else:
            if store is None or store.path != path:
                store = Store(path, fresh=fresh, prior=prior)
            ctx.store, ctx.read_mark = store, read_mark()     # card S1-R4: every file the stage reads, from here
            ctx.startup_reads, ctx.opens_mark = startup, opens_mark()                   # card S1-R5
            ctx.gate_mark = gate_mark()                       # card S1-R6: and the gate reader's reads, apart
            runners[name](ctx)
            foreign = foreign_opens(out, opens_since(ctx.opens_mark))
            if foreign:
                raise StageRefused("stage " + name + " opened " + foreign[0] + " other than through util, so the file "
                                   "is not among its inputs (card S1-R5); read it through util.read_bytes")
            inputs, interp = stage_inputs(out, all_stage_reads(ctx)), interpreter()     # card S1-R6: data and gate
        cl, ll = _lines(path), _lines(log_path)
        manifest["stages"].append({"name": name, "code_version": ctx.version,
                                   "claims": {"file": rel, "lines": len(cl) - c0, "sha256": _segment_sha(cl[c0:])},
                                   "log": {"lines": len(ll) - l0, "sha256": _segment_sha(ll[l0:])},
                                   "files": stage_files(out, name), "inputs": inputs,
                                   "inputs_sha256": sha256_of_obj(inputs), "interpreter": interp})
    # card S1-R5: the check that every input and kept code file is unchanged moved to final_check, after the report
    # and beside the publish (Codex Q's S1-R4 finding 1)
    paths = store_paths(out)
    report = build_report(paths, log_path)
    write_text(os.path.join(out, "REPORT.md"), report + "\n")
    unknowns_sha = write_json(out, UNKNOWNS, unknown_statements(paths))
    # card D8-2 (outside review, M8): in the manifest, so that --check and the last check verify both
    manifest["outputs"] = {"REPORT.md": sha256_hex(report + "\n"), UNKNOWNS: unknowns_sha}
    manifest["outputs_version"] = versions[STAGES[0]]
    write_text(os.path.join(out, MANIFEST), canonical_json(manifest) + "\n")
    print("claims: %d; report written; elapsed %s" % (len(store.records), seconds(t_start)), flush=True)
    if ctx.failures:
        print("FAILURES:", flush=True)
        for f in ctx.failures:
            print("  " + f, flush=True)
        return 1
    return 0


def stage_a3(ctx):
    n = run_a3(ctx.config, ctx.store, ctx.add, ctx.evidence, ctx.log_path, ctx.failures, ctx.out, ctx.pindex,
               ctx.t_start)
    print("A3 done: %d claims [%s]" % (n, seconds(ctx.t_start)), flush=True)


def stage_a4(ctx):
    n = run_a4(ctx.config, ctx.add, ctx.evidence, ctx.failures, ctx.out, ctx.t_start)
    print("A4 done: %d claims [%s]" % (n, seconds(ctx.t_start)), flush=True)


def stage_a5(ctx):
    before = len(ctx.store.records)
    run_a5(ctx)
    print("A5 done: %d claims [%s]" % (len(ctx.store.records) - before, seconds(ctx.t_start)), flush=True)


def stage_a1a2(ctx):
    config, out, store, log_path, failures, pindex = ctx.config, ctx.out, ctx.store, ctx.log_path, ctx.failures, ctx.pindex
    add, evidence, t_start = ctx.add, ctx.evidence, ctx.t_start
    sizes = CONFIGS[config]
    cache = ValueCache(PARAMS)
    for k in sorted(sizes):
        # ---------------- census ----------------
        nmax = sizes[k]
        graphs = enumerate_census(k, nmax)
        N = len(graphs)
        rec = census_record(k, nmax, graphs)
        cid = census_id(rec)
        crel = "census/k" + str(k) + ".json"
        ch = write_json(out, crel, rec)
        burn = burnside_count(k, nmax)
        ok = burn == N
        if not ok:
            failures.append("census k=" + str(k) + " Burnside mismatch")
        census_claim = add(
            {"type": "census", "applies_to": cid, "k": k, "n_max": nmax, "count": N,
             "generator": GENERATOR, "census_sha256": rec["sha256"]},
            "The census " + cid + " lists every simple graph with " + str(k) + " labelled boundary vertices and "
            "at most " + str(nmax) + " vertices, one per isomorphism class fixing the boundary.",
            cid, "enumerated-with-coverage" if ok else "observation",
            evidence({}, {crel: ch}, "skeinlab.census.burnside_count (orbit count by Burnside's lemma)",
                     ("pass: " if ok else "FAIL: ") + str(burn) + " orbits vs " + str(N) + " graphs",
                     coverage="every edge subset of K_n enumerated for each n", burnside_count=burn),
            gives="yes" if ok else "no")
        nr = min(N, RANDOM_CAP)
        if nr < N:
            sub_body = {"parent": cid, "rule": "the first " + str(nr) + " graphs in census order",
                        "graphs": rec["graphs"][:nr]}
            rid = "census-subset:k=" + str(k) + ",first" + str(nr) + ":" + sha256_of_obj(sub_body)
            srel = "census/k" + str(k) + "-first" + str(nr) + ".json"
            sh = write_json(out, srel, sub_body)
            rand_scope_claim = add(
                {"type": "census-subset", "applies_to": rid, "parent": cid, "k": k, "count": nr,
                 "rule": sub_body["rule"]},
                "The subset " + rid + " is the first " + str(nr) + " graphs of census " + cid + " in census order.",
                rid, "computed", evidence({crel: ch}, {srel: sh}, "none (definition)", "n/a"), gives="yes",
                rests_on=[census_claim])
        else:
            rid, rand_scope_claim = cid, census_claim
        print("census k=%d n_max=%d: %d graphs [%s]" % (k, nmax, N, seconds(t_start)), flush=True)

        # ---------------- A1b: tables and certified ranks ----------------
        vt = build_value_table(cache, graphs, graphs)
        print("  value table built; %d isomorphism classes cached [%s]" % (len(cache.cache), seconds(t_start)), flush=True)
        info = {}
        for name, fn, conv in PARAMS:
            p_i = pindex[name]
            if name == RANDOM:
                T = [row[:nr] for row in project(vt[:nr], p_i)]
                scope, scope_claim = rid, rand_scope_claim
            else:
                T = project(vt, p_i)
                scope, scope_claim = cid, census_claim
            sym = is_symmetric(T)
            if not sym:
                failures.append("table " + name + " k=" + str(k) + " not symmetric")
            trel = "tables/" + name + "-k" + str(k) + ".json.gz"
            tsha = sha256_of_obj(T)
            th = write_json(out, trel, {"param": name, "k": k, "census": scope, "table_sha256": tsha, "table": T})
            tclaim = add(
                {"type": "table", "applies_to": scope, "param": name, "convention": conv,
                 "parallel_edges": PARALLEL_EDGE_CONVENTION, "k": k, "rows": len(T), "table_sha256": tsha},
                "The table T[G][H] = " + name + "(glue(G, H)) over " + scope + " (" + str(len(T)) + " x " +
                str(len(T)) + ") has SHA-256 " + tsha + " and is symmetric.",
                scope, "computed",
                evidence({crel: ch}, {trel: th},
                         "none for the values (skeinlab.params, unit-tested against literal enumeration "
                         "in tests/test_params.py); symmetry T = T^T checked here, every entry computed",
                         "symmetric" if sym else "NOT symmetric"),
                gives="yes" if sym else "no", rests_on=[scope_claim])
            certs, results = [], []
            for p in FIELDS:
                cert = certify_rank(T, p)
                certs.append(cert)
                results.append(check_certificate(T, cert, p))
            krel = "certs/" + name + "-k" + str(k) + ".json.gz"
            kh = write_json(out, krel, {"param": name, "k": k, "table_sha256": tsha, "certificates": certs})
            rank_ids = {}
            q_rank = None
            for p, cert, (ok, why) in zip(FIELDS, certs, results):
                fld = field_name(p)
                if not ok:
                    failures.append("certificate " + name + " k=" + str(k) + " " + fld + ": " + why)
                if p is None and ok:
                    q_rank = cert["rank"]
                kind, gives, extra = rank_outcome(ok, why)
                rank_ids[fld] = add(
                    {"type": "table-rank", "applies_to": scope, "param": name, "convention": conv,
                     "k": k, "field": fld, "rank": cert["rank"], "rows": len(T),
                     "table_sha256": tsha, "bound_on_connection_rank": "lower"},
                    rank_text(fld, len(T), name, scope, cert["rank"], k),
                    scope, kind,
                    evidence({trel: th}, {krel: kh}, CHECKER, ("pass: " if ok else "FAIL: ") + why,
                             proposer="skeinlab.linalg.certify_rank (" + cert["method"] + ")", **extra),
                    gives=gives, rests_on=[tclaim])
            if name.startswith("proper-colourings-q") and q_rank is not None:
                q = int(name[len("proper-colourings-q"):])
                expected = sum(stirling2(k, j) for j in range(1, q + 1))
                add({"type": "expected-comparison", "applies_to": cid, "param": name, "q": q, "k": k,
                     "field": "Q", "expected_value": expected,
                     "expected_source": "number of partitions of {1..k} into at most q blocks, "
                                        "sum of S(k, j) for j = 1..q (run_all.stirling2)",
                     "role": "comparison, not evidence"},
                    "Comparison: the certified rank over Q of the " + name + " table on census " + cid +
                    " equals the number of partitions of {1..k} into at most q blocks, " + str(expected) + ".",
                    cid, "observation",
                    evidence({krel: kh}, {}, "none (comparison)", "agree" if q_rank == expected else "differ",
                             certified_rank=q_rank),
                    gives="yes" if q_rank == expected else "no", rests_on=[rank_ids["Q"]])
            if (name, k) in CONTROL_TARGETS:
                for p, cert in zip(FIELDS, certs):
                    if p not in CONTROL_FIELDS:
                        continue
                    for cname, Tc, bad, note in corrupt_controls(T, cert):
                        formal = {"type": "checker-control", "applies_to": scope, "control": cname,
                                  "param": name, "k": k, "field": field_name(p), "table_sha256": tsha,
                                  "corruption": note}
                        text = ("The checker refuses control " + cname + " (" + note + ") for the " + name +
                                " table on " + scope + " over " + field_name(p) + ".")
                        if bad is None:
                            add(formal, text, scope, "computed",
                                evidence({trel: th}, {}, CHECKER, "not run", stop="not constructible: " + note),
                                gives="unknown")
                            continue
                        acc, why = check_certificate(Tc, bad, p)
                        if acc:
                            failures.append("control " + cname + " " + name + " k=" + str(k) + " " +
                                            field_name(p) + " accepted")
                        add(formal, text, scope, "computed",
                            evidence({trel: th}, {}, CHECKER, "ACCEPTED" if acc else "refused", reason=why),
                            gives=control_outcome(acc))
            info[name] = (scope, tsha, trel, th, rank_ids["Q"], tclaim, scope_claim)
            print("  %-22s N=%-4d ranks Q/GF(2)/GF(p) = %s  [%s]" % (
                name, len(T), "/".join(str(c["rank"]) for c in certs), seconds(t_start)), flush=True)

        # ---------------- A2 ----------------
        a2_claims = run_a2(k, nmax, FRESH_M[config], graphs, vt, info, cache, pindex, nr, rid, cid, crel, ch,
                           store, add, evidence, log_path, failures, out, t_start)
        print("  A2 done: %d claims [%s]" % (a2_claims, seconds(t_start)), flush=True)
        del vt


def fresh_values(new, gl, disc):
    """After the look only: values of every gluing new x discovery and new x new (h <= h2).

    A value cache of its own, so every value on a new piece is computed here, after the look."""
    fc = ValueCache(PARAMS)
    nd = [[fc.values(glue(H, gl[x])) for x in disc] for H in new]
    nn = [[None] * h + [fc.values(glue(new[h], new[h2])) for h2 in range(h, len(new))] for h in range(len(new))]
    return nd, nn


def run_a2(k, nmax, m, graphs, vt, info, cache, pindex, nr, rid, cid, crel, ch, store, add, evidence, log_path,
           failures, out, t_start):
    before = len(store.records)
    pieces = {}  # scope -> (graphs, disc, held, disc_id, split_claim)
    for scope, gl in ((cid, graphs), (rid, graphs[:nr])):
        if scope in pieces:
            continue
        disc, held = A.split(gl)
        disc_id = "discovery:" + sha256_of_obj({"census": scope, "rule": A.SPLIT_RULE, "indices": disc})
        split_claim = add(
            {"type": "split", "applies_to": scope, "k": k, "rule": A.SPLIT_RULE, "discovery": len(disc),
             "held_out": len(held), "discovery_id": disc_id,
             "held_out_sha256": sha256_of_obj(held)},
            "Split of " + scope + " by a fixed hash rule: " + str(len(disc)) + " discovery pieces (" + disc_id +
            "), " + str(len(held)) + " held out.",
            scope, "computed", evidence({crel: ch}, {}, "none (definition)", "n/a"), gives="yes")
        pieces[scope] = (gl, disc, held, disc_id, split_claim)

    # the new-piece protocol object exists before anything is frozen; its pieces do not
    fresh_ho = HeldOut.fresh(k, nmax + 1, m, log_path, store.ids)

    # basis, frozen prediction (discovery block only), frozen new-piece conjecture
    frozen = {}
    for name, _, conv in PARAMS:
        scope, tsha, trel, th = info[name][:4]
        gl, disc, held, disc_id, split_claim = pieces[scope]
        p_i = pindex[name]
        D = [[vt[i][j][p_i] for j in disc] for i in disc]
        cert = certify_rank(D, None)
        ok, why = check_certificate(D, cert, None)
        if not ok:
            failures.append("discovery certificate " + name + " k=" + str(k) + ": " + why)
        R = [disc[x] for x in cert["basis_rows"]]
        M = [[vt[a][b][p_i] for b in R] for a in R]
        m_ok, m_how = det_nonzero_q(M) if R else (True, "empty")
        if not m_ok:
            failures.append("basis Gram block singular " + name + " k=" + str(k))
        brel = "a2/basis-" + name + "-k" + str(k) + ".json.gz"
        bh = write_json(out, brel, {"param": name, "k": k, "discovery": disc, "basis": R, "M": M,
                                    "discovery_certificate": cert})
        kind, gives, extra = rank_outcome(ok, why)
        drank = add(
            {"type": "table-rank", "applies_to": disc_id, "param": name, "convention": conv, "k": k, "field": "Q",
             "rank": cert["rank"], "rows": len(disc), "table_sha256": sha256_of_obj(D),
             "bound_on_connection_rank": "lower", "block": "discovery"},
            rank_text("Q", len(disc), name, disc_id, cert["rank"], k, what="discovery block of the gluing table"),
            disc_id, kind,
            evidence({trel: th}, {brel: bh}, CHECKER, ("pass: " if ok else "FAIL: ") + why, **extra),
            gives=gives, rests_on=[split_claim])
        stores = len(R) >= len(disc)
        common = {"param": name, "k": k, "basis": R, "basis_size": len(R), "discovery_size": len(disc),
                  "M_sha256": sha256_of_obj(M), "rule": PREDICTION}
        conj = add(
            dict(common, type="gluing-prediction", applies_to=disc_id, presented_as="candidate",
                 holds_on="every entry of the discovery block"),
            "Prediction rule for " + name + " at k = " + str(k) + ", fitted on the discovery census " + disc_id +
            " with " + str(len(R)) + " basis pieces: every entry of the discovery block equals v(G) M^-1 v(H)^t. "
            "Frozen before every look." + (" This summary stores the answers (basis = every discovery piece)."
                                           if stores else ""),
            disc_id, "computed" if m_ok else "estimate",
            evidence({trel: th}, {brel: bh}, CHECKER, "follows from the discovery block's certificate and M nonsingular",
                     M_nonsingular=m_how, **({} if m_ok else {"stop": "M singular"})),
            gives="yes" if m_ok else "unknown", rests_on=[drank])
        fresh_formal = dict(common, type="fresh-prediction", applies_to=disc_id, presented_as="candidate",
                            fresh_split=fresh_ho.split_id,
                            holds_on="f(glue(H, X)) for every new piece H and discovery piece X outside the basis, "
                                     "and f(glue(H, H')) for all new pieces H, H'; v(H) from H's values on the basis")
        fresh_text = ("For " + name + " at k = " + str(k) + ", the frozen prediction from discovery census " + disc_id +
                      " holds on the new pieces of " + fresh_ho.split_id + " (graphs with " + str(nmax + 1) +
                      " vertices, outside every certified table): f(glue(H, X)) and f(glue(H, H')) equal "
                      "v(H) M^-1 v(X)^t and v(H) M^-1 v(H')^t, v(H) from H's values on the basis pieces only.")
        fq = add(fresh_formal, fresh_text, disc_id, "conjecture",
                 evidence({brel: bh}, {}, "none yet: frozen before the look",
                          "not run", stop="conjecture, frozen before the look; tested by the post-look piece"),
                 gives="unknown", rests_on=[conj])
        frozen[name] = (conj, R, disc, scope, fresh_formal, fresh_text, fq, brel, bh)

    # census look: discovery block versus full table (consistency, review I3)
    held_items = []
    for scope, (gl, disc, held, disc_id, _) in sorted(pieces.items()):
        held_items += [[scope, i, gl[i].n, [list(e) for e in gl[i].edges]] for i in held]
    ho = HeldOut(held_items, log_path, store.ids)
    items = ho.look([frozen[name][0] for name, _, _ in PARAMS])
    for name, _, _ in PARAMS:
        conj, R, disc, scope = frozen[name][:4]
        held = [x[1] for x in items if x[0] == scope]
        T = _Rows(vt, pindex[name])
        try:
            res = A.prediction_check(T, R, held, disc)
        except A.InverseRefused as exc:
            failures.append("inverse refused " + name + " k=" + str(k) + ": " + str(exc))
            res = None
        # card D8-2: the prediction by its statement id; its claim id changes with every code version, and the id of this
        # statement would change with it (as card A6-R4 found for A6's statements)
        base = {"type": "discovery-reaches-rank", "applies_to": scope, "param": name, "k": k,
                "prediction": store_statement(store, conj),
                "split": ho.split_id, "basis_size": len(R), "discovery_size": len(disc)}
        text = ("The frozen " + name + " prediction at k = " + str(k) + " holds on every held-out pair of split " +
                ho.split_id + " of " + scope + " (equivalently, the discovery block reaches the full table's rank; "
                "both ranks were certified before the look, so this is a consistency check).")
        if res is None:
            add(base, text, scope, "computed", evidence({}, {}, "skeinlab.algebra.prediction_check", "not run",
                                                         stop="inverse refused"), gives="unknown", rests_on=[conj])
            continue
        gives, extra = check_outcome(res["failures_HH"] + res["failures_HD"], res["unproved_HH"] + res["unproved_HD"])
        add(base, text, scope, "computed",
            evidence({}, {}, "exact integer comparison (skeinlab.algebra.prediction_check; inverse checked by "
                     "linalg_check.check_integer_inverse / check_mod_inverse)", res["method"], **dict(res, **extra)),
            gives=gives, rests_on=[conj])

    # genuine held-out look: new pieces, generated inside the look
    new = fresh_ho.look([frozen[name][6] for name, _, _ in PARAMS])
    frel = "a2/fresh-k" + str(k) + ".json"
    fh = write_json(out, frel, {"k": k, "split": fresh_ho.split_id, "rule": FRESH_RULE,
                                "pieces": [[g.n, [list(e) for e in g.edges]] for g in new]})
    full_disc = pieces[cid][1]
    nd, nn = fresh_values(new, graphs, full_disc)
    classes = {c: sum(1 for g in new if piece_class(g) == c) for c in ("floating", "one", "several")}
    print("  fresh look: %d new pieces evaluated [%s]" % (len(new), seconds(t_start)), flush=True)
    col = {x: t for t, x in enumerate(full_disc)}
    for name, _, _ in PARAMS:
        conj, R, disc, scope, fresh_formal, fresh_text, fq, brel, bh = frozen[name]
        p_i = pindex[name]
        R, M = basis_block(vt, R, p_i)
        stored = store_formal(store, fq)
        if sha256_of_obj(M) != stored["M_sha256"] or R != stored["basis"]:
            # review R1-N4: the check must use exactly the frozen R and M
            failures.append("frozen R or M differs at the fresh check " + name + " k=" + str(k))
            add(fresh_formal, fresh_text, disc_id_of(pieces, scope), "computed",
                evidence({brel: bh, frel: fh}, {}, "skeinlab.algebra.fresh_prediction_check", "not run",
                         stop="R or M differs from the frozen values"), gives="unknown", rests_on=[conj])
            continue
        v_disc = {x: [vt[x][b][p_i] for b in R] for x in disc}
        new_rows = [[row[col[x]][p_i] for x in disc] for row in nd]
        new_new = [[None if c is None else c[p_i] for c in row] for row in nn]
        try:
            res = A.fresh_prediction_check(R, M, disc, v_disc, new_rows, new_new)
        except A.InverseRefused as exc:
            failures.append("inverse refused (fresh) " + name + " k=" + str(k) + ": " + str(exc))
            add(fresh_formal, fresh_text, disc_id_of(pieces, scope), "computed",
                evidence({brel: bh, frel: fh}, {}, "skeinlab.algebra.fresh_prediction_check", "not run",
                         stop="inverse refused"), gives="unknown", rests_on=[conj])
            continue
        gives, extra = check_outcome(res["failures_ND"] + res["failures_NN"], res["unproved_ND"] + res["unproved_NN"])
        add(fresh_formal, fresh_text, disc_id_of(pieces, scope), "computed",
            evidence({brel: bh, frel: fh}, {}, "exact integer comparison (skeinlab.algebra.fresh_prediction_check; "
                     "inverse checked by linalg_check; R and M checked against the frozen values)", res["method"],
                     new_pieces=len(new), new_piece_classes=classes,
                     reading="a pass means rank(discovery and new block) = r", **dict(res, **extra)),
            gives=gives, rests_on=[conj])

    # algebra and refutation pairs, structured parameters only, discovery data only
    for name, _, _ in PARAMS:
        if name == RANDOM:
            continue
        conj, R, disc, scope = frozen[name][:4]
        p_i = pindex[name]
        T = _Rows(vt, p_i)
        did = disc_id_of(pieces, scope)
        base = {"applies_to": did, "param": name, "k": k, "basis_size": len(R)}
        texts = {
            "closure": "Closure holds for " + name + " at k = " + str(k) + " on the basis of " + str(len(R)) +
                       " pieces: the row of every basis product G_i.G_j is an exact combination of the basis rows on "
                       "every column of the discovery census " + did + ".",
            "commutative": "The structure constants of " + name + " at k = " + str(k) + " on this basis are "
                           "commutative (a sanity check of parameter invariance). Scope: the discovery census " + did + ".",
            "associative": "The structure constants of " + name + " at k = " + str(k) + " on this basis are "
                           "associative over all r^3 triples (a consistency check). Scope: the discovery census " +
                           did + ".",
        }
        if len(R) > A.ALGEBRA_R_MAX or not R:
            stop = ("budget: basis size " + str(len(R)) + " > " + str(A.ALGEBRA_R_MAX)) if R else "empty basis"
            for prop in ("closure", "commutative", "associative"):
                add(dict(base, type="algebra-" + prop), texts[prop], did, "computed",
                    evidence({}, {}, "none", "not run", stop=stop), gives="unknown", rests_on=[conj])
            continue
        basis = [graphs[b] for b in R]
        try:
            d, Nc, closure_fail = A.structure_constants(cache, p_i, basis, R, T, disc, [graphs[x] for x in disc])
        except A.InverseRefused as exc:
            failures.append("inverse refused (algebra) " + name + " k=" + str(k) + ": " + str(exc))
            for prop in ("closure", "commutative", "associative"):
                add(dict(base, type="algebra-" + prop), texts[prop], did, "computed",
                    evidence({}, {}, "none", "not run", stop="inverse refused"), gives="unknown", rests_on=[conj])
            continue
        comm = A.commutative(Nc)
        assoc, wit = A.associative(Nc)
        arel = "a2/algebra-" + name + "-k" + str(k) + ".json.gz"
        ah = write_json(out, arel, {"param": name, "k": k, "basis": R, "denominator": d, "N": Nc,
                                    "closure_failures": closure_fail})
        chk = ("exact integer recombination on every discovery column; exact tensor identities; inverse checked by "
               "linalg_check.check_integer_inverse")
        outcomes = algebra_outcomes(closure_fail, comm, assoc)
        measured = {"closure": {"failures": len(closure_fail)}, "commutative": {"denominator": d},
                    "associative": {"witness": wit}}
        extra_formal = {"closure": {"products": len(R) ** 2, "columns": len(disc)}}
        for prop in ("closure", "commutative", "associative"):
            gives, extra = outcomes[prop]
            add(dict(base, type="algebra-" + prop, **extra_formal.get(prop, {})), texts[prop], did, "computed",
                evidence({}, {arel: ah}, chk, "not run" if gives == "unknown" else "computed",
                         **dict(measured[prop], **extra)),
                gives=gives, rests_on=[conj])

    for name, fn, _ in PARAMS:
        if name == RANDOM:
            continue
        p_i = pindex[name]
        T = _Rows(vt, p_i)
        wit = A.refutation_pair(cache, p_i, graphs, T)
        tclaim, census_claim = info[name][5], info[name][6]
        if wit is None:
            # review R1-N1: recheck the negative directly, without the value cache or canonical forms
            direct = direct_refutation_search(fn, graphs)
            if direct is not None:
                failures.append("refutation negative recheck " + name + " k=" + str(k))
            gives, extra = ("no", {}) if direct is None else (
                "unknown", {"stop": "direct recheck found a pair the cached search missed: " + str(list(direct))})
            add({"type": "refutation-pair-exists", "applies_to": cid, "param": name, "k": k},
                "The census " + cid + " contains two pieces with the same " + name + " value whose gluing rows differ.",
                cid, "computed",
                evidence({crel: ch}, {}, "exhaustive search over every pair of census pieces with equal value "
                         "(skeinlab.algebra.refutation_pair), rechecked by run_all.direct_refutation_search (the "
                         "parameter function on every piece and every gluing, no cache, no canonical form)",
                         "none found" if direct is None else "searches disagree", **extra),
                gives=gives, rests_on=[census_claim, tclaim])
            continue
        g1, g2, h, val = wit
        # independent recomputation: the parameter function on the actual graphs, no cache or canon
        f1, f2 = fn(as_mgraph(graphs[g1])), fn(as_mgraph(graphs[g2]))
        t1, t2 = fn(glue(graphs[g1], graphs[h])), fn(glue(graphs[g2], graphs[h]))
        good = f1 == f2 == val and t1 == T[g1][h] and t2 == T[g2][h] and t1 != t2
        if not good:
            failures.append("refutation pair recheck " + name + " k=" + str(k))
        gives, extra = recheck_outcome(good)
        add({"type": "refutation-pair", "applies_to": cid, "param": name, "k": k, "G1": g1, "G2": g2, "H": h,
             "G1_form": [graphs[g1].n, [list(e) for e in graphs[g1].edges]],
             "G2_form": [graphs[g2].n, [list(e) for e in graphs[g2].edges]],
             "H_form": [graphs[h].n, [list(e) for e in graphs[h].edges]]},
            "Storing only the count is not enough for " + name + " at k = " + str(k) + ": pieces " + str(g1) + " and " +
            str(g2) + " of census " + cid + " have equal values, and glued to piece " + str(h) + " their values differ.",
            cid, "computed",
            evidence({crel: ch}, {}, "recomputed by the parameter function directly on the three graphs and two gluings "
                     "(no value cache, no canonical form)", "pass" if good else "FAIL",
                     f_G1=f1, f_G2=f2, glued_G1=t1, glued_G2=t2, **extra),
            gives=gives, rests_on=[census_claim, tclaim])
    return len(store.records) - before


def a3_values(graphs, t, params=None, planted_column=True):
    """Edit values (seven tuples of all parameters) and the planted column for each instance."""
    vc = ValueCache(PARAMS if params is None else params)
    vals, planted = [], []
    for g in graphs:
        ed = I.edits(g)
        vals.append([vc.values(x) for x in ed])
        planted.append(I.matchings_up_to(ed[5], t) if planted_column else None)
    return vals, planted


def tagged(add, tag):
    """add(...) with formal["milestone"] = tag (A6 reuses the A3 and A5 code for new parameters;
    the tag keeps their statements apart from A3's and A5's)."""
    if tag is None:
        return add

    def f(formal, *args, **kw):
        return add(dict(formal, milestone=tag), *args, **kw)
    return f


def run_a3(config, store, add, evidence, log_path, failures, out, pindex, t_start, params=None, tag=None,
           outdir="a3"):
    """A3, or with params/tag the same identity search for other parameters (A6): no planted
    control and no literature comparisons then (the random control runs alongside)."""
    before = len(store.records)
    add = tagged(add, tag)
    if params is None:
        params = PARAMS
    else:
        pindex = {name: i for i, (name, _, _) in enumerate(params)}
    nmax, m = A3_NMAX[config], A3_M[config]
    t = (nmax - 1) // 2
    graphs = I.instance_census(nmax)
    forms = [[g.n, [list(e) for e in g.edges]] for g in graphs]
    body = {"rule": I.INSTANCE_RULE, "n_max": nmax, "instances": forms}
    iid = "instances:n<=" + str(nmax) + ":" + sha256_of_obj(body)
    irel = outdir + "/instances.json"
    ih = write_json(out, irel, body)
    burn = burnside_count(2, nmax) - burnside_count(2, 2)
    ok = burn == len(graphs)
    if not ok:
        failures.append("A3 instance census Burnside mismatch")
    census_claim = add(
        {"type": "instance-census", "applies_to": iid, "n_max": nmax, "count": len(graphs), "rule": I.INSTANCE_RULE,
         "edits": I.EDIT_CONVENTIONS},
        "The census " + iid + " lists every simple graph with 3 <= n <= " + str(nmax) + " vertices and a marked ordered "
        "pair (u, v), one per isomorphism class fixing u and v.",
        iid, "enumerated-with-coverage" if ok else "observation",
        evidence({}, {irel: ih}, "census.burnside_count(2, n_max) - burnside_count(2, 2) (Burnside's lemma)",
                 ("pass: " if ok else "FAIL: ") + str(burn) + " orbits vs " + str(len(graphs)) + " instances",
                 burnside_count=burn),
        gives="yes" if ok else "no")
    vals, planted_vals = a3_values(graphs, t, params, tag is None)
    by_class = {c: [i for i, g in enumerate(graphs) if I.instance_class(g) == c] for c in ("edge", "non-edge")}
    print("%s census: %d instances (edge %d, non-edge %d), edit values computed [%s]" % (
        tag or "A3", len(graphs), len(by_class["edge"]), len(by_class["non-edge"]), seconds(t_start)), flush=True)

    ho = HeldOut.instances(nmax + 1, m, log_path, store.ids, tag=tag)
    frozen = []   # (frozen claim id, class, parameter index or None for planted, vector, formal, text, census claim)
    spans = {}
    table = []
    for name, _, conv in params:
        p = pindex[name]
        for cls in ("edge", "non-edge"):
            names = list(I.EDIT_NAMES[cls])
            rows = [[vals[i][c][p] for c in range(7)] for i in by_class[cls]]
            cert = certify_rank(rows, None)
            okc, why = check_certificate(rows, cert, None)
            if not okc:
                failures.append("A3 edit-matrix certificate " + name + " " + cls + ": " + why)
            kind, gives, extra = rank_outcome(okc, why)
            rank_claim = add(
                {"type": "edit-matrix-rank", "applies_to": iid, "param": name, "class": cls, "columns": names,
                 "field": "Q", "rank": cert["rank"], "rows": len(rows), "matrix_sha256": sha256_of_obj(rows),
                 "convention": conv},
                "Over Q, the " + str(len(rows)) + " x 7 matrix of " + name + " values of the seven edits on the " + cls +
                " instances of " + iid + " has rank exactly " + str(cert["rank"]) + "; its linear identities form a "
                "space of dimension " + str(7 - cert["rank"]) + ".",
                iid, kind, evidence({irel: ih}, {}, CHECKER, ("pass: " if okc else "FAIL: ") + why, **extra),
                gives=gives, rests_on=[census_claim])
            rank, circuits, chosen = I.search(rows)
            if rank != cert["rank"]:
                failures.append("A3 search rank differs from the certified rank " + name + " " + cls)
            vectors = []
            for ci, (S, v) in enumerate(circuits):
                vec = I.full_vector(S, v, 7)
                fails = I.failures_of(rows, vec)
                if fails:
                    failures.append("A3 identity fails on its own census " + name + " " + cls)
                txt = I.identity_text("f", names, vec)
                formal = {"type": "identity", "applies_to": iid, "param": name, "class": cls, "columns": names,
                          "coefficients": vec, "support": len(S), "planted": False, "convention": conv}
                icl = add(formal, "On every " + cls + " instance of " + iid + ", with f = " + name + ": " + txt + ".",
                          iid, "computed",
                          evidence({irel: ih}, {}, "direct exact evaluation on every instance "
                                   "(skeinlab.identities.failures_of)", "computed", instances=len(rows),
                                   failures=len(fails), in_reduced_basis=ci in chosen),
                          gives="no" if fails else "yes", rests_on=[census_claim])
                vectors.append(vec)
                hformal = dict(formal, type="identity-heldout", heldout=ho.split_id)
                htext = ("With f = " + name + ", the identity " + txt + " holds on every " + cls + " instance of the "
                         "held-out set " + ho.split_id + " (instances on " + str(nmax + 1) + " vertices).")
                hq = add(hformal, htext, iid, "conjecture",
                         evidence({irel: ih}, {}, "none yet: frozen before the look", "not run",
                                  stop="conjecture, frozen before the look; tested by the post-look piece"),
                         gives="unknown", rests_on=[icl])
                frozen.append((hq, cls, p, vec, hformal, htext, icl))
                table.append({"param": name, "class": cls, "coefficients": vec, "text": txt, "basis": ci in chosen})
            span_ok = okc and len(chosen) == 7 - cert["rank"]
            spans[(name, cls)] = (vectors, add(
                {"type": "identity-span", "applies_to": iid, "param": name, "class": cls, "columns": names,
                 "identities": vectors},
                "The " + str(len(vectors)) + " listed minimal-support identities of " + name + " on the " + cls +
                " instances of " + iid + " span every linear identity among the seven edit values there.",
                iid, "computed",
                evidence({irel: ih}, {}, "exhaustive search over all 127 column supports (skeinlab.identities.search); "
                         "span rank compared with 7 minus the certified rank", "computed",
                         span_rank=len(chosen), certified_nullity=7 - cert["rank"]),
                gives="yes" if span_ok else "no", rests_on=[rank_claim]))
            if not span_ok and okc:
                failures.append("A3 identities do not span the nullspace " + name + " " + cls)

    if tag is None:
        # planted false identity (control): every matching of G - u has at most t edges
        p = pindex["matchings"]
        cls = "edge"
        pnames = ["G-u", "G-u, counting only matchings with at most " + str(t) + " edges"]
        prow = [[vals[i][5][p], planted_vals[i]] for i in by_class[cls]]
        pvec = [1, -1]
        pfails = I.failures_of(prow, pvec)
        if pfails:
            failures.append("planted identity does not hold on the discovery census")
        ptxt = "m(G-u) - m_{<=" + str(t) + "}(G-u) = 0"
        reason = ("every matching of G - u has at most " + str(t) + " edges: true for n <= " + str(nmax) + " because G - u "
                  "has at most " + str(nmax - 1) + " vertices; false on an instance with n = " + str(nmax + 1) +
                  " whenever G - u (" + str(nmax) + " vertices) has a matching with " + str(t + 1) + " edges")
        pformal = {"type": "identity", "applies_to": iid, "param": "matchings", "class": cls, "columns": pnames,
                   "coefficients": pvec, "support": 2, "planted": True, "planted_reason": reason}
        picl = add(pformal, "PLANTED CONTROL. On every " + cls + " instance of " + iid + ": " + ptxt + " (" + reason + ").",
                   iid, "computed", evidence({irel: ih}, {}, "direct exact evaluation on every instance", "computed",
                                             instances=len(prow), failures=len(pfails)),
                   gives="no" if pfails else "yes", rests_on=[census_claim])
        phformal = dict(pformal, type="identity-heldout", heldout=ho.split_id)
        phtext = ("PLANTED CONTROL. The identity " + ptxt + " holds on every " + cls + " instance of the held-out set " +
                  ho.split_id + ".")
        phq = add(phformal, phtext, iid, "conjecture",
                  evidence({irel: ih}, {}, "none yet: frozen before the look", "not run",
                           stop="planted control, frozen before the look"), gives="unknown", rests_on=[picl])
        frozen.append((phq, cls, None, pvec, phformal, phtext, picl))

    # one look: the held-out instances are generated here, then evaluated
    new = ho.look([f[0] for f in frozen])
    hrel = outdir + "/heldout.json"
    hh = write_json(out, hrel, {"split": ho.split_id, "rule": I.HELDOUT_RULE, "n": nmax + 1,
                                "instances": [[g.n, [list(e) for e in g.edges]] for g in new]})
    hvals, hplanted = a3_values(new, t, params, tag is None)
    hclass = {c: [i for i, g in enumerate(new) if I.instance_class(g) == c] for c in ("edge", "non-edge")}
    print("%s look: %d held-out instances (edge %d, non-edge %d) evaluated [%s]" % (
        tag or "A3", len(new), len(hclass["edge"]), len(hclass["non-edge"]), seconds(t_start)), flush=True)
    # coverage of the held-out set (card A04 item 1): every instance on nmax + 1 vertices
    hbody = {"rule": I.HELDOUT_RULE, "n": nmax + 1, "instances": [[g.n, [list(e) for e in g.edges]] for g in new]}
    hid = "instances:n=" + str(nmax + 1) + ":" + sha256_of_obj(hbody)
    hburn = burnside_count(2, nmax + 1) - burnside_count(2, nmax)
    cov_ok = m is None and len(new) == hburn and len(set(new)) == len(new)
    if m is None and not cov_ok:
        failures.append("A3 held-out set does not cover every instance on " + str(nmax + 1) + " vertices")
    cov_claim = add(
        {"type": "heldout-census", "applies_to": hid, "n": nmax + 1, "count": len(new), "rule": I.HELDOUT_RULE,
         "split": ho.split_id},
        "The held-out set " + ho.split_id + " lists every simple graph on exactly " + str(nmax + 1) + " vertices with "
        "a marked ordered pair (u, v), one per isomorphism class fixing u and v.",
        hid, "enumerated-with-coverage" if cov_ok else "observation",
        evidence({hrel: hh}, {}, "census.burnside_count(2, n) - burnside_count(2, n - 1) (Burnside's lemma)",
                 ("pass: " if cov_ok else "FAIL: ") + str(hburn) + " orbits vs " + str(len(new)) + " instances",
                 burnside_count=hburn),
        gives="yes" if cov_ok else "no")
    uid = "instances:n<=" + str(nmax + 1) + ":" + sha256_of_obj({"census": iid, "heldout": hid})
    for hq, cls, p, vec, hformal, htext, icl in frozen:
        if p is None:
            rows = [[hvals[i][5][pindex["matchings"]], hplanted[i]] for i in hclass[cls]]
        else:
            rows = [[hvals[i][c][p] for c in range(7)] for i in hclass[cls]]
        fails = I.failures_of(rows, vec)
        if not rows:
            gives, extra = "unknown", {"stop": "no held-out instance of this class"}
        else:
            gives, extra = ("no" if fails else "yes"), {}
        first = None
        if fails:
            g = new[hclass[cls][fails[0]]]
            first = [g.n, [list(e) for e in g.edges]]
        add(hformal, htext, iid, "enumerated-with-coverage" if cov_ok else "computed",
            evidence({irel: ih, hrel: hh}, {}, "direct exact evaluation on every held-out instance of the class",
                     "computed", instances=len(rows), failures=len(fails), first_failure=first, **extra),
            gives=gives, rests_on=[icl])
        uformal = {k_: v_ for k_, v_ in hformal.items() if k_ not in ("heldout", "applies_to")}
        uformal.update(type="identity-upto", applies_to=uid, n_max=nmax + 1, census=iid, heldout_census=hid)
        add(uformal,
            ("PLANTED CONTROL. " if p is None else "") + "With f = " + hformal["param"] + ", the identity " +
            I.identity_text("f" if p is not None else "m", hformal["columns"], vec) + " holds on every " + cls +
            " instance with 3 <= n <= " + str(nmax + 1) + " (a conjecture about all graphs; this is its enumerated "
            "scope).",
            uid, "enumerated-with-coverage" if cov_ok else "computed",
            evidence({irel: ih, hrel: hh}, {}, "the census identity claim and the held-out check on every instance on " +
                     str(nmax + 1) + " vertices", "computed", heldout_failures=len(fails), **extra),
            gives=gives, rests_on=[icl, cov_claim])
        if p is None:
            refused = bool(fails)
            if not refused:
                failures.append("planted control not refused on the held-out set")
            add({"type": "planted-control", "applies_to": iid, "identity": store_statement(store, hq),     # card D8-2
                 "heldout": ho.split_id},
                "The held-out check refuses the planted false identity " + ptxt + " (it fails on at least one "
                "held-out instance).",
                iid, "computed", evidence({hrel: hh}, {}, "direct exact evaluation", "computed",
                                          instances=len(rows), failures=len(fails)),
                gives="yes" if refused else "no", rests_on=[picl])

    # literature comparisons (after the search and the look; comparisons, not evidence)
    for name, cls, cmap, label in (LITERATURE if tag is None else ()):
        names = list(I.EDIT_NAMES[cls])
        vec = [cmap.get(c, 0) for c in names]
        vectors, span_claim = spans[(name, cls)]
        inside = I.in_span(vectors, vec)
        circuit = any(v == vec or v == [-x for x in vec] for v in vectors)
        add({"type": "identity-comparison", "applies_to": iid, "param": name, "class": cls, "columns": names,
             "coefficients": vec, "source": label, "role": "literature comparison, not evidence"},
            "Comparison: the known identity " + I.identity_text("f", names, vec) + " (" + label + "), with f = " + name +
            ", lies in the span of the identities found on the " + cls + " instances of " + iid + ".",
            iid, "observation", evidence({}, {}, "none (comparison)", "in span" if inside else "not in span",
                                         found_as_minimal_identity=circuit),
            gives="yes" if inside else "no", rests_on=[span_claim])
    write_json(out, outdir + "/identities.json", {"census": iid, "heldout": ho.split_id, "identities": table})
    return len(store.records) - before


def run_a4(config, add, evidence, failures, out, t_start):
    """A4: the matchings connectivity matrix H_t, its certified ranks, a GF(2) basis."""
    n_claims = 0
    for t in A4_T[config]:
        ms, H = TSP.matrix(t)
        size = len(ms)
        hsha = sha256_of_obj(H)
        mid = "matchings-matrix:t=" + str(t) + ":" + hsha
        hrel = "a4/H-t" + str(t) + ".json.gz"
        hh = write_json(out, hrel, {"t": t, "matchings": [[list(p) for p in m] for m in ms], "H": H})
        sym = is_symmetric(H)
        if not sym:
            failures.append("H_t not symmetric t=" + str(t))
        mclaim = add(
            {"type": "matchings-matrix", "applies_to": mid, "t": t, "size": size, "matrix_sha256": hsha,
             "definition": A4_DEFINITION},
            "The matrix H_" + str(t) + " built from the definition (" + A4_DEFINITION + ") has " + str(size) +
            " rows, SHA-256 " + hsha + ", and is symmetric.",
            mid, "computed", evidence({}, {hrel: hh}, "symmetry checked; skeinlab.tsp builds it from the definition",
                                      "symmetric" if sym else "NOT symmetric"),
            gives="yes" if sym else "no")
        n_claims += 1
        certs, ranks = [], {}
        for p in A4_FIELDS:
            cert = certify_rank(H, p)
            ok, why = check_certificate(H, cert, p)
            certs.append(cert)
            fld = field_name(p)
            if not ok:
                failures.append("A4 certificate t=" + str(t) + " " + fld + ": " + why)
            kind, gives, extra = rank_outcome(ok, why)
            ranks[fld] = (cert, ok, add(
                {"type": "matrix-rank", "applies_to": mid, "t": t, "field": fld, "rank": cert["rank"], "size": size,
                 "matrix_sha256": hsha},
                "Over " + fld + ", the " + str(size) + " x " + str(size) + " matrix H_" + str(t) + " has rank exactly " +
                str(cert["rank"]) + " (the whole matrix, so this is its rank, not a bound).",
                mid, kind, evidence({hrel: hh}, {}, CHECKER, ("pass: " if ok else "FAIL: ") + why,
                                    proposer="skeinlab.linalg.certify_rank (" + cert["method"] + ")", **extra),
                gives=gives, rests_on=[mclaim]))
            n_claims += 1
            print("  A4 t=%d size %d over %s: rank %d [%s]" % (t, size, fld, cert["rank"], seconds(t_start)), flush=True)
        krel = "a4/certs-t" + str(t) + ".json.gz"
        kh = write_json(out, krel, {"t": t, "matrix_sha256": hsha, "certificates": certs})
        cert2, ok2, rid2 = ranks["GF(2)"]
        expected = 2 ** (t // 2 - 1)
        add({"type": "a4-finish-check", "applies_to": mid, "t": t, "field": "GF(2)", "expected_value": expected,
             "expected_source": A4_SOURCE, "role": "literature comparison, not evidence"},
            "Comparison: the certified GF(2) rank of H_" + str(t) + " equals 2^(t/2 - 1) = " + str(expected) +
            ", the value in " + A4_SOURCE + ".",
            mid, "observation", evidence({krel: kh}, {}, "none (comparison)", "agree" if cert2["rank"] == expected else "differ",
                                         certified_rank=cert2["rank"]),
            gives="yes" if cert2["rank"] == expected else "no", rests_on=[rid2])
        n_claims += 1
        basis = [ms[i] for i in cert2["basis_rows"]]
        greedy = [m for m in ms if TSP.two_choice(m)]
        add({"type": "a4-basis", "applies_to": mid, "t": t, "field": "GF(2)",
             "basis": [[list(p) for p in m] for m in basis]},
            "The rows of these " + str(len(basis)) + " perfect matchings span H_" + str(t) + " over GF(2).",
            mid, "computed" if ok2 else "estimate",
            evidence({hrel: hh}, {}, CHECKER + "; the GF(2) certificate's basis rows and recombination of every row",
                     "pass" if ok2 else "FAIL", basis_size=len(basis), paper_size=expected,
                     common_pairs=[list(p) for p in TSP.common_pairs(basis)],
                     every_basis_matching_two_choice=all(TSP.two_choice(m) for m in basis),
                     two_choice_matchings=len(greedy), basis_equals_two_choice_set=sorted(basis) == sorted(greedy),
                     **({} if ok2 else {"stop": "checker refused the GF(2) certificate"})),
            gives="yes" if ok2 else "unknown", rests_on=[mclaim])
        n_claims += 1
    return n_claims


# ---------------------------------------------------------------------------------------------
# A5 (card A05): rank against interior size, out-of-sample growth check, interpretable algebra,
# the restricted (mod 2) Hamiltonian gluing table, rank-1 factorisations at k = 1.

# (m_full, m_partial) per k: full layers m = 0..m_full (any boundary edges), then a partial layer
# with m_partial interior vertices and no boundary edges (scaling.PARTIAL_REASON). Budgets.
A5_LAYERS = {"full": {1: (4, None), 2: (3, None), 3: (2, 3), 4: (1, 2)},
             "small": {1: (2, None), 2: (1, 2), 3: (1, None), 4: (0, 1)}}
A5_NEW = {"full": 150, "small": 12}
# The random control's table is on the first A5_RANDOM_LAYER pieces of each layer (its table has
# full rank, and certifying a full-rank 1300 x 1300 table costs minutes); its levels still grow.
A5_RANDOM_LAYER = {"full": 100, "small": 20}
A5_RESTRICTED = {"full": {1: 3, 2: 4, 3: 3, 4: 3, 5: 2, 6: 2}, "small": {1: 2, 2: 2, 3: 1, 4: 2}}
INTERPRETABLE = ("a (parameter, k) qualifies when (a) its certified rank over Q does not grow between the two "
                 "largest census levels at k, and (b) the out-of-sample growth check on new pieces with one more "
                 "interior vertex passes with 0 failures (PLAN.md section 3, as made operational by card A05)")
A5_PREDICTION = ("f(glue(H, X)) = v(H) M^-1 v(X)^t, R = the basis rows of the Q certificate of the largest census "
                 "level, M = T[R][R], v(Y) = (f(glue(Y, B)))_{B in R}")


def _rank_claim(ctx, T, scope, name, conv, k, level, tclaim, trel, th, extra_formal=None, add=None, p=None):
    """Certify the rank of T over Q (or GF(p)); (claim id, certificate, accepted)."""
    cert = certify_rank(T, p)
    ok, why = check_certificate(T, cert, p)
    fld = field_name(p)
    if not ok:
        ctx.failures.append("A5 certificate " + name + " k=" + str(k) + " " + level + " " + fld + ": " + why)
    kind, gives, extra = rank_outcome(ok, why)
    formal = {"type": "a5-rank", "applies_to": scope, "param": name, "convention": conv, "k": k, "level": level,
              "field": fld, "rank": cert["rank"], "rows": len(T), "table_sha256": sha256_of_obj(T),
              "bound_on_connection_rank": "lower"}
    formal.update(extra_formal or {})
    cid = (add or ctx.add)(formal, rank_text(fld, len(T), name, scope, cert["rank"], k), scope, kind,
                  ctx.evidence({trel: th}, {}, CHECKER,
                               ("pass: " if ok else "FAIL: ") + why,
                               proposer="skeinlab.linalg.certify_rank (" + cert["method"] + ")", **extra),
                  gives=gives, rests_on=[tclaim])
    return cid, cert, ok


def run_a5(ctx):
    cfg = A5_LAYERS[ctx.config]
    interpretable = []
    for k in sorted(cfg):
        interpretable += a5_one_k(ctx, k, *cfg[k])
    random_ok = [x for x in interpretable if x[0] == RANDOM and x[2]]
    if random_ok:
        ctx.failures.append("pipeline fault: the random control qualifies as an interpretable algebra at k = " +
                            ", ".join(str(x[1]) for x in random_ok))
    print("A5 interpretable algebra: %d of %d (parameter, k) pairs [%s]" % (
        sum(1 for x in interpretable if x[2]), len(interpretable), seconds(ctx.t_start)), flush=True)
    a5_restricted(ctx)
    a5_rank1(ctx)


def a5_one_k(ctx, k, m_full, m_partial, params=None, tag=None, outdir="a5", new_count=None):
    """A5 at one k; with params/tag/outdir the same for other parameters (A6)."""
    out, t_start = ctx.out, ctx.t_start
    add = tagged(ctx.add, tag)
    params = PARAMS if params is None else params
    pindex = {name: i for i, (name, _, _) in enumerate(params)}
    new_count = A5_NEW[ctx.config] if new_count is None else new_count
    pieces, layers = S.a5_census(k, m_full, m_partial)
    forms = [[g.n, [list(e) for e in g.edges]] for g in pieces]
    crel = outdir + "/census-k" + str(k) + ".json"
    ch = write_json(out, crel, {"rule": S.A5_RULE, "partial_reason": S.PARTIAL_REASON, "k": k,
                                "layers": [list(x) for x in layers], "pieces": forms})
    # levels: prefix sizes, ids, census claims; random-control subsets
    levels, N, rnd = [], 0, []
    cap = A5_RANDOM_LAYER[ctx.config]
    for li, (lname, m, be, count, classes, burn) in enumerate(layers):
        start = N
        N += count
        rnd = rnd + list(range(start, start + min(count, cap)))
        body = {"rule": S.A5_RULE, "k": k, "level": lname, "pieces": forms[:N]}
        lid = "a5-census:k=" + str(k) + "," + lname + ":" + sha256_of_obj(body)
        cov = all(x[4] == x[5] for x in layers[:li + 1])
        if not cov:
            ctx.failures.append("A5 census k=" + str(k) + " " + lname + ": a layer misses Burnside's count")
        lclaim = add(
            {"type": "a5-census", "applies_to": lid, "k": k, "level": lname, "m_max": m, "partial": not be,
             "count": N, "rule": S.A5_RULE, "layers": [list(x[:4]) for x in layers[:li + 1]],
             "census_sha256": sha256_of_obj(body)},
            "The census " + lid + " lists every piece with " + str(k) + " boundary vertices and interior size at most " +
            str(m) + (" (the top layer without edges among the boundary vertices)" if not be else "") +
            " in which every interior component meets the boundary, one per isomorphism class fixing the boundary.",
            lid, "enumerated-with-coverage" if cov else "observation",
            ctx.evidence({}, {crel: ch}, "scaling.burnside_layer (Burnside's lemma) against the number of classes found "
                         "among every edge subset of each layer, before the boundary filter",
                         ("pass: " if cov else "FAIL: ") + "; ".join(x[0] + " " + str(x[4]) + " classes vs " + str(x[5])
                                                                   for x in layers[:li + 1]),
                         layer_counts=[[x[0], x[3]] for x in layers[:li + 1]]),
            gives="yes" if cov else "no")
        rid, rclaim = lid, lclaim
        if len(rnd) < N:
            rbody = {"parent": lid, "rule": "the first " + str(cap) + " pieces of each layer", "indices": rnd}
            rid = "a5-census-subset:k=" + str(k) + "," + lname + ":" + sha256_of_obj(rbody)
            rclaim = add(
                {"type": "a5-census-subset", "applies_to": rid, "parent": lid, "k": k, "level": lname,
                 "count": len(rnd), "rule": rbody["rule"]},
                "The subset " + rid + " is the first " + str(cap) + " pieces of each layer of census " +
                lid + " (" + str(len(rnd)) + " pieces).",
                rid, "computed", ctx.evidence({crel: ch}, {}, "none (definition)", "n/a"),
                gives="yes", rests_on=[lclaim])
        levels.append((lname, m, be, N, lid, lclaim, list(rnd), rid, rclaim))
    print("A5 census k=%d: levels %s [%s]" % (k, ", ".join(l[0] + " " + str(l[3]) for l in levels), seconds(t_start)),
          flush=True)

    vt = build_value_table(CompactValueCache(params), pieces, pieces)
    print("  A5 value table %d x %d built [%s]" % (len(pieces), len(pieces), seconds(t_start)), flush=True)
    m_new = levels[-1][1] + 1
    fresh_ho = HeldOut.a5_pieces(k, m_new, new_count, ctx.log_path, ctx.store.ids, tag=tag)
    frozen = {}
    growth = {}
    for name, _, conv in params:
        p = pindex[name]
        top_idx = levels[-1][6] if name == RANDOM else list(range(len(pieces)))
        Ttop = [[vt[i][j][p] for j in top_idx] for i in top_idx]
        sym = is_symmetric(Ttop)
        if not sym:
            ctx.failures.append("A5 table " + name + " k=" + str(k) + " not symmetric")
        trel = outdir + "/table-" + name + "-k" + str(k) + ".json.gz"
        th = write_json(out, trel, {"param": name, "k": k, "census": levels[-1][7 if name == RANDOM else 4],
                                    "pieces": top_idx, "table": Ttop})
        krel = outdir + "/certs-" + name + "-k" + str(k) + ".json.gz"
        certs, rank_ids = [], []
        for (lname, m, be, Nl, lid, lclaim, ridx, rid, rclaim) in levels:
            n_l = len(ridx) if name == RANDOM else Nl
            scope, scope_claim = (rid, rclaim) if name == RANDOM else (lid, lclaim)
            T = [row[:n_l] for row in Ttop[:n_l]]
            tsha = sha256_of_obj(T)
            tclaim = add(
                {"type": "a5-table", "applies_to": scope, "param": name, "convention": conv,
                 "parallel_edges": PARALLEL_EDGE_CONVENTION, "k": k, "level": lname, "rows": n_l, "table_sha256": tsha},
                "The table T[G][H] = " + name + "(glue(G, H)) over " + scope + " (" + str(n_l) + " x " + str(n_l) +
                ", the leading block of the table in " + trel + ") has SHA-256 " + tsha + " and is symmetric.",
                scope, "computed",
                ctx.evidence({crel: ch}, {trel: th}, "every entry computed from both sides; symmetry T = T^T checked on "
                             "the whole top-level table", "symmetric" if sym else "NOT symmetric"),
                gives="yes" if sym else "no", rests_on=[scope_claim])
            rid_claim, cert, ok = _rank_claim(ctx, T, scope, name, conv, k, lname, tclaim, trel, th, add=add)
            certs.append({"level": lname, "certificate": cert})
            rank_ids.append((lname, rid_claim, cert, ok, n_l, scope))
        write_json(out, krel, {"param": name, "k": k, "certificates": certs})
        # (a) growth between the two largest levels
        g = None
        if len(rank_ids) >= 2:
            (l1, c1, cert1, ok1, n1, s1), (l2, c2, cert2, ok2, n2, s2) = rank_ids[-2], rank_ids[-1]
            if ok1 and ok2:
                gives, extra = ("yes" if cert2["rank"] == cert1["rank"] else "no"), {}
            else:
                gives, extra = "unknown", {"stop": "a rank certificate was refused"}
            g = add(
                {"type": "a5-growth", "applies_to": s2, "param": name, "k": k, "levels": [l1, l2], "sizes": [n1, n2],
                 "smaller_census": s1},
                "The certified rank over Q of the " + name + " gluing table at k = " + str(k) + " is the same on census " +
                s2 + " (" + str(n2) + " pieces) as on its leading block " + s1 + " (" + str(n1) + " pieces).",
                s2, "computed",
                ctx.evidence({}, {}, "comparison of two certified ranks", "computed",
                             ranks=[cert1["rank"], cert2["rank"]], **extra),
                gives=gives, rests_on=[c1, c2])
        growth[name] = (g, [x[1] for x in rank_ids[-2:]])
        # freeze the basis of the top level for the out-of-sample check
        lname, ctop, cert, ok, n_top, scope = rank_ids[-1]
        R = [top_idx[x] for x in cert["basis_rows"]]
        M = [[vt[a][b][p] for b in R] for a in R]
        m_ok, m_how = det_nonzero_q(M) if R else (True, "empty")
        if not m_ok:
            ctx.failures.append("A5 basis block singular " + name + " k=" + str(k))
        brel = outdir + "/basis-" + name + "-k" + str(k) + ".json"
        bh = write_json(out, brel, {"param": name, "k": k, "census": scope, "basis": R, "M": M})
        formal = {"type": "a5-fresh-prediction", "applies_to": scope, "param": name, "k": k, "basis": R,
                  "basis_size": len(R), "discovery_size": n_top, "M_sha256": sha256_of_obj(M), "rule": A5_PREDICTION,
                  "fresh_split": fresh_ho.split_id, "new_interior_size": m_new, "presented_as": "candidate",
                  "holds_on": "f(glue(H, X)) for every new piece H and census piece X outside the basis, and "
                              "f(glue(H, H')) for all new pieces H, H'; v(H) from H's values on the basis"}
        text = ("For " + name + " at k = " + str(k) + ", the prediction frozen from the largest census " + scope + " (" +
                str(len(R)) + " basis pieces) holds on the new pieces of " + fresh_ho.split_id + " (interior size " +
                str(m_new) + ", outside every certified table): f(glue(H, X)) = v(H) M^-1 v(X)^t and f(glue(H, H')) = "
                "v(H) M^-1 v(H')^t.")
        fq = add(formal, text, scope, "conjecture",
                     ctx.evidence({brel: bh}, {}, "none yet: frozen before the look", "not run",
                                  stop="conjecture, frozen before the look; tested by the post-look piece"),
                     gives="unknown", rests_on=[ctop])
        frozen[name] = (fq, formal, text, scope, top_idx, brel, bh, ctop)
        print("  %-22s ranks by level %s [%s]" % (name, "/".join(str(x[2]["rank"]) for x in rank_ids),
                                                  seconds(t_start)), flush=True)

    # one look: the new pieces are generated here, then evaluated in a fresh cache
    new = fresh_ho.look([frozen[name][0] for name, _, _ in params])
    nrel = outdir + "/new-k" + str(k) + ".json"
    nh = write_json(out, nrel, {"k": k, "split": fresh_ho.split_id, "rule": S.NEW_RULE, "interior_size": m_new,
                                "pieces": [[g.n, [list(e) for e in g.edges]] for g in new]})
    fc = CompactValueCache(params)
    nd = [[fc.values(glue(H, X)) for X in pieces] for H in new]
    nn = [[None] * h + [fc.values(glue(new[h], new[h2])) for h2 in range(h, len(new))] for h in range(len(new))]
    print("  A5 look: %d new pieces with %d interior vertices evaluated [%s]" % (len(new), m_new, seconds(t_start)),
          flush=True)
    results = []
    for name, _, _ in params:
        p = pindex[name]
        fq, formal, text, scope, top_idx, brel, bh, ctop = frozen[name]
        R, M = basis_block(vt, formal["basis"], p)
        stored = store_formal(ctx.store, fq)
        if sha256_of_obj(M) != stored["M_sha256"] or R != stored["basis"]:
            ctx.failures.append("A5 frozen R or M differs at the check " + name + " k=" + str(k))
            post = add(formal, text, scope, "computed",
                           ctx.evidence({brel: bh, nrel: nh}, {}, "skeinlab.algebra.fresh_prediction_check", "not run",
                                        stop="R or M differs from the frozen values"), gives="unknown", rests_on=[ctop])
        else:
            v_disc = {x: [vt[x][b][p] for b in R] for x in top_idx}
            new_rows = [[row[x][p] for x in top_idx] for row in nd]
            new_new = [[None if c is None else c[p] for c in row] for row in nn]
            try:
                res = A.fresh_prediction_check(R, M, top_idx, v_disc, new_rows, new_new)
            except A.InverseRefused as exc:
                ctx.failures.append("A5 inverse refused " + name + " k=" + str(k) + ": " + str(exc))
                res = None
            if res is None:
                post = add(formal, text, scope, "computed",
                               ctx.evidence({brel: bh, nrel: nh}, {}, "skeinlab.algebra.fresh_prediction_check",
                                            "not run", stop="inverse refused"), gives="unknown", rests_on=[ctop])
            else:
                gives, extra = check_outcome(res["failures_ND"] + res["failures_NN"],
                                             res["unproved_ND"] + res["unproved_NN"])
                post = add(formal, text, scope, "computed",
                               ctx.evidence({brel: bh, nrel: nh}, {}, "exact integer comparison (skeinlab.algebra."
                                            "fresh_prediction_check; inverse checked by linalg_check; R and M checked "
                                            "against the frozen values)", res["method"], new_pieces=len(new),
                                            new_piece_classes={c: sum(1 for g in new if piece_class(g) == c)
                                                               for c in ("one", "several")},
                                            **dict(res, **extra)),
                               gives=gives, rests_on=[ctop])
        # interpretable algebra
        # it rests on the certified ranks it compares (a growth or check claim reading no must make
        # this read no, not nothing); the growth and check claims are named in the evidence
        g, rank_basis = growth[name]
        gv = _gives_of(ctx.store, g) if g else None
        fv = _gives_of(ctx.store, post)
        if gv is None:
            q, extra = "unknown", {"stop": "only one census level at this k"}
        elif gv == "no" or fv == "no":
            q, extra = "no", {}
        elif gv == "yes" and fv == "yes":
            q, extra = "yes", {}
        else:
            q, extra = "unknown", {"stop": "growth or out-of-sample check did not read yes or no"}
        add({"type": "a5-interpretable", "applies_to": scope, "param": name, "k": k, "definition": INTERPRETABLE},
                name + " at k = " + str(k) + " has an interpretable algebra on census " + scope + ": " + INTERPRETABLE + ".",
                scope, "computed",
                ctx.evidence({}, {}, "the growth claim and the out-of-sample claim", "computed",
                             growth=gv, out_of_sample=fv, growth_claim=g, out_of_sample_claim=post, **extra),
                gives=q, rests_on=rank_basis)
        results.append((name, k, q == "yes"))
    return results


def _gives_of(store, claim_id):
    for rec in reversed(store.records):
        if rec["id"] == claim_id:
            return rec["gives"]
    raise KeyError(claim_id)


def a5_restricted(ctx):
    """The restricted Hamiltonian gluing table (every boundary vertex of degree 1 in each piece)."""
    out = ctx.out
    fn, conv = PARAM_BY_NAME["hamiltonian-cycles"]
    for k, m_max in sorted(A5_RESTRICTED[ctx.config].items()):
        rp = S.restricted_census(k, m_max)
        forms = [[g.n, [list(e) for e in g.edges]] for g in rp]
        body = {"rule": S.RESTRICTED_RULE, "k": k, "m_max": m_max, "pieces": forms}
        rid = "a5-restricted:k=" + str(k) + ",m<=" + str(m_max) + ":" + sha256_of_obj(body)
        rrel = "a5/restricted-k" + str(k) + ".json"
        rh = write_json(out, rrel, body)
        # cross-check: the generic layer enumeration filtered by boundary degree, where it is small
        checked, agree = [], True
        for m in range(m_max + 1):
            n = k + m
            if n * (n - 1) // 2 > 15:
                continue
            got = sorted(g for g in S.layer(k, m, True)[0] if all(d == 1 for d in S.boundary_degrees(g)))
            mine = sorted(g for g in rp if S.interior_size(g) == m)
            checked.append(m)
            agree = agree and got == mine
        if not agree:
            ctx.failures.append("A5 restricted census k=" + str(k) + " disagrees with the filtered layers")
        cclaim = ctx.add(
            {"type": "a5-restricted-census", "applies_to": rid, "k": k, "m_max": m_max, "count": len(rp),
             "rule": S.RESTRICTED_RULE, "census_sha256": sha256_of_obj(body)},
            "The census " + rid + " lists every piece with " + str(k) + " boundary vertices and interior size at most " +
            str(m_max) + " in which every boundary vertex has degree exactly 1 and every interior component meets the "
            "boundary, one per isomorphism class fixing the boundary.",
            rid, "computed",
            ctx.evidence({}, {rrel: rh}, "built directly (scaling.restricted_census); cross-checked against the generic "
                         "layer enumeration filtered by boundary degree for interior sizes " + str(checked),
                         "agree" if agree else "DISAGREE", cross_checked_interior_sizes=checked),
            gives="yes" if agree else "no")
        cache = CompactValueCache([("hamiltonian-cycles", fn, conv)])
        T = [[cache.values(glue(G, H))[0] for H in rp] for G in rp]
        sym = is_symmetric(T)
        tsha = sha256_of_obj(T)
        trel = "a5/restricted-table-k" + str(k) + ".json.gz"
        th = write_json(out, trel, {"k": k, "census": rid, "table": T})
        pname = "hamiltonian-cycles"
        tclaim = ctx.add(
            {"type": "a5-table", "applies_to": rid, "param": pname, "convention": conv,
             "parallel_edges": PARALLEL_EDGE_CONVENTION, "k": k, "level": "restricted m<=" + str(m_max),
             "rows": len(T), "table_sha256": tsha},
            "The table T[G][H] = " + pname + "(glue(G, H)) over " + rid + " (" + str(len(T)) + " x " + str(len(T)) +
            ") has SHA-256 " + tsha + " and is symmetric.",
            rid, "computed", ctx.evidence({rrel: rh}, {trel: th}, "every entry computed; symmetry checked",
                                          "symmetric" if sym else "NOT symmetric"),
            gives="yes" if sym else "no", rests_on=[cclaim])
        certs = {}
        for p in (2, None):
            cert = certify_rank(T, p)
            ok, why = check_certificate(T, cert, p)
            if not ok:
                ctx.failures.append("A5 restricted certificate k=" + str(k) + " " + field_name(p) + ": " + why)
            kind, gives, extra = rank_outcome(ok, why)
            fld = field_name(p)
            certs[fld] = (cert, ok, ctx.add(
                {"type": "a5-rank", "applies_to": rid, "param": pname, "convention": conv, "k": k,
                 "level": "restricted m<=" + str(m_max), "field": fld, "rank": cert["rank"], "rows": len(T),
                 "table_sha256": tsha, "bound_on_connection_rank": "lower", "restricted": True},
                rank_text(fld, len(T), pname, rid, cert["rank"], k), rid, kind,
                ctx.evidence({trel: th}, {}, CHECKER, ("pass: " if ok else "FAIL: ") + why,
                             proposer="skeinlab.linalg.certify_rank (" + cert["method"] + ")", **extra),
                gives=gives, rests_on=[tclaim]))
        krel = "a5/restricted-certs-k" + str(k) + ".json.gz"
        kh = write_json(out, krel, {"k": k, "table_sha256": tsha, "certificates": [certs[f][0] for f in ("GF(2)", "Q")]})
        # the factorisation T = A H_k A^t, checked on every entry
        ms, H = TSP.matrix(k) if k % 2 == 0 else ([], [])
        Amat = [S.path_covers(g, ms) for g in rp]
        AH = [[sum(a[i] * H[i][j] for i in range(len(ms)) if a[i]) for j in range(len(ms))] for a in Amat]
        bad = sum(1 for x in range(len(rp)) for y in range(len(rp))
                  if T[x][y] != sum(AH[x][j] * Amat[y][j] for j in range(len(ms))))
        if bad:
            ctx.failures.append("A5 restricted factorisation fails on " + str(bad) + " entries at k=" + str(k))
        arel = "a5/restricted-paths-k" + str(k) + ".json"
        ah = write_json(out, arel, {"k": k, "matchings": [[list(q) for q in P] for P in ms], "A": Amat})
        fclaim = ctx.add(
            {"type": "a5-ham2-factorisation", "applies_to": rid, "k": k, "matchings": len(ms)},
            "On census " + rid + ", hamiltonian-cycles(glue(G, H)) = sum over perfect matchings P1, P2 of the " + str(k) +
            " boundary points of A[G][P1] H_" + str(k) + "[P1][P2] A[H][P2], with A[G][P] the number of path covers of "
            "G realising P and H_" + str(k) + " the matchings connectivity matrix.",
            rid, "computed",
            ctx.evidence({trel: th}, {arel: ah}, "exact integer comparison on every entry (A by skeinlab.scaling."
                         "path_covers, H_k by skeinlab.tsp.matrix)", "computed", entries=len(rp) ** 2, failures=bad),
            gives="no" if bad else "yes", rests_on=[tclaim])
        cert2, ok2, c2 = certs["GF(2)"]
        certq, okq, cq = certs["Q"]
        if k % 2 == 0:
            expected2, expectedq = 2 ** (k // 2 - 1), len(ms)
            src = (A4_SOURCE + " for GF(2); over Q, H_k has full rank (k - 1)!! (certified in A4 for k <= 10; "
                   "for k = 2, H_2 = [1])")
        else:
            expected2 = expectedq = 0
            src = "an odd number of boundary points has no perfect matching, so every path-cover count is 0"
        agree = cert2["rank"] == expected2 and certq["rank"] == expectedq
        ctx.add({"type": "a5-ham2-comparison", "applies_to": rid, "k": k, "expected_gf2": expected2,
                 "expected_q": expectedq, "expected_source": src, "role": "literature comparison, not evidence"},
                "Comparison: the certified ranks of the restricted Hamiltonian table on " + rid + " equal those of H_" +
                str(k) + ": " + str(expected2) + " over GF(2) and " + str(expectedq) + " over Q.",
                rid, "observation",
                ctx.evidence({krel: kh}, {}, "none (comparison)", "agree" if agree else "differ",
                             certified_gf2=cert2["rank"], certified_q=certq["rank"]),
                gives="yes" if agree else "no", rests_on=[c2, cq])
        if k % 2 == 0 and ok2:
            vecs = [[x % 2 for x in Amat[i]] for i in cert2["basis_rows"]]
            single = all(sum(v) == 1 for v in vecs)
            got = sorted(ms[v.index(1)] for v in vecs) if single else None
            two = sorted(P for P in ms if TSP.two_choice(P))
            ctx.add({"type": "a5-ham2-basis", "applies_to": rid, "k": k,
                     "basis": [forms[i] for i in cert2["basis_rows"]]},
                    "The GF(2) basis pieces of the restricted Hamiltonian table on " + rid + " each realise exactly one "
                    "perfect matching of the boundary an odd number of times, and those matchings are the two-choice "
                    "matchings that form the GF(2) basis of H_" + str(k) + " found in A4.",
                    rid, "computed",
                    ctx.evidence({krel: kh, arel: ah}, {}, "path-cover vectors mod 2 of the certificate's basis rows",
                                 "computed", every_basis_piece_single=single,
                                 basis_matchings=[[list(q) for q in P] for P in got] if got else None,
                                 two_choice=[[list(q) for q in P] for P in two]),
                    gives="yes" if single and got == two else "no", rests_on=[c2, fclaim])
        print("  A5 restricted k=%d: %d pieces, ranks GF(2)/Q = %d/%d, factorisation failures %d [%s]" % (
            k, len(rp), cert2["rank"], certq["rank"], bad, seconds(ctx.t_start)), flush=True)


def a5_rank1(ctx):
    """Rank-1 factorisation certificates T = c u u^t at k = 1 for the tables whose refutation search
    found no pair, read from the A1-A2 stage's files after checking their recorded hashes."""
    recs = ctx.store.records
    tables = {}
    census = None
    for r in recs:
        f = r["statement"]["formal"]
        if f["type"] == "table" and f["k"] == 1:
            tables[f["param"]] = r
        if f["type"] == "census" and f["k"] == 1:
            census = r
    targets = [r for r in recs if r["statement"]["formal"]["type"] == "refutation-pair-exists"
               and r["statement"]["formal"]["k"] == 1 and r["gives"] == "no"]
    if census is None or not targets:
        return
    (crel, csha), = census["evidence"]["outputs"].items()
    cpath = os.path.join(ctx.out, *crel.split("/"))
    cdata = read_bytes(cpath)           # card S1-R3: the bytes checked are the bytes used
    if content_sha256(cpath, cdata) != csha:
        ctx.failures.append("A5 rank-1: census file " + crel + " does not match its recorded SHA-256")
        return
    graphs = [S.as_bgraph(x, 1) for x in loads_strict(cdata.decode("utf-8"))["graphs"]]
    for ref in targets:
        name = ref["statement"]["formal"]["param"]
        tc = tables[name]
        (trel, tsha), = tc["evidence"]["outputs"].items()
        tpath = os.path.join(ctx.out, *trel.split("/"))
        tdata = read_bytes(tpath)
        if content_sha256(tpath, tdata) != tsha:
            ctx.failures.append("A5 rank-1: " + trel + " does not match its recorded SHA-256")
            continue
        T = loads_strict(gzip.decompress(tdata).decode("utf-8"))["table"]
        fn = PARAM_BY_NAME[name][0]
        u = [fn(as_mgraph(g)) for g in graphs]
        i0 = next((i for i, x in enumerate(u) if x), None)
        if i0 is None:
            continue
        c = Fraction(T[i0][i0], u[i0] * u[i0])
        bad = sum(1 for i in range(len(u)) for j in range(len(u)) if T[i][j] * c.denominator != c.numerator * u[i] * u[j])
        cid = census["scope"]
        ctx.add({"type": "a5-rank1-factorisation", "applies_to": cid, "param": name, "k": 1, "c": str(c),
                 "u": "u(G) = " + name + " of the piece G itself as a plain graph"},
                "The gluing table of " + name + " on census " + cid + " is T[G][H] = c u(G) u(H) with c = " + str(c) +
                " and u(G) the " + name + " count of the piece itself, on every entry.",
                cid, "computed",
                ctx.evidence({trel: tsha, crel: csha}, {}, "exact integer comparison T[G][H] * den(c) = num(c) * u(G) * "
                             "u(H) on every entry; u computed by the parameter function on the actual pieces",
                             "computed", entries=len(u) ** 2, failures=bad, refutation_search_claim=ref["id"]),
                gives="no" if bad else "yes", rests_on=[tc["id"]])
        if bad:
            ctx.failures.append("A5 rank-1 factorisation fails for " + name)
    print("  A5 rank-1 factorisations: %d tables [%s]" % (len(targets), seconds(ctx.t_start)), flush=True)


# ---------------------------------------------------------------------------------------------
# A6 (card A06): exact connection ranks by state matrices, for Hamiltonian cycles (A6a), maximal
# independent sets (A6b) and perfect codes (A6c).

A6_NEW = {"full": 100, "small": 12}        # new pieces per k for the A6b/A6c growth checks (budget)
# k beyond the census tables, from the state matrix (perfect codes at k = 6 would need about 8000 states)
A6_EXTRA_K = {"full": {"hamiltonian-cycles": (5, 6), "maximal-independent-sets": (5, 6), "perfect-codes": (5,)},
              "small": {"hamiltonian-cycles": (5,), "maximal-independent-sets": (5,), "perfect-codes": ()}}
# largest k at which the gluing table of the realised basis pieces is computed by the parameter itself
# (budgets: Hamiltonian k = 6 about 60 s, maximal independent sets k = 5 about 15 s, perfect codes k = 5
# about 4 minutes)
A6_BASIS_TABLE_MAX_K = {"full": {"hamiltonian-cycles": 6, "maximal-independent-sets": 5, "perfect-codes": 5},
                        "small": {"hamiltonian-cycles": 5, "maximal-independent-sets": 4, "perfect-codes": 4}}
# the k = 5 factorisation sample: no-boundary-edge pieces with m <= 1, and boundary-only pieces with at most
# A6_SAMPLE_EDGES edges
A6_SAMPLE_EDGES = {"full": 3, "small": 1}
# card A6-R4: the literature status of each target after two outside checks (2026-12-16; their citations were
# checked separately). It replaces the single A06-R1 note ("candidate ... novelty not established") for all three.
# Card D8-2: A6_LIT_NOTE is part of the a6-exact-rank and a6-rank-bounds statements, so an edit of it changes their ids;
# the version of Cai and Govorov's paper that numbers the theorem 9.2 (v2) is therefore named in report.py and the
# README only.
A6_LIT_LABEL = {"hamiltonian-cycles": "Related", "maximal-independent-sets": "Related", "perfect-codes": "Candidate"}
A6_LIT_NOTE = {
    "hamiltonian-cycles": ("related to published work: over Q the rank follows from Curticapean, Lindzey and Nederlof "
                           "(SODA 2018, Theorem 4.4) with the zero-endpoint correction, and over GF(2) from Cygan, "
                           "Kratsch and Nederlof (card A6-R4); independently reviewed (REVIEW-A6)"),
    "maximal-independent-sets": ("related to published work: over Q, 3^k is a specialisation of Cai and Govorov "
                                 "(arXiv 1909.03693, Theorem 9.2) (card A6-R4); our proof independently reviewed "
                                 "(REVIEW-A6)"),
    "perfect-codes": ("candidate; independently reviewed (REVIEW-A6; the gadget realisability, which gives k = 5 and "
                      "every k, in REVIEW-A6-R1); no earlier statement of this rank was found in the checked sources (two "
                      "outside literature checks, a prior-art search and a full-text search of Lovasz's book draft "
                      "and Kotek's thesis, card A6-R4), which is not a proof of novelty")}
GLUE_NOTE = ("pieces are k-boundaried simple graphs; gluing keeps the edges of both, so a boundary edge present in "
             "both becomes two parallel edges, evaluated with the parameter's stated multigraph convention")
# card A06-R1 (finding A6-I1): the factorisation lemmas are hand proofs (handoffs/A6.md, one section per
# target), independently reviewed in REVIEW-A6. A lemma statement gives yes only while handoffs/A6.md has
# the bytes that review read.
A6_PROOF_FILE = "handoffs/A6.md"
A6_REVIEW = "REVIEW-A6 (verdict CLEAR WITH NITS, 0 blocking; the reviewer's own code found 0 failures on 20,381 " \
            "exhaustive and 3,000 random pairs per target)"
A6_REVIEWED_PROOF_SHA256 = "1d82279cce4b35d4808804b9c370a13aa3461449e2bbc7a820ace38d49439010"
A6_LEMMA_SECTION = {"hamiltonian-cycles": "A6a", "maximal-independent-sets": "A6b", "perfect-codes": "A6c"}
# card A6-R2 (finding A6R1-N1): the lemma also binds the definitions it is about, by value: the digest
# (definitions_digest) of the state list, W_k, and the a-vectors of every census piece with n <= 4, for
# k = 1..4. The reviewed digests were computed from skeinlab/states.py at the bytes REVIEW-A6-R1 bound
# (SHA-256 9a230ce3...), whose definitions that review checked against its own derivation.
A6_DEFINITIONS_REVIEW = "REVIEW-A6-R1 (definitions unchanged since REVIEW-A6, checked entry for entry for k <= 4)"
A6_DEFINITIONS_KMAX = 4
A6_REVIEWED_DEFINITIONS = {"hamiltonian-cycles": "ec3806183e0a5be332b99cbb36541fe1b25b76ee2c63a9841e0d1a2f92ff7137",
                           "maximal-independent-sets": "037fb8e0fdb7ce7f724e67db58dd17bdc1afe2fa7a8849acacd071b8ed754deb",
                           "perfect-codes": "e4cfa2244b84719902a6af7a6d618ca064f2e0751b87a5fcd20e2d7e141fa46e"}
# card A6-R2 (coordinator, new idea 1): the perfect-code realisability for every k is a second statement
# of kind proof. It binds the hand proof handoffs/A6-R1.md at the bytes REVIEW-A6-R1 read, and the gadget
# definitions it is about by value (gadgets_digest), computed from skeinlab/states.py at the bytes that
# review bound (SHA-256 9a230ce3...).
A6_REALISABILITY_PROOF_FILE = "handoffs/A6-R1.md"
A6_REALISABILITY_REVIEW = "REVIEW-A6-R1 (verdict CLEAR WITH NITS; the gadget argument for every k is sound)"
A6_REVIEWED_REALISABILITY_SHA256 = "e0070b7b7b9f8bf373a2c5992a2362909d1b3030a874e23ad0bf92c68aef5253"
A6_REVIEWED_GADGETS = "4ab1eee3818cdeb8704e720e9d2155ba18589ad013675ea8f3a798ff0e170053"
# card A6-R3 (finding A6R2-I1): the values above are taken on a finite probe (k <= 4, pieces with at most 4
# vertices), so a change seen only on larger pieces or at k >= 5 would leave them equal. Each proof therefore
# also binds the exact source of the definitions (source_digest): the functions the statement is about and
# everything in skeinlab they use, found by following global names. The reviewed source digests were
# computed by script while skeinlab/states.py had the bytes REVIEW-A6-R1 and REVIEW-A6-R2 bound
# (SHA-256 9a230ce3...); the parts from graphs.py and tsp.py (BGraph, perfect_matchings) are bound as they
# were then, but no review bound those two files.
# The roots are the three functions states.target(name) returns (the state list, W and the a-vector
# the run uses), and for the realisability proof the gadget functions states.pc_gadget_piece and
# states.pc_witnesses (gadget_sources; card S1-R6: read as attributes, no longer looked up by name with getattr).
A6_REVIEWED_SOURCES = {"hamiltonian-cycles": "ae4986269f4f37cc52774d8a5462a9235f49825fd245bfd98284be013377aea6",
                       "maximal-independent-sets": "26573c24f53a7bb1276985662c994f15b863d25bb3171734925dc6706e107d6b",
                       "perfect-codes": "f848375c6339183fde51b1a637c6f8eae0ece15ea1e375269d0f56865851a0b9"}
A6_REVIEWED_GADGET_SOURCES = "03b015304c0d55839423bacd8e4889e329c3634aaf35b5b7ac91a36ac481c986"
# card A6-R3 (nit A6R2-N1): each proof claim records the SHA-256 of the review files it relies on
# (review_sha256), copied by script from the files in the coordinator's review folder.
A6_REVIEW_FILES = {"REVIEW-A6": "b1e7f207398f10957f6538ee1dd964e6d3f39ce4e1d4029d2b273ab91d63d458", "REVIEW-A6-R1": "0d8c1e5703193cd442cfbb7f68fb50b55915306f360d159e521f50ee35c0b70b"}
# MISSING_FILE_SHA256 ("0" * 64, the bound SHA-256 of a proof file that does not exist) is in skeinlab/stagekit.py

# card A6-R4: the k = 12 test. Over Q, Curticapean, Lindzey and Nederlof's Theorem 4.4 gives rank H_t as the sum of
# f^(2 lambda) over the partitions lambda of t/2 that do not cover (2, 2, 2). At t = 12 that is 10,395 - 462 = 9,933,
# the first t at which H_t is singular, so k = 12 is the first k at which A6a's standard state space is not minimal
# over Q. The prediction is frozen as a conjecture before one look; the look runs the proposer (skeinlab.krylov), and
# the checker (skeinlab.krylov_check, which imports no proposer) certifies the rank through Lemma KR, a hand proof in
# A6R4_LEMMA_FILE. The lemma's bound objects are the gate's alone (card S1-R4): the code version of stage A6a, which
# hashes the checker's exact source with the rest of Track A's code, and the inputs the stage has read, the lemma file
# among them. A review is entered in reviews/gate.json under "A6:" + A6R4_SCOPE, so no reviewed value is kept in this
# file; from then on the lemma is a statement of kind proof. Until then it is a conjecture that reads unknown, and so
# does the computed statement, which assumes it. The checker's source digest and its values on a finite probe are recorded beside the bound objects as
# hints for the reviewer. The same route at A4's t (controls) must give A4's certified ranks.
A6R4_T = {"full": 12, "small": 8}
A6R4_LEMMA_FILE = "handoffs/A6-R4-LEMMAS.md"
A6R4_SCOPE = "lemma:krylov-rank"
A6R4_REVIEW = "the review that reviews/gate.json names under A6:" + A6R4_SCOPE + " (card A6-R4)"
CLN_SOURCE = ("Curticapean, Lindzey and Nederlof, A tight lower bound for counting Hamiltonian cycles via matrix "
              "rank, SODA 2018 (arXiv 1709.02311), Theorem 4.4")
KRYLOV_CHECKER = ("skeinlab.krylov_check.check_krylov_rank (M and C1-C3: the matchings and rows are exactly H_t's; "
                  "K: H q(H) e_0 = 0 on every entry, q(0) != 0; the rank by Lemma KR)")

# card 0007 (KRQ): the same rank from a certificate on the orbit quotient of H_t, one row per partition of t/2 (the Dot's
# method; the proposer skeinlab.krylov_orbit, the checker skeinlab.krylov_orbit_check, which imports no proposer). Lemma
# KR-Q, a hand proof in KRQ_LEMMA_FILE that assumes Lemma KR, makes a passing check a rank; it is gated as Lemma KR is,
# under "A6:" + KRQ_SCOPE. Controls: A4's t, A6-R4's t, and, as known values, the theorem's ranks at KRQ_KNOWN_T. Then
# one look at KRQ_T, whose prediction is frozen in KRQ_PREDICTION_FILE, committed before any certificate at t = 20.
KRQ_T = {"full": 20, "small": 14}
KRQ_KNOWN_T = {"full": (14, 16, 18), "small": (10, 12)}
KRQ_LEMMA_FILE = "handoffs/KRQ-LEMMAS.md"
KRQ_PREDICTION_FILE = "handoffs/KRQ-PREDICTION.json"
KRQ_SCOPE = "lemma:krylov-orbit-rank"
KRQ_REVIEW = "the review that reviews/gate.json names under A6:" + KRQ_SCOPE + " (card 0007)"
KRQ_CHECKER = ("skeinlab.krylov_orbit_check.check_krylov_orbit (D, A, O: the orbit quotient A of H_t and its orbit sizes, "
               "found by two constructions; K: A q(A) e = 0 at every type, q(0) != 0; the rank by Lemma KR-Q)")


def _read_json_checked(ctx, rel, sha):
    path = os.path.join(ctx.out, *rel.split("/"))
    data = read_bytes(path)             # card S1-R3: the bytes checked are the bytes used
    if content_sha256(path, data) != sha:
        raise StageRefused(rel + " does not match the SHA-256 recorded by the claim that wrote it")
    if rel.endswith(".gz"):
        data = gzip.decompress(data)
    return loads_strict(data.decode("utf-8"))


def census_sets(ctx, name, k, tag=None):
    """The census tables of parameter `name` at k already in the store, read back from their files
    after checking their recorded SHA-256: the A1 census (n <= n_max) and the largest A5 level (or,
    with a tag, the A6 tables of that milestone). [(label, scope, pieces, T, table claim id,
    {field: (rank, rank claim id)})]."""
    recs = ctx.store.records
    out = []
    a1 = [r for r in recs if r["statement"]["formal"]["type"] == ("a5-table" if tag else "table")
          and r["statement"]["formal"].get("milestone") == tag and r["statement"]["formal"]["param"] == name
          and r["statement"]["formal"]["k"] == k and r["statement"]["formal"].get("level", "n<=") .startswith("n<=")]
    for tc in a1[:1]:
        f = tc["statement"]["formal"]
        (trel, tsha), = tc["evidence"]["outputs"].items()
        T = _read_json_checked(ctx, trel, tsha)["table"]
        cens = [r for r in recs if r["statement"]["formal"]["type"] == "census" and r["statement"]["formal"]["k"] == k]
        (crel, csha), = cens[0]["evidence"]["outputs"].items()
        pieces = [S.as_bgraph(x, k) for x in _read_json_checked(ctx, crel, csha)["graphs"]]
        pieces = pieces[:len(T)]        # the random control's table is on a prefix of the census
        ranks = {}
        for r in recs:
            g = r["statement"]["formal"]
            if (g["type"] in ("table-rank", "a5-rank") and g.get("milestone") == tag and g.get("param") == name
                    and g.get("k") == k and g.get("block") is None and r["scope"] == tc["scope"]
                    and g.get("table_sha256") == f["table_sha256"]):
                ranks[g["field"]] = (g["rank"], r["id"])
        out.append(("n<=" + str(CONFIGS[ctx.config][k]), tc["scope"], pieces, T, tc["id"], ranks))
    tops = [r for r in recs if r["statement"]["formal"]["type"] == "a5-table" and r["statement"]["formal"].get("milestone") == tag
            and r["statement"]["formal"]["param"] == name and r["statement"]["formal"]["k"] == k
            and not r["statement"]["formal"]["level"].startswith(("n<=", "restricted"))]
    if tops:
        tc = max(tops, key=lambda r: r["statement"]["formal"]["rows"])
        f = tc["statement"]["formal"]
        (trel, tsha), = tc["evidence"]["outputs"].items()
        data = _read_json_checked(ctx, trel, tsha)
        T = data["table"]
        (crel, csha), = tc["evidence"]["inputs"].items()
        allp = [S.as_bgraph(x, k) for x in _read_json_checked(ctx, crel, csha)["pieces"]]
        pieces = [allp[i] for i in data["pieces"]]
        ranks = {}
        for r in recs:
            g = r["statement"]["formal"]
            if (g["type"] == "a5-rank" and g.get("milestone") == tag and g.get("param") == name and g.get("k") == k
                    and r["scope"] == tc["scope"] and g.get("table_sha256") == f["table_sha256"]):
                ranks[g["field"]] = (g["rank"], r["id"])
        out.append((f["level"], tc["scope"], pieces, T, tc["id"], ranks))
    return out


def _sparse(vec):
    return [(i, x) for i, x in enumerate(vec) if x]


def factor_failures(A, Wnz, T):
    """Number of entries with a(G_i)^t W a(G_j) != T[i][j], over every pair."""
    AW = []
    for a in A:
        acc = {}
        for s, x in _sparse(a):
            for t in Wnz[s]:
                acc[t] = acc.get(t, 0) + x
        AW.append(acc)
    sp = [_sparse(a) for a in A]
    bad = 0
    for i, acc in enumerate(AW):
        row = T[i]
        for j, b in enumerate(sp):
            if sum(acc.get(t, 0) * x for t, x in b) != row[j]:
                bad += 1
    return bad


def _independent_rows(rows, p):
    """Indices of rows independent over GF(p), greedily in order (proposer only; the selection is
    certified afterwards)."""
    basis, chosen, seen = [], [], set()
    for i, r in enumerate(rows):
        key = tuple(r)
        if key in seen:
            continue
        seen.add(key)
        v = [x % p for x in r]
        for piv, b in basis:
            f = v[piv]
            if f:
                v = [(a - f * c) % p for a, c in zip(v, b)]
        piv = next((c for c, x in enumerate(v) if x), None)
        if piv is None:
            continue
        inv = pow(v[piv], p - 2, p)
        basis.append((piv, [(x * inv) % p for x in v]))
        chosen.append(i)
        if len(chosen) == len(r):
            break
    return chosen


def certify_blocks(M, p):
    """Rank of a symmetric matrix certified on each diagonal block (connected components of its
    nonzero pattern), every entry off the blocks checked to be 0: (rank, ok, reasons, blocks). Card D8-2 (outside
    review, M6): refused, with rank 0, unless the blocks partition the indices (an index in two blocks would be counted
    twice, so that [[1]] read rank 2)."""
    blocks = ST.blocks(M)
    if sorted(i for b in blocks for i in b) != list(range(len(M))):
        return 0, False, ["the blocks do not partition the indices"], len(blocks)
    total, ok_all, whys = 0, True, []
    for b in blocks:
        Mb = [[M[i][j] for j in b] for i in b]
        cert = certify_rank(Mb, p)
        ok, why = check_certificate(Mb, cert, p)
        ok_all = ok_all and ok
        if not ok:
            whys.append(why)
        total += cert["rank"]
    where = {}
    for bi, b in enumerate(blocks):
        for i in b:
            where[i] = bi
    off = all(M[i][j] == 0 for i in range(len(M)) for j in range(len(M)) if where[i] != where[j])
    if not off:
        whys.append("an entry off the diagonal blocks is not 0")
    return total, ok_all and off, whys, len(blocks)


def is_unit(v):
    return sum(1 for x in v if x) == 1 and max(v) == 1


def definitions_digest(name, kmax=A6_DEFINITIONS_KMAX):
    """SHA-256 of the definitions a factorisation lemma is about, by value: for k = 1..kmax, the state
    list (readable form), W_k, and the a-vector of every census piece with at most 4 vertices."""
    states_f, w_f, a_f = ST.target(name)
    body = []
    for k in range(1, kmax + 1):        # card S1-R3: each root is called through probe_call
        states = probe_call(states_f, k)
        index = {s: i for i, s in enumerate(states)}
        body.append({"k": k, "states": [ST.state_text(name, s) for s in states], "W": probe_call(w_f, k, states),
                     "avectors": [probe_call(a_f, g, index) for g in enumerate_census(k, max(k, 4))]})
    return sha256_of_obj(body)


def definition_sources(name):
    return source_digest(ST.target(name))


def gadget_sources():
    return source_digest([ST.pc_gadget_piece, ST.pc_witnesses])     # card S1-R6: A6_GADGET_ROOTS, without getattr


def a6_lemma(ctx, tag, name):
    """The factorisation lemma for one target as a statement of kind "proof" (cards A06-R1, A6-R2):
    a hand proof with an independent review, not a computation. Gives yes only while the proof file
    and the definitions it is about (their exact source, source_digest, and their values on the probe,
    definitions_digest; card A6-R3) match what the reviews read; else unknown."""
    add = tagged(ctx.add, tag)
    path = os.path.join(ROOT, *A6_PROOF_FILE.split("/"))
    sha = file_sha256(path) if exists(path) else MISSING_FILE_SHA256          # card S1-R4: absence recorded
    dkey = "definitions:" + name + ":k<=" + str(A6_DEFINITIONS_KMAX)
    skey = "source:" + name
    src, src_parts = definition_sources(name)
    bound = gate_bound(ctx, {A6_PROOF_FILE: sha, dkey: definitions_digest(name), skey: src})      # card S1-R4
    reviewed = {A6_PROOF_FILE: A6_REVIEWED_PROOF_SHA256, dkey: A6_REVIEWED_DEFINITIONS[name],
                skey: A6_REVIEWED_SOURCES.get(name, "")}
    conv = PARAM_BY_NAME[name][1]
    scope = "lemma:factorisation:" + name
    ev, same = proof_evidence(ctx, "hand proof in " + A6_PROOF_FILE + " (section " + A6_LEMMA_SECTION[name] + ")",
                              A6_REVIEW + "; definitions: " + A6_DEFINITIONS_REVIEW, bound, reviewed,
                              {r: A6_REVIEW_FILES.get(r, "") for r in ("REVIEW-A6", "REVIEW-A6-R1")},
                              {"source_parts": src_parts}, "A6:" + scope, files=[A6_PROOF_FILE])
    return add(
        {"type": "a6-factorisation-lemma", "applies_to": scope, "target": name, "convention": conv,
         "pieces": GLUE_NOTE, "definitions": "skeinlab/states.py (states, W and a-vectors of " + name + "), bound by "
         "their exact source as " + skey + " and by their values for k <= " + str(A6_DEFINITIONS_KMAX) +
         " on pieces with at most 4 vertices as " + dkey, "proof": A6_PROOF_FILE + ", section " + A6_LEMMA_SECTION[name]},
        "Factorisation lemma for " + name + ", all k-boundaried simple pieces: for every k and all pieces G1, G2, " +
        name + "(G1 o G2) = a(G1)^t W_k a(G2), with the states S_k, the a-vectors and W_k of skeinlab/states.py "
        "(hand proof, independently reviewed in REVIEW-A6).",
        scope, "proof", ev, gives="yes" if same else "unknown")


def gadgets_digest(kmax=A6_DEFINITIONS_KMAX):
    """SHA-256 of the perfect-code gadget definitions, by value: the three gadgets and, for k = 1..kmax,
    each state (readable form) with the piece pc_gadget_piece builds for it."""
    body = {"gadgets": ST.PC_GADGETS, "sizes": ST.PC_GADGET_SIZE, "pieces": []}
    for k in range(1, kmax + 1):        # card S1-R3: each root is called through probe_call
        states = probe_call(ST.pc_states, k)
        body["pieces"].append({"k": k, "states": [ST.state_text("perfect-codes", s) for s in states],
                               "pieces": [[g.n, list(g.edges)] for g in probe_call(ST.pc_witnesses, k, states)]})
    return sha256_of_obj(body)


def a6_realisability_proof(ctx, tag, lemma):
    """The perfect-code realisability for every k as a statement of kind proof (card A6-R2): every state
    is realised alone by its gadget piece, so, given the factorisation lemma (an assumption), the
    connection rank equals rank W_k for every k. Gives yes only while handoffs/A6-R1.md and the gadget
    definitions match what REVIEW-A6-R1 read; else unknown."""
    add = tagged(ctx.add, tag)
    name = "perfect-codes"
    lemma_sid = next(r["statement_id"] for r in ctx.store.records if r["id"] == lemma)
    path = os.path.join(ROOT, *A6_REALISABILITY_PROOF_FILE.split("/"))
    sha = file_sha256(path) if exists(path) else MISSING_FILE_SHA256          # card S1-R4: absence recorded
    dkey = "definitions:perfect-code-gadgets:k<=" + str(A6_DEFINITIONS_KMAX)
    skey = "source:perfect-code-gadgets"
    src, src_parts = gadget_sources()
    bound = gate_bound(ctx, {A6_REALISABILITY_PROOF_FILE: sha, dkey: gadgets_digest(), skey: src})   # card S1-R4
    reviewed = {A6_REALISABILITY_PROOF_FILE: A6_REVIEWED_REALISABILITY_SHA256, dkey: A6_REVIEWED_GADGETS,
                skey: A6_REVIEWED_GADGET_SOURCES}
    ev, same = proof_evidence(ctx, "hand proof in " + A6_REALISABILITY_PROOF_FILE, A6_REALISABILITY_REVIEW, bound,
                              reviewed, {"REVIEW-A6-R1": A6_REVIEW_FILES.get("REVIEW-A6-R1", "")},
                              {"source_parts": src_parts}, "A6:proof:realisability:" + name + ":every-k",
                              files=[A6_REALISABILITY_PROOF_FILE])
    scope = "proof:realisability:" + name + ":every-k"
    return add(
        {"type": "a6-realisability-proof", "applies_to": scope, "target": name, "lemma_statement": lemma_sid,
         "pieces": GLUE_NOTE, "definitions": "skeinlab/states.py (PC_GADGETS, pc_gadget_piece), bound by their exact "
         "source as " + skey + " and by their values for k <= " + str(A6_DEFINITIONS_KMAX) + " as " + dkey +
         "; the a-vector definition through the lemma it assumes",
         "proof": A6_REALISABILITY_PROOF_FILE + ", the every-k argument"},
        "For every k >= 1 and every perfect-code state s in S_k, the piece pc_gadget_piece(k, s) of skeinlab/states.py "
        "(S, int and 0 gadgets on the boundary vertices) has a-vector e_s, the unit vector of s. So the realisable "
        "a-vectors span the whole state space and, given the factorisation lemma for perfect codes, the connection "
        "rank equals rank W_k for every k (hand proof, independently reviewed in REVIEW-A6-R1).",
        scope, "proof", ev, gives="yes" if same else "unknown", assumptions=[lemma_sid])


def partitions(n, most=None):
    """The partitions of n as non-increasing tuples with parts at most `most` (default n)."""
    most = n if most is None else most
    if n == 0:
        yield ()
        return
    for first in range(min(n, most), 0, -1):
        for rest in partitions(n - first, first):
            yield (first,) + rest


def hook_dimension(shape):
    """f^shape, the number of standard Young tableaux of the shape: |shape|! over the product of its hook lengths."""
    if not shape:
        return 1
    cols = [sum(1 for r in shape if r > j) for j in range(shape[0])]
    num = 1
    for x in range(2, sum(shape) + 1):
        num *= x
    den = 1
    for i, r in enumerate(shape):
        for j in range(r):
            den *= (r - j - 1) + (cols[j] - i - 1) + 1
    return num // den


def cln_rank(t):
    """The rank over Q of H_t by Theorem 4.4 of CLN_SOURCE, t = 2n: the sum of f^(2 lambda) over the partitions lambda
    of n that do not cover (2, 2, 2), that is, have fewer than three parts of size at least 2. Returns (rank,
    [[lambda, f^(2 lambda)] for each omitted lambda])."""
    keep, omitted = 0, []
    for lam in partitions(t // 2):
        f = hook_dimension(tuple(2 * x for x in lam))
        if sum(1 for x in lam if x >= 2) >= 3:
            omitted.append([list(lam), f])
        else:
            keep += f
    return keep, omitted


def krylov_probe():
    """The checker's values on a finite probe (A6-R3's form of binding): its results at t = 2, 4 and 6 on the
    proposer's rows, handed over as lists through stagekit.probe_call (values of standard sorts only, card S1-R3)."""
    out = []
    for t in (2, 4, 6):
        p = KR.propose(t)
        out.append(probe_call(KC.check_krylov_rank, t, [list(m) for m in p["matchings"]], list(p["starts"]),
                              list(p["adj"]), list(p["q"])))
    return sha256_of_obj(out)


def krylov_lemma(ctx, add):
    """Lemma KR (card A6-R4). Its bound objects are the gate's alone (stagekit.gate_bound, card S1-R4): the stage's
    code version, which hashes the checker's exact source, and the inputs read so far, which include A6R4_LEMMA_FILE
    (read first, through util). Once reviews/gate.json has an entry under "A6:" + A6R4_SCOPE, it is a statement of kind
    proof that gives yes only while that entry's review read exactly these values. Before any entry, it is a
    conjecture that gives unknown and records the values a review would quote, since a proof must name a review
    (claims.validate_claim). The checker's source digest and its values on a finite probe are recorded as hints,
    outside the bound objects. Rebased on S1 to S1-R13: the lemma file is its proof file, bound by its SHA-256 (card
    S1-R5: a proof's read record must show its proof file), and what the review read of it is that same SHA-256, since
    the gate's inputs value, which a review quotes, holds the lemma file's; and the gate is read only by
    stagekit.proof_evidence (card S1-R6: stage code may not read it), whose record names the review its gate entry
    gave: none means no entry, or one that does not count, and the lemma is then a conjecture.

    Card D8-2 (REVIEW-A6-R2's nit N1): the inputs value also covers handoffs/A6.md, which stage A6a reads for its
    factorisation lemma before this one, so an edit of A6.md asks for a new review of Lemma KR too. That is kept: a
    binding that covers too much fails closed, and costs a review only when A6.md changes."""
    path = os.path.join(ROOT, *A6R4_LEMMA_FILE.split("/"))
    sha = file_sha256(path) if exists(path) else MISSING_FILE_SHA256          # card S1-R4: absence recorded
    skey, pkey = "source:krylov-rank-checker", "probe:krylov-rank-checker"
    src, parts = source_digest([KC.check_krylov_rank])
    hints = {skey: src, pkey: krylov_probe()}
    bound = gate_bound(ctx, {A6R4_LEMMA_FILE: sha})
    scope = A6R4_SCOPE
    formal = {"type": "a6-krylov-rank-lemma", "applies_to": scope, "proof": A6R4_LEMMA_FILE,
              "checker": "skeinlab.krylov_check.check_krylov_rank, bound through the code version of the stage that "
                         "runs it (card S1-R4)"}
    text = ("Lemma KR: let H be a square matrix over Q on an index set of N elements whose entries are unchanged "
            "by a group of permutations of the index set that is transitive on it, i0 an index, and q a "
            "polynomial over Q with q(0) != 0. If u = q(H) e_i0 satisfies H u = 0, then dim ker H = N u[i0] / "
            "q(0). The relabellings of the t points are such a group for the matchings connectivity matrix H_t; "
            "so when skeinlab.krylov_check.check_krylov_rank passes, the rows it checked are those of H_t and the "
            "rank it returns is the rank of H_t over Q (hand proof in " + A6R4_LEMMA_FILE + ").")
    ev, same = proof_evidence(ctx, "hand proof in " + A6R4_LEMMA_FILE + " (Lemma KR and its corollary for H_t)",
                              A6R4_REVIEW, bound, {A6R4_LEMMA_FILE: sha}, {}, {"hints": hints, "source_parts": parts},
                              "A6:" + scope, files=[A6R4_LEMMA_FILE])
    if ev["gate_review"]:
        return add(formal, text, scope, "proof", ev, gives="yes" if same else "unknown")
    stop = ("the hand proof in " + A6R4_LEMMA_FILE + " awaits its independent review, entered in " + SK.GATE_FILE +
            " under A6:" + scope + " (card A6-R4; the gate's reading: " + ev["stop"] + ")")
    return add(formal, text, scope, "conjecture", dict(ev, stop=stop), gives="unknown")


def _krylov_items(items):
    """How the look log hashes a proposal: t, N, q and the SHA-256 of its rows (the rows themselves are large)."""
    return [[p["t"], len(p["matchings"]), [str(x) for x in p["q"]], p["rows_sha256"]] for p in items]


def a6_matchings_rank_test(ctx):
    """Card A6-R4: Lemma KR, the controls at A4's t, then the frozen prediction rank H_t = cln_rank(t) over Q
    (t = A6R4_T: 12 at config full), one look, and the certified result."""
    add = tagged(ctx.add, "A6a")
    lemma = krylov_lemma(ctx, add)
    lemma_sid = next(r["statement_id"] for r in ctx.store.records if r["id"] == lemma)
    for t in A4_T[ctx.config]:
        a4 = next(r for r in ctx.store.records if r["statement"]["formal"].get("type") == "matrix-rank"
                  and r["statement"]["formal"]["t"] == t and r["statement"]["formal"]["field"] == "Q")
        expected = a4["statement"]["formal"]["rank"]
        p = KR.propose(t)
        try:
            res = KC.check_krylov_rank(t, p["matchings"], p["starts"], p["adj"], p["q"])
        except KC.KrylovRefused as exc:
            ctx.failures.append("A6-R4 control t=" + str(t) + " refused: " + str(exc))
            res = None
        agree = res is not None and res["rank"] == expected
        if res is not None and not agree:
            ctx.failures.append("A6-R4 control t=" + str(t) + ": rank " + str(res["rank"]) + ", A4 " + str(expected))
        add({"type": "a6-krylov-control", "applies_to": a4["scope"], "t": t, "field": "Q", "expected": expected},
            "Control: at t = " + str(t) + ", the rank over Q of H_" + str(t) + " given by the Krylov certificate "
            "equals A4's certified rank, " + str(expected) + ".",
            a4["scope"], "computed",
            ctx.evidence({}, {}, KRYLOV_CHECKER, ("rank " + str(res["rank"])) if res else "refused",
                         expected_claim=a4["id"], **(res if res else {"stop": "certificate refused"})),
            gives="yes" if agree else ("no" if res else "unknown"), rests_on=[a4["id"]], assumptions=[lemma_sid])
    t = A6R4_T[ctx.config]
    N = KC.odd_double_factorial(t)
    pred, omitted = cln_rank(t)
    scope = "matchings-matrix:t=" + str(t) + ":definition"
    formal = {"type": "a6-matchings-rank-prediction", "applies_to": scope, "t": t, "field": "Q", "rank": pred,
              "size": N, "definition": A4_DEFINITION, "source": CLN_SOURCE, "omitted_shapes": omitted,
              "derivation": "the sum of f^(2 lambda) over the partitions lambda of " + str(t // 2) + " with fewer "
                            "than three parts of size at least 2 (hook-length formula; run_all.cln_rank)"}
    text = ("Over Q, the matchings connectivity matrix H_" + str(t) + " (" + str(N) + " x " + str(N) + ") has rank " +
            str(pred) + ".")
    conj = add(formal, text, scope, "conjecture",
               ctx.evidence({}, {}, "none yet: frozen before the look", "not run",
                            stop="conjecture from " + CLN_SOURCE + ", frozen before the look; tested by the look"),
               gives="unknown")
    spec = {"kind": "A6a matchings rank", "t": t, "field": "Q", "proposer": "skeinlab.krylov.propose",
            "checker": KRYLOV_CHECKER, "lemma": A6R4_LEMMA_FILE}
    # the proposal is made only inside the look (HeldOut's generator form, as for fresh pieces)
    ho = HeldOut(None, ctx.log_path, ctx.store.ids, _generator=lambda: [KR.propose(t)], _spec=spec,
                 _encoder=_krylov_items)
    p = ho.look([conj])[0]
    try:
        res, why = KC.check_krylov_rank(t, p["matchings"], p["starts"], p["adj"], p["q"]), None
    except KC.KrylovRefused as exc:
        res, why = None, str(exc)
        ctx.failures.append("A6-R4 H_" + str(t) + " certificate refused: " + why)
    crel = "a6a/matchings-rank-t" + str(t) + ".json"
    ch = write_json(ctx.out, crel, {"t": t, "split": ho.split_id, "rows_sha256": p["rows_sha256"],
                                    "degree": p["degree"], "types": p["types"], "q": [str(x) for x in p["q"]],
                                    "check": res, "refused": why})
    del p
    if res is None:
        gives, extra = "unknown", {"stop": "certificate refused: " + why}
    else:
        gives, extra = ("yes" if res["rank"] == pred else "no"), dict(res)
    # A2-R1's pattern, as in B1's held-out test: the post-look piece has the frozen conjecture's statement (formal and
    # scope), so that statement reads the test's outcome; it does not rest on the conjecture (that would be circular)
    add(formal, text, scope, "computed",
        ctx.evidence({}, {crel: ch}, KRYLOV_CHECKER, ("rank " + str(res["rank"])) if res else "refused",
                     split=ho.split_id, **extra),
        gives=gives, assumptions=[lemma_sid])
    print("  A6a H_%d over Q: predicted %d, certificate %s [%s]" % (
        t, pred, str(res["rank"]) if res else "refused", seconds(ctx.t_start)), flush=True)


def krylov_orbit_probe():
    """The orbit checker's values on a finite probe, as krylov_probe's: its results at t = 2, 4 and 6."""
    out = []
    for t in (2, 4, 6):
        a, counts, q = KQ.propose_krylov_orbit(t)
        out.append(probe_call(KQC.check_krylov_orbit, t, a, counts, q))
    return sha256_of_obj(out)


def krylov_orbit_lemma(ctx, add, kr_sid):
    """Lemma KR-Q (card 0007), gated exactly as krylov_lemma gates Lemma KR: a conjecture that gives unknown until
    reviews/gate.json has an entry under "A6:" + KRQ_SCOPE, then a statement of kind proof. Its proof uses Lemma KR,
    whose statement id kr_sid it assumes."""
    path = os.path.join(ROOT, *KRQ_LEMMA_FILE.split("/"))
    sha = file_sha256(path) if exists(path) else MISSING_FILE_SHA256          # card S1-R4: absence recorded
    src, parts = source_digest([KQC.check_krylov_orbit])
    hints = {"source:krylov-orbit-checker": src, "probe:krylov-orbit-checker": krylov_orbit_probe()}
    bound = gate_bound(ctx, {KRQ_LEMMA_FILE: sha})
    scope = KRQ_SCOPE
    formal = {"type": "a6-krylov-orbit-lemma", "applies_to": scope, "proof": KRQ_LEMMA_FILE, "lemma_kr": kr_sid,
              "checker": "skeinlab.krylov_orbit_check.check_krylov_orbit, bound through the code version of the stage "
                         "that runs it (card S1-R4)"}
    text = ("Lemma KR-Q: let H be a square matrix over Q on an index set of N elements, G a group of permutations of the "
            "index set that leaves its entries unchanged and is transitive on it, K a subgroup of G that fixes an index b, "
            "A the matrix of H on the vectors constant on the orbits of K, e the unit vector at the orbit of b, and q a "
            "polynomial over Q with q(0) != 0. If z = q(A) e satisfies A z = 0, then dim ker H = N z[b] / q(0). For the "
            "matchings connectivity matrix H_t, with K the relabellings that fix one matching, the orbits are the "
            "partitions of t/2; so when skeinlab.krylov_orbit_check.check_krylov_orbit passes, the rank it returns is the "
            "rank of H_t over Q (hand proof in " + KRQ_LEMMA_FILE + ", given Lemma KR).")
    ev, same = proof_evidence(ctx, "hand proof in " + KRQ_LEMMA_FILE + " (Lemma KR-Q and its corollary for H_t)",
                              KRQ_REVIEW, bound, {KRQ_LEMMA_FILE: sha}, {}, {"hints": hints, "source_parts": parts},
                              "A6:" + scope, files=[KRQ_LEMMA_FILE])
    if ev["gate_review"]:
        return add(formal, text, scope, "proof", ev, gives="yes" if same else "unknown", assumptions=[kr_sid])
    stop = ("the hand proof in " + KRQ_LEMMA_FILE + " awaits its independent review, entered in " + SK.GATE_FILE +
            " under A6:" + scope + " (card 0007; the gate's reading: " + ev["stop"] + ")")
    return add(formal, text, scope, "conjecture", dict(ev, stop=stop), gives="unknown", assumptions=[kr_sid])


def frozen_prediction():
    """(t, rank) of KRQ_PREDICTION_FILE, the prediction committed before any certificate at that t was made."""
    data = loads_strict(read_bytes(os.path.join(ROOT, *KRQ_PREDICTION_FILE.split("/"))).decode("utf-8"))
    return data["t"], data["rank"]


def orbit_check(t, proposal):
    """(the checker's result, None), or (None, why) when it refuses."""
    a, counts, q = proposal
    try:
        return KQC.check_krylov_orbit(t, a, counts, q), None
    except KQC.OrbitRefused as exc:
        return None, str(exc)


def _orbit_items(t, items):
    """How the look log hashes a proposal: t, the quotient matrix, the orbit sizes and q."""
    return [[t, [list(row) for row in a], list(counts), [str(x) for x in q]] for a, counts, q in items]


def a6_orbit_rank_test(ctx):
    """Card 0007: Lemma KR-Q, its controls, then the frozen prediction rank H_t = cln_rank(t) over Q (t = KRQ_T: 20 at
    config full), one look, and the certified result. Runs after a6_matchings_rank_test, so the inputs the other A6a
    proofs are gated on do not change."""
    add = tagged(ctx.add, "A6a")
    kr = next(r for r in ctx.store.records if r["statement"]["formal"]["type"] == "a6-krylov-rank-lemma")
    lemma = krylov_orbit_lemma(ctx, add, kr["statement_id"])
    lemma_sid = next(r["statement_id"] for r in ctx.store.records if r["id"] == lemma)
    stored = {}
    for r in ctx.store.records:
        f = r["statement"]["formal"]
        if f["type"] == "matrix-rank" and f["field"] == "Q":
            stored[f["t"]] = (f["rank"], r["id"], r["scope"], "A4's certified rank")
        if f["type"] == "a6-matchings-rank-prediction" and r["kind"] == "computed" and r["gives"] == "yes":
            stored[f["t"]] = (f["rank"], r["id"], r["scope"], "A6-R4's certified rank")
    for t in KRQ_KNOWN_T[ctx.config]:
        if t not in stored:
            stored[t] = (cln_rank(t)[0], None, "matchings-matrix:t=" + str(t) + ":definition",
                         "the cited theorem's rank, a known value")
    before = len(ctx.failures)          # C1, below
    for t in sorted(stored):
        expected, claim, scope, what = stored[t]
        res, why = orbit_check(t, KQ.propose_krylov_orbit(t))
        agree = res is not None and res["rank"] == expected
        if not agree:
            ctx.failures.append("card 0007 control t=" + str(t) + ": " + (why or "rank " + str(res["rank"])) +
                                ", expected " + str(expected))
        add({"type": "a6-krylov-orbit-control", "applies_to": scope, "t": t, "field": "Q", "expected": expected,
             "against": what},
            "Control: at t = " + str(t) + ", the rank over Q of H_" + str(t) + " given by the certificate on the orbit "
            "quotient equals " + what + ", " + str(expected) + ".",
            scope, "computed",
            ctx.evidence({}, {}, KRQ_CHECKER, ("rank " + str(res["rank"])) if res else "refused",
                         expected_claim=claim, **(res if res else {"stop": "certificate refused: " + why})),
            gives="yes" if agree else ("no" if res else "unknown"), rests_on=[claim] if claim else [],
            assumptions=[lemma_sid])
    # C1 (SkeinRev's review of card 0007): the look can be blind only once, so it is not taken, nor the prediction stored,
    # by a checker that has just failed at a rank already known
    if len(ctx.failures) > before:
        raise StageRefused("the look at t = " + str(KRQ_T[ctx.config]) + " is not taken, since a control failed: " +
                           "; ".join(ctx.failures[before:]))
    t = KRQ_T[ctx.config]
    N = KC.odd_double_factorial(t)
    pred, omitted = cln_rank(t)
    if ctx.config == "full" and frozen_prediction() != (t, pred):
        raise StageRefused(KRQ_PREDICTION_FILE + " is not cln_rank's prediction at t = " + str(t))
    scope = "matchings-matrix:t=" + str(t) + ":definition"
    formal = {"type": "a6-matchings-rank-prediction", "applies_to": scope, "t": t, "field": "Q", "rank": pred,
              "size": N, "definition": A4_DEFINITION, "source": CLN_SOURCE, "omitted_shapes": omitted,
              "derivation": "the sum of f^(2 lambda) over the partitions lambda of " + str(t // 2) + " with fewer "
                            "than three parts of size at least 2 (hook-length formula; run_all.cln_rank)"}
    text = ("Over Q, the matchings connectivity matrix H_" + str(t) + " (" + str(N) + " x " + str(N) + ") has rank " +
            str(pred) + ".")
    conj = add(formal, text, scope, "conjecture",
               ctx.evidence({}, {}, "none yet: frozen before the look", "not run",
                            stop="conjecture from " + CLN_SOURCE + ", frozen before the look; tested by the look"),
               gives="unknown")
    spec = {"kind": "A6a matchings rank by orbits", "t": t, "field": "Q",
            "proposer": "skeinlab.krylov_orbit.propose_krylov_orbit", "checker": KRQ_CHECKER, "lemma": KRQ_LEMMA_FILE}
    # the proposal is made only inside the look (HeldOut's generator form, as in a6_matchings_rank_test)
    ho = HeldOut(None, ctx.log_path, ctx.store.ids, _generator=lambda: [KQ.propose_krylov_orbit(t)], _spec=spec,
                 _encoder=lambda items: _orbit_items(t, items))
    proposal = ho.look([conj])[0]
    res, why = orbit_check(t, proposal)
    if res is None:
        ctx.failures.append("card 0007 H_" + str(t) + " certificate refused: " + why)
    a, counts, q = proposal
    crel = "a6a/matchings-orbit-rank-t" + str(t) + ".json"
    ch = write_json(ctx.out, crel, {"t": t, "split": ho.split_id, "quotient": [list(row) for row in a],
                                    "orbit_sizes": list(counts), "q": [str(x) for x in q], "check": res, "refused": why})
    if res is None:
        gives, extra = "unknown", {"stop": "certificate refused: " + why}
    else:
        gives, extra = ("yes" if res["rank"] == pred else "no"), dict(res)
    add(formal, text, scope, "computed",
        ctx.evidence({}, {crel: ch}, KRQ_CHECKER, ("rank " + str(res["rank"])) if res else "refused",
                     split=ho.split_id, route="orbit quotient", **extra),
        gives=gives, assumptions=[lemma_sid])
    print("  A6a H_%d over Q by orbits: predicted %d, certificate %s [%s]" % (
        t, pred, str(res["rank"]) if res else "refused", seconds(ctx.t_start)), flush=True)


def a6_exact(ctx, tag, name, k, sets, outdir, lemma, random_tables=None, family=None):
    """The exactness method at one k (cards A06 and A06-R1). sets: census_sets(...); lemma: the
    statement id of the target's factorisation lemma (an assumption of every upper bound); family:
    (pieces, label) for realisability (witnesses), or None."""
    add = tagged(ctx.add, tag)
    lemma_sid = next(r["statement_id"] for r in ctx.store.records if r["id"] == lemma)
    states_f, w_f, a_f = ST.target(name)
    states = states_f(k)
    index = {s: i for i, s in enumerate(states)}
    W = w_f(k, states)
    wsha = sha256_of_obj(W)
    sid = "state-matrix:" + name + ":k=" + str(k) + ":" + wsha
    wrel = outdir + "/W-k" + str(k) + ".json.gz"
    wh = write_json(ctx.out, wrel, {"target": name, "k": k, "states": [ST.state_text(name, s) for s in states], "W": W})
    upper = {}
    for p in (None, 2):
        fld = field_name(p)
        total, ok, whys, nblocks = certify_blocks(W, p)
        if not ok:
            ctx.failures.append("A6 state-matrix certificate " + name + " k=" + str(k) + " " + fld)
        upper[fld] = (total, add(
            {"type": "a6-state-matrix-rank", "applies_to": sid, "target": name, "k": k, "field": fld,
             "states": len(states), "blocks": nblocks, "rank": total, "matrix_sha256": wsha,
             "lemma_statement": lemma_sid},
            "Over " + fld + ", the " + str(len(states)) + " x " + str(len(states)) + " state matrix W of " + name +
            " at k = " + str(k) + " (" + str(nblocks) + " diagonal blocks) has rank exactly " + str(total) +
            "; so, over " + fld + " and given the factorisation lemma (hand proof, independently reviewed in "
            "REVIEW-A6), the connection rank is at most " + str(total) + ".",
            sid, "computed" if ok else "estimate",
            ctx.evidence({}, {wrel: wh}, CHECKER + "; applied to each diagonal block (connected components of the "
                         "nonzero pattern; every entry outside the blocks checked to be 0)",
                         "pass" if ok else "FAIL: " + "; ".join(whys),
                         **({} if ok else {"stop": "checker refused a block"})), gives="yes",
            assumptions=[lemma_sid]))
    Wnz = [[j for j in range(len(states)) if W[i][j]] for i in range(len(states))]

    # step 2: the factorisation on every census gluing; the random control as a negative control
    fact_ids, fact_kinds, real = [], [], []
    for label, scope, pieces, T, tclaim, ranks in sets:
        A = [a_f(g, index) for g in pieces]
        bad = factor_failures(A, Wnz, T)
        arel = outdir + "/avectors-k" + str(k) + "-" + label.replace("<=", "le").replace("+", "p") + ".json.gz"
        ah = write_json(ctx.out, arel, {"target": name, "k": k, "census": scope, "A": A})
        if bad:
            ctx.failures.append("A6 factorisation fails " + name + " k=" + str(k) + " " + label + ": " + str(bad))
        fact_ids.append(add(
            {"type": "a6-factorisation", "applies_to": scope, "target": name, "k": k, "matrix_sha256": wsha},
            "On every gluing of two pieces of census " + scope + ", " + name + "(G1 o G2) = a(G1)^t W a(G2), with a(G) "
            "counted by its own enumeration and W the state matrix " + sid + ".",
            scope, "computed",
            ctx.evidence({wrel: wh}, {arel: ah}, "exact integer comparison on every entry of the census table "
                         "(a by skeinlab.states, the table by the parameter function)", "computed",
                         entries=len(pieces) ** 2, failures=bad),
            gives="no" if bad else "yes", rests_on=[tclaim, upper["Q"][1]]))
        fact_kinds.append("sample pairs" if label == "sample" else "census pairs")
        real.append((label, scope, pieces, A, tclaim))
        if random_tables and label in random_tables:
            rpieces, Tr, rclaim, rscope = random_tables[label]
            n_r = len(Tr)
            rbad = factor_failures([a_f(g, index) for g in rpieces], Wnz, Tr)
            add({"type": "a6-factorisation-control", "applies_to": rscope, "target": name, "k": k,
                 "control": "random-control", "matrix_sha256": wsha},
                "The factorisation check refuses the random control: on census " + rscope + ", random-control(G1 o G2) "
                "differs from a(G1)^t W a(G2) on at least one gluing, with the a-vectors and W of " + name + ".",
                rscope, "computed",
                ctx.evidence({}, {}, "the same exact comparison against the random control's table", "computed",
                             entries=n_r ** 2, failures=rbad),
                gives="yes" if rbad else "no", rests_on=[rclaim])
            if not rbad:
                ctx.failures.append("A6 factorisation control accepted the random control " + name + " k=" + str(k))

    # step 3: realisability: the span of realised a-vectors, and the gluing table of a basis of it
    sources = list(real)
    if family is not None:
        fpieces, flabel = family
        fA = [a_f(g, index) for g in fpieces]
        fbody = [[g.n, [list(e) for e in g.edges]] for g in fpieces]
        fscope = "a6-family:" + name + ":k=" + str(k) + ":" + sha256_of_obj({"label": flabel, "pieces": fbody})
        frel = outdir + "/family-k" + str(k) + ".json.gz"
        write_json(ctx.out, frel, {"target": name, "k": k, "label": flabel, "pieces": fbody, "count": len(fbody),
                                   "A": fA})
        sources.append((flabel, fscope, fpieces, fA, None))
    if not sources:
        raise ValueError("A6 " + name + " k=" + str(k) + ": no census, sample or family of pieces to realise states")
    span = {}
    basis_memo = {}
    for p in (None, 2):
        fld = field_name(p)
        best = None
        for label, scope, pieces, A, tclaim in sources:
            sel = _independent_rows(A, P_LARGE if p is None else 2)
            if best is None or len(sel) > len(best[1]):
                best = (label, sel, scope, pieces, A, tclaim)
        label, sel, scope, pieces, A, tclaim = best
        rows = [A[i] for i in sel]
        units = bool(rows) and all(is_unit(r) for r in rows)
        if units:
            # distinct unit vectors: a permutation of rows of the identity, rank = their number, checked directly
            cols = [r.index(1) for r in rows]
            ok = len(set(cols)) == len(cols)
            why = "every selected a-vector is a unit vector, all distinct" if ok else "repeated unit vector"
            dim = len(set(cols))
            checker = "direct check: distinct unit vectors (rows of the identity matrix)"
        else:
            cert = certify_rank(rows, p) if rows else None
            ok, why = check_certificate(rows, cert, p) if rows else (True, "empty")
            dim = cert["rank"] if rows else 0
            checker = CHECKER + " (rank of the selected a-vectors)"
        full = dim == len(states)
        bpieces = [pieces[i] for i in sel]
        bforms = [[g.n, [list(e) for e in g.edges]] for g in bpieces]
        rid = add(
            {"type": "a6-realisability", "applies_to": scope, "target": name, "k": k, "field": fld,
             "dimension": dim, "states": len(states), "source": label, "matrix_sha256": wsha},
            "Over " + fld + ", the a-vectors of the pieces of " + scope + " span a subspace of dimension " + str(dim) +
            " of the " + str(len(states)) + "-dimensional state space of " + name + " at k = " + str(k) +
            (" (all of it)." if full else "."),
            scope, "computed" if ok else "estimate",
            ctx.evidence({}, {}, checker, ("pass: " if ok else "FAIL: ") + why,
                         basis_pieces=bforms, **({} if ok else {"stop": "checker refused"})), gives="yes")
        lower = None
        if bpieces and k <= A6_BASIS_TABLE_MAX_K[ctx.config][name]:
            fn, conv = PARAM_BY_NAME[name]
            if bforms != basis_memo.get("forms"):
                basis_memo["forms"] = bforms
                basis_memo["table"] = [[fn(glue(G, H)) for H in bpieces] for G in bpieces]
            Tb = basis_memo["table"]
            bscope = "a6-basis:" + name + ":k=" + str(k) + ":" + fld + ":" + sha256_of_obj(bforms)
            brel = outdir + "/basis-table-k" + str(k) + "-" + ("Q" if p is None else "GF2") + ".json.gz"
            bh = write_json(ctx.out, brel, {"target": name, "k": k, "field": fld, "pieces": bforms, "table": Tb})
            sym = is_symmetric(Tb) and all(type(x) is int for row in Tb for x in row)
            btc = add({"type": "a6-basis-table", "applies_to": bscope, "target": name, "k": k, "field": fld,
                       "rows": len(Tb), "table_sha256": sha256_of_obj(Tb)},
                      "The gluing table of " + name + " on the " + str(len(Tb)) + " pieces " + bscope + " (a basis over " +
                      fld + " of the realised a-vectors) has SHA-256 " + sha256_of_obj(Tb) + " and is symmetric; every "
                      "entry computed by the parameter function on the glued graph.",
                      bscope, "computed", ctx.evidence({}, {brel: bh}, "symmetry checked", "symmetric" if sym else "NOT symmetric"),
                      gives="yes" if sym else "no")
            # the factorisation on the basis pieces too (the only check at k with no census table)
            Ab = [A[i] for i in sel]
            bbad = factor_failures(Ab, Wnz, Tb)
            if bbad:
                ctx.failures.append("A6 factorisation fails on the basis pieces " + name + " k=" + str(k) + " " + fld)
            fact_ids.append(add(
                {"type": "a6-factorisation", "applies_to": bscope, "target": name, "k": k, "matrix_sha256": wsha},
                "On every gluing of two pieces of " + bscope + ", " + name + "(G1 o G2) = a(G1)^t W a(G2), with a(G) "
                "counted by its own enumeration and W the state matrix " + sid + ".",
                bscope, "computed",
                ctx.evidence({wrel: wh}, {brel: bh}, "exact integer comparison on every entry of the basis table",
                             "computed", entries=len(Tb) ** 2, failures=bbad),
                gives="no" if bbad else "yes", rests_on=[btc, upper["Q"][1]]))
            fact_kinds.append("witness table" if units else "basis table")
            bc, brank = _block_rank_claim(ctx, add, Tb, bscope, name, conv, k, "basis " + fld, btc, brel, bh, p)
            lower = (brank, bc, "gluing table of the realised basis pieces")
        span[fld] = (dim, full, rid, lower)

    # step 4: exact rank, or bounds
    kinds = sorted(set(fact_kinds))
    evidence_text = (" + ".join(kinds) if kinds != ["witness table"] else "witness table only") if kinds else "none"
    result = {}
    for p in (None, 2):
        fld = field_name(p)
        U, uclaim = upper[fld]
        dim, full, rid, lower = span[fld]
        cands = [lower] if lower else []
        for label, scope, pieces, T, tclaim, ranks in sets:
            if fld in ranks:
                cands.append((ranks[fld][0], ranks[fld][1], "census table " + label))
        L = max(cands, key=lambda x: x[0]) if cands else None
        fact_ok = bool(fact_ids)
        base = {"target": name, "k": k, "field": fld, "factorisation_evidence": evidence_text,
                "lemma_statement": lemma_sid, "note": A6_LIT_NOTE[name], "pieces": GLUE_NOTE}
        # card A6-R4: the claims the statement rests on are named in its evidence, not in the statement, so that the
        # statement's identity does not change with its evidence (each claim id hashes its claim's code version)
        links = {"upper_bound_claim": uclaim, "realisability_claim": rid, "factorisation_claims": fact_ids}
        if L is not None and L[0] == U:
            add(dict(base, type="a6-exact-rank", applies_to=sid, rank=U),
                A6_LIT_LABEL[name] + " (" + A6_LIT_NOTE[name] + "): for k = " + str(k) + ", over " + fld + ", and for this convention "
                "and class of pieces, the connection rank of " + name + " is exactly " + str(U) + ", given the "
                "factorisation lemma (hand proof, independently reviewed in REVIEW-A6): the certified rank of a " +
                L[2] + " gives at least " + str(U) + ", and the certified rank of the state matrix gives at most " +
                str(U) + ". Finite factorisation checks at this k: " + evidence_text + ".",
                sid, "computed" if fact_ok else "estimate",
                ctx.evidence({}, {}, "the claims it rests on and the lemma it assumes", "computed", lower_source=L[2],
                             lower_bound_claim=L[1], **links,
                             **({} if fact_ok else {"stop": "no factorisation check at this k"})),
                gives="yes" if fact_ok else "unknown", rests_on=[L[1], uclaim, rid] + fact_ids,
                assumptions=[lemma_sid])
            result[fld] = ("exact", U, U)
        else:
            lo = L[0] if L else None
            txt = ("at least " + str(lo) + " and " if lo is not None else "") + "at most " + str(U)
            add(dict(base, type="a6-rank-bounds", applies_to=sid, lower=lo, upper=U, realised_span_full=full),
                "For k = " + str(k) + " and over " + fld + ", the connection rank of " + name + " is " + txt +
                (" (lower: " + L[2] + "; upper: the state matrix, given the factorisation lemma)" if L else
                 " (upper bound from the state matrix, given the factorisation lemma)") +
                ("; INFERENCE, not certified here: the realised a-vectors span the whole state space, so given the "
                 "lemma it equals the upper bound" if full else "") + ".",
                sid, "computed",
                ctx.evidence({}, {}, "the claims it rests on and the lemma it assumes", "computed",
                             realised_dimension=dim, states=len(states), lower_source=L[2] if L else None,
                             lower_bound_claim=L[1] if L else None, **links), gives="yes",
                rests_on=[x for x in ([L[1]] if L else []) + [uclaim, rid] + fact_ids], assumptions=[lemma_sid])
            result[fld] = ("bounds", lo, U)
    print("  %s %s k=%d: states %d, W rank Q/GF(2) %d/%d, realised span %d/%d, result %s, evidence %s [%s]" % (
        tag, name, k, len(states), upper["Q"][0], upper["GF(2)"][0], span["Q"][0], span["GF(2)"][0],
        {f: r for f, r in result.items()}, evidence_text, seconds(ctx.t_start)), flush=True)
    return result


def _block_rank_claim(ctx, add, T, scope, name, conv, k, level, tclaim, trel, th, p):
    """The rank of a basis table, certified block by block; (claim id, rank)."""
    total, ok, whys, nblocks = certify_blocks(T, p)
    fld = field_name(p)
    if not ok:
        ctx.failures.append("A6 basis-table certificate " + name + " k=" + str(k) + " " + fld + ": " + "; ".join(whys))
    formal = {"type": "a6-basis-rank", "applies_to": scope, "param": name, "convention": conv, "k": k, "level": level,
              "field": fld, "rank": total, "rows": len(T), "blocks": nblocks, "table_sha256": sha256_of_obj(T),
              "bound_on_connection_rank": "lower"}
    cid = add(formal, rank_text(fld, len(T), name, scope, total, k, what=BLOCK_WHAT), scope,
              "computed" if ok else "estimate",
              ctx.evidence({trel: th}, {}, CHECKER + "; applied to each diagonal block",
                           "pass" if ok else "FAIL: " + "; ".join(whys),
                           **({} if ok else {"stop": "checker refused a block"})),
              gives="yes" if ok else "unknown", rests_on=[tclaim])
    return cid, total


def a6_sample(k, edges_max):
    """The k = 5 (or larger) factorisation sample: boundary-only pieces with at most edges_max edges,
    and pieces with one interior vertex and no boundary edges."""
    pairs = list(combinations(range(k), 2))
    out = []
    for r in range(edges_max + 1):
        for es in combinations(pairs, r):
            out.append(BGraph(k, k, tuple(es)))
    for mask in range(1, 1 << k):
        out.append(BGraph(k, k + 1, tuple((b, k) for b in range(k) if mask >> b & 1)))
    return out


def a6_sample_set(ctx, tag, name, k, outdir):
    """A census set at k beyond the tables: the sample, its table computed by the parameter."""
    add = tagged(ctx.add, tag)
    pieces = a6_sample(k, A6_SAMPLE_EDGES[ctx.config])
    forms = [[g.n, [list(e) for e in g.edges]] for g in pieces]
    scope = "a6-sample:k=" + str(k) + ":" + sha256_of_obj(forms)
    fn, conv = PARAM_BY_NAME[name]
    cache = CompactValueCache([(name, fn, conv)])
    T = [[cache.values(glue(G, H))[0] for H in pieces] for G in pieces]
    rel = outdir + "/sample-k" + str(k) + ".json.gz"
    h = write_json(ctx.out, rel, {"k": k, "param": name, "pieces": forms, "table": T})
    tclaim = add({"type": "a5-table", "applies_to": scope, "param": name, "convention": conv,
                  "parallel_edges": PARALLEL_EDGE_CONVENTION, "k": k, "level": "sample", "rows": len(T),
                  "table_sha256": sha256_of_obj(T)},
                 "The table T[G][H] = " + name + "(glue(G, H)) over " + scope + " (" + str(len(T)) + " x " + str(len(T)) +
                 ") has SHA-256 " + sha256_of_obj(T) + " and is symmetric.",
                 scope, "computed", ctx.evidence({}, {rel: h}, "every entry computed; symmetry checked",
                                                 "symmetric" if is_symmetric(T) else "NOT symmetric"),
                 gives="yes" if is_symmetric(T) else "no")
    return ("sample", scope, pieces, T, tclaim, {})


def stage_a6a(ctx):
    name = "hamiltonian-cycles"
    out = "a6a"
    lemma = a6_lemma(ctx, "A6a", name)
    for k in sorted(CONFIGS[ctx.config]):
        sets = census_sets(ctx, name, k)
        rnd = census_sets(ctx, RANDOM, k)
        rtables = {lab: (pcs, T, tc, sc) for lab, sc, pcs, T, tc, rk in rnd}
        a6_exact(ctx, "A6a", name, k, sets, out, lemma, random_tables=rtables, family=a6_family(ctx, name, k))
    for k in A6_EXTRA_K[ctx.config][name]:
        sets = [a6_sample_set(ctx, "A6a", name, k, out)] if k == 5 else []
        a6_exact(ctx, "A6a", name, k, sets, out, lemma, family=a6_family(ctx, name, k))
    a6_matchings_rank_test(ctx)
    a6_orbit_rank_test(ctx)


def a6_census_tables(ctx, tag, params, k, outdir):
    """Tables of the A6 parameters on the A1 census (k, n <= n_max), ranks over Q and GF(2)."""
    add = tagged(ctx.add, tag)
    nmax = CONFIGS[ctx.config][k]
    graphs = enumerate_census(k, nmax)
    rec = census_record(k, nmax, graphs)
    cid = census_id(rec)
    census_claim = next(r["id"] for r in ctx.store.records if r["statement"]["formal"]["type"] == "census"
                        and r["scope"] == cid)
    N = len(graphs)
    nr = min(N, RANDOM_CAP)
    rid, rclaim = cid, census_claim
    if nr < N:
        rid = next(r["scope"] for r in ctx.store.records if r["statement"]["formal"]["type"] == "census-subset"
                   and r["statement"]["formal"]["parent"] == cid)
        rclaim = next(r["id"] for r in ctx.store.records if r["scope"] == rid)
    vt = build_value_table(CompactValueCache(params), graphs, graphs)
    level = "n<=" + str(nmax)
    for i, (name, _, conv) in enumerate(params):
        n_l = nr if name == RANDOM else N
        scope, sclaim = (rid, rclaim) if name == RANDOM else (cid, census_claim)
        T = [[vt[a][b][i] for b in range(n_l)] for a in range(n_l)]
        sym = is_symmetric(T)
        if not sym:
            ctx.failures.append("A6 table " + name + " k=" + str(k) + " not symmetric")
        trel = outdir + "/table-" + name + "-k" + str(k) + "-n" + str(nmax) + ".json.gz"
        th = write_json(ctx.out, trel, {"param": name, "k": k, "census": scope, "table": T})
        tsha = sha256_of_obj(T)
        tclaim = add({"type": "a5-table", "applies_to": scope, "param": name, "convention": conv,
                      "parallel_edges": PARALLEL_EDGE_CONVENTION, "k": k, "level": level, "rows": n_l,
                      "table_sha256": tsha},
                     "The table T[G][H] = " + name + "(glue(G, H)) over " + scope + " (" + str(n_l) + " x " + str(n_l) +
                     ") has SHA-256 " + tsha + " and is symmetric.",
                     scope, "computed", ctx.evidence({}, {trel: th}, "every entry computed from both sides; symmetry checked",
                                                     "symmetric" if sym else "NOT symmetric"),
                     gives="yes" if sym else "no", rests_on=[sclaim])
        for p in (None, 2):
            _rank_claim(ctx, T, scope, name, conv, k, level, tclaim, trel, th, add=add, p=p)
    print("  %s census tables k=%d (N=%d) [%s]" % (tag, k, N, seconds(ctx.t_start)), flush=True)


def a6_target(ctx, tag, params, outdir):
    name = params[0][0]
    for k in sorted(CONFIGS[ctx.config]):
        a6_census_tables(ctx, tag, params, k, outdir)
    cfg = A5_LAYERS[ctx.config]
    interp = []
    for k in sorted(cfg):
        interp += a5_one_k(ctx, k, *cfg[k], params=params, tag=tag, outdir=outdir, new_count=A6_NEW[ctx.config])
    if any(x[0] == RANDOM and x[2] for x in interp):
        ctx.failures.append("pipeline fault: the random control qualifies as an interpretable algebra (" + tag + ")")
    run_a3(ctx.config, ctx.store, ctx.add, ctx.evidence, ctx.log_path, ctx.failures, ctx.out, None, ctx.t_start,
           params=params, tag=tag, outdir=outdir)
    lemma = a6_lemma(ctx, tag, name)
    if name == "perfect-codes":
        a6_realisability_proof(ctx, tag, lemma)
    for k in sorted(CONFIGS[ctx.config]):
        sets = census_sets(ctx, name, k, tag=tag)
        rnd = census_sets(ctx, RANDOM, k, tag=tag)
        rtables = {lab: (pcs, T, tc, sc) for lab, sc, pcs, T, tc, rk in rnd}
        a6_exact(ctx, tag, name, k, sets, outdir, lemma, random_tables=rtables, family=a6_family(ctx, name, k))
    for k in A6_EXTRA_K[ctx.config][name]:
        sets = [a6_sample_set(ctx, tag, name, k, outdir)] if k == 5 else []
        a6_exact(ctx, tag, name, k, sets, outdir, lemma, family=a6_family(ctx, name, k))


def a6_family(ctx, name, k):
    """Witness pieces for realisability: one per state with a unit a-vector (Hamiltonian cycles,
    perfect codes), or the gadget products (maximal independent sets)."""
    if name == "hamiltonian-cycles":
        return ST.ham_witnesses(k, ST.ham_states(k)), "unit-vector witnesses (every edge subdivided)"
    if name == "maximal-independent-sets":
        return ST.mis_witnesses(k), "products of one gadget per boundary vertex (none, pendant, path)"
    return (ST.pc_witnesses(k, ST.pc_states(k)),
            "unit-vector witnesses (S, int and 0 gadgets on the boundary vertices, card A06-R1)")


def stage_a6b(ctx):
    a6_target(ctx, "A6b", PARAMS_A6B, "a6b")


def stage_a6c(ctx):
    a6_target(ctx, "A6c", PARAMS_A6C, "a6c")


def basis_block(vt, R, p):
    """(R, M) as the new-piece check uses them, recomputed after the look from the discovery values.
    Review R1-N4: the caller compares them with the frozen claim read back from the store."""
    R = list(R)
    return R, [[vt[a][b][p] for b in R] for a in R]


def _store_record(store, claim_id):
    for rec in reversed(store.records):
        if rec["id"] == claim_id:
            return rec
    raise KeyError(claim_id)


def store_formal(store, claim_id):
    return _store_record(store, claim_id)["statement"]["formal"]


def store_statement(store, claim_id):
    """Card D8-2: the statement id of a claim in the store. A statement that names another names it by this, which does
    not change with the code version."""
    return _store_record(store, claim_id)["statement_id"]


def direct_refutation_search(fn, graphs):
    """(G1, G2, H) for a pair of pieces with equal f whose gluing rows differ, or None. Every
    value comes from fn itself on the actual graphs (no value cache, no canonical form)."""
    groups = {}
    for i, g in enumerate(graphs):
        groups.setdefault(fn(as_mgraph(g)), []).append(i)
    for members in groups.values():
        if len(members) < 2:
            continue
        first = [fn(glue(graphs[members[0]], h)) for h in graphs]
        for i in members[1:]:
            row = [fn(glue(graphs[i], h)) for h in graphs]
            if row != first:
                return members[0], i, next(c for c in range(len(graphs)) if row[c] != first[c])
    return None


def algebra_outcomes(closure_failures, comm, assoc):
    """{prop: (gives, evidence extras)} for closure, commutative, associative (review R1-N3).
    A failed closure reads no; commutativity and associativity then read unknown with a stop."""
    if closure_failures:
        stop = {"stop": "closure fails on this census: the constants do not define a product on the basis"}
        return {"closure": ("no", {}), "commutative": ("unknown", stop), "associative": ("unknown", stop)}
    return {"closure": ("yes", {}), "commutative": ("yes" if comm else "no", {}),
            "associative": ("yes" if assoc else "no", {})}


def disc_id_of(pieces, scope):
    return pieces[scope][3]


class _Rows:
    """Read-only view T[i][j] = vt[i][j][p] without copying the value table."""

    def __init__(self, vt, p):
        self.vt, self.p = vt, p

    def __len__(self):
        return len(self.vt)

    def __getitem__(self, i):
        return _Row(self.vt[i], self.p)


class _Row:
    def __init__(self, row, p):
        self.row, self.p = row, p

    def __getitem__(self, j):
        return self.row[j][self.p]

    def __len__(self):
        return len(self.row)

    def __eq__(self, other):
        p = self.p
        return all(a[p] == b[p] for a, b in zip(self.row, other.row))

    def __ne__(self, other):
        return not self.__eq__(other)


# ---------------------------------------------------------------------------------------------
# B1 (card B1-build): Track B's first milestone, exact answers and proved limits for small TSP instances. The
# pipeline is skeinlab/trackb.py, handed the binding helpers (skeinlab.stagekit.Helpers: source_digest and
# proof_evidence, card A6-R3) so that its lemma statements are bound the way A6's are. Card S1: this dispatcher writes
# no claim content. Card S1-R4: it runs in an interpreter of its own, started from skeinlab/stage_b1.py
# (skeinlab/stagerun.py), so no code of this dispatcher or of another stage runs beside it.

def worker_command(name):
    """The fixed text a Track B stage's interpreter is started with (its worker module checks it, card S1-R4)."""
    return "import skeinlab." + WORKERS[name] + " as w; w.main()"


def run_worker(name, ctx, store_path, prior, fresh):
    """Card S1-R4: run Track B stage `name` in an interpreter of its own (skeinlab/stagerun.py) and return its result
    ({"version", "interpreter", "inputs", "failures", "claims"}); StageRefused if it refused, stopped without a result,
    or ran another code version than this run computed (a file of its closure was saved while the run was going, or its
    interpreter differs; card D8-2: the refusal says which). Its failures join this run's."""
    result = os.path.join(ctx.out, "worker-" + name + ".json")
    if os.path.exists(result):
        os.remove(result)
    req = {"stage": name, "config": ctx.config, "out": ctx.out, "store": store_path, "prior": prior, "fresh": fresh,
           "log": ctx.log_path, "command": ctx.command, "result": result}
    code = subprocess.call([sys.executable] + WORKER_FLAGS + ["-c", worker_command(name), canonical_json(req)],
                           cwd=ROOT, env=pinned_env())          # card S1-R5: pinned, as the run itself
    if not os.path.exists(result):
        raise StageRefused("stage " + name + "'s interpreter stopped (exit " + str(code) + ") without a result; its "
                           "output is above")
    res = loads_strict(read_bytes(result).decode("utf-8"))
    os.remove(result)
    if "refused" in res:
        raise StageRefused("stage " + name + "'s interpreter refused: " + res["refused"])
    if code != 0:
        raise StageRefused("stage " + name + "'s interpreter exited " + str(code))
    if res["version"] != ctx.version:
        raise StageRefused("stage " + name + " ran code version " + res["version"] + ", not this run's " + ctx.version +
                           " (what differs, the stage's first: " +
                           stage_difference(name, res["version"], res["interpreter"]) + "); rerun it")
    ctx.failures.extend(res["failures"])
    return res


def launch(argv):
    """Card S1-R5 (Codex Q's S1-R4 finding 4): the command line's entry. A run of the pipeline is pinned
    (stagekit.pinned_refusal: hash seed 0, no optimisation, card D8-2: UTF-8 mode
    stagekit.PINNED_UTF8, no PYTHON variable but PYTHONHASHSEED), so that two runs
    of the same code on the same files never differ by the interpreter's settings, and the interpreter named in every
    code version says so. If this interpreter is not pinned, the same command is started again in one that is (python
    stagekit.PINNED_FLAGS, this file, the same arguments, stagekit.pinned_env) and its exit status returned; a second interpreter that is
    still not pinned refuses (exit 2) rather than start a third."""
    if pinned_refusal() is None:
        return main(argv)
    if os.environ.get("SKEINLAB_PINNED_START") == "1":
        print("REFUSED: " + pinned_refusal() + ", though it was started pinned", flush=True)
        return 2
    env = pinned_env()
    env["SKEINLAB_PINNED_START"] = "1"
    return subprocess.call([sys.executable] + PINNED_FLAGS + [os.path.abspath(__file__)] + list(argv), env=env)


# card S1-R5: the end of this file's top level (see _DISPATCHER_BEGIN)
DISPATCHER_READS = reads_since(_DISPATCHER_BEGIN[0])
DISPATCHER_OPENS = opens_since(_DISPATCHER_BEGIN[1])
DISPATCHER_CODE_REFUSAL = dispatcher_refusal(keep_source(__file__), HOUSEKEEPING, ROOT)

if __name__ == "__main__":
    sys.exit(launch(sys.argv[1:]))
