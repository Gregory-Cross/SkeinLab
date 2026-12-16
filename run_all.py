"""One command: census -> tables -> certified ranks -> A2 (split, prediction, held-out looks,
algebra, refutation pairs) -> claims -> REPORT.md.

    python run_all.py                              full configuration, writes results/
    python run_all.py --config small --out DIR     small configuration (used by the tests)
    python run_all.py --stage A5                   reuse the earlier stages after checking their
                                                   recorded hashes, rerun A5 (see STAGES below)

Deterministic: no clocks, no randomness, sorted keys, LF endings, gzip with mtime 0; two runs
give byte-identical files. A fresh run deletes only the files this script writes
(claims.jsonl, REPORT.md, UNKNOWNS.json.gz, holdout_log.jsonl, stages.json, and *.json / *.json.gz in
census/, tables/, certs/, a2/, a3/, a4/, a5/, a6a/, a6b/, a6c/, b1/) and starts a fresh store and a fresh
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
import copy
import gzip
import hashlib
import inspect
import json
import marshal
import os
import sys
import time
import types
from fractions import Fraction

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)

from skeinlab import algebra as A  # noqa: E402
from skeinlab import identities as I  # noqa: E402
from itertools import combinations  # noqa: E402

from skeinlab import scaling as S  # noqa: E402
from skeinlab import states as ST  # noqa: E402
from skeinlab import tsp as TSP  # noqa: E402
from skeinlab.census import FRESH_RULE, GENERATOR, piece_class, burnside_count, census_id, census_record, enumerate_census  # noqa: E402
from skeinlab.claims import Store, make_claim  # noqa: E402
from skeinlab.graphs import BGraph, glue  # noqa: E402
from skeinlab.holdout import HeldOut  # noqa: E402
from skeinlab.linalg import P_LARGE, certify_rank, field_name  # noqa: E402
from skeinlab.linalg_check import check_certificate, det_nonzero_q  # noqa: E402
from skeinlab.params import PARALLEL_EDGE_CONVENTION, PARAM_BY_NAME, PARAMS, PARAMS_A6B, PARAMS_A6C  # noqa: E402
from skeinlab import trackb as TRACKB  # noqa: E402
from skeinlab.report import BLOCK_WHAT, build_report, rank_text, unknown_statements  # noqa: E402
from skeinlab.tables import (CompactValueCache, ValueCache, as_mgraph, build_value_table, is_symmetric,  # noqa: E402
                             project)
from skeinlab.util import canonical_json, code_version, file_sha256, loads_strict, sha256_of_obj, write_text  # noqa: E402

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


def seconds(t0):
    ms = (time.perf_counter_ns() - t0) // 1000000
    return str(ms // 1000) + "." + str(ms % 1000 // 100) + "s"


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
    for sub in ("census", "tables", "certs", "a2", "a3", "a4", "a5", "a6a", "a6b", "a6c", "b1"):
        d = os.path.join(out, sub)
        if os.path.isdir(d):
            for name in os.listdir(d):
                if name.endswith(".json") or name.endswith(".json.gz"):
                    os.remove(os.path.join(d, name))


def write_json(out, rel, obj):
    path = os.path.join(out, *rel.split("/"))
    if rel.endswith(".gz"):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        data = gzip.compress((canonical_json(obj) + "\n").encode("utf-8"), compresslevel=9, mtime=0)
        with open(path, "wb") as fh:
            fh.write(data)
    else:
        write_text(path, canonical_json(obj) + "\n")
    return file_sha256(path)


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


class Ctx:
    """What every stage needs: configuration, output folder, the store and the look log."""

    def __init__(self, config, out, store, log_path, version, command, t_start):
        self.config, self.out, self.store, self.log_path = config, out, store, log_path
        self.version, self.command, self.t_start = version, command, t_start
        self.failures = []
        self.pindex = {name: i for i, (name, _, _) in enumerate(PARAMS)}

    def evidence(self, inputs, outputs, checker, result, **extra):
        ev = {"code_version": self.version, "command": self.command, "inputs": inputs, "outputs": outputs,
              "checker": checker, "checker_result": result}
        ev.update(extra)
        return ev

    def add(self, formal, text, scope, kind, ev, gives="yes", rests_on=(), assumptions=()):
        return self.store.append(make_claim(formal, text, scope, kind, ev, gives=gives, rests_on=rests_on,
                                            assumptions=assumptions))


# ---------------------------------------------------------------------------------------------
# Stages (card A05). A full run runs every stage in order. `--stage NAME` reuses the stages
# before NAME after checking every hash recorded for them in results/stages.json (each output
# file, and their segments of claims.jsonl and holdout_log.jsonl), refuses (exit 2, nothing
# changed) on any mismatch, and otherwise reruns NAME and every stage after it. Later stages are
# rerun rather than reused, so nothing kept can be stale relative to a rerun stage.

STAGES = ("A1-A2", "A3", "A4", "A5", "A6a", "A6b", "A6c", "B1")
STAGE_DIRS = {"A1-A2": ("census", "tables", "certs", "a2"), "A3": ("a3",), "A4": ("a4",), "A5": ("a5",),
              "A6a": ("a6a",), "A6b": ("a6b",), "A6c": ("a6c",), "B1": ("b1",)}
MANIFEST = "stages.json"
# card B1-build (O5): every open statement (unknown or conflict), with what it misses or the stop that left it
# open, read from the store after every stage, like REPORT.md
UNKNOWNS = "UNKNOWNS.json.gz"


class StageRefused(RuntimeError):
    pass


def _lines(path):
    if not os.path.exists(path):
        return []
    with open(path, "rb") as fh:
        return fh.read().splitlines(keepends=True)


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


def check_reuse(out, config, upto):
    """(claim lines, log lines) of the verified prefix of stages STAGES[:upto]; StageRefused if a
    recorded hash does not match, or if anything needed is missing."""
    mpath = os.path.join(out, MANIFEST)
    if not os.path.exists(mpath):
        raise StageRefused("no " + MANIFEST + " in " + out + ": run the full pipeline first")
    with open(mpath, "r", encoding="utf-8") as fh:
        man = loads_strict(fh.read())
    if man.get("config") != config:
        raise StageRefused("recorded configuration " + repr(man.get("config")) + " differs from " + repr(config))
    recorded = man.get("stages", [])
    if [s["name"] for s in recorded[:upto]] != list(STAGES[:upto]):
        raise StageRefused("the manifest does not record the stages " + ", ".join(STAGES[:upto]) + " in order")
    claims, log = _lines(os.path.join(out, "claims.jsonl")), _lines(os.path.join(out, "holdout_log.jsonl"))
    c0 = l0 = 0
    for s in recorded[:upto]:
        for rel, sha in sorted(s["files"].items()):
            path = os.path.join(out, *rel.split("/"))
            if not os.path.exists(path):
                raise StageRefused("stage " + s["name"] + ": missing " + rel)
            if file_sha256(path) != sha:
                raise StageRefused("stage " + s["name"] + ": " + rel + " does not match its recorded SHA-256")
        extra = sorted(set(stage_files(out, s["name"])) - set(s["files"]))
        if extra:
            raise StageRefused("stage " + s["name"] + ": unrecorded files " + ", ".join(extra))
        c1, l1 = c0 + s["claims"]["lines"], l0 + s["log"]["lines"]
        if len(claims) < c1 or _segment_sha(claims[c0:c1]) != s["claims"]["sha256"]:
            raise StageRefused("stage " + s["name"] + ": its claims.jsonl lines do not match their recorded SHA-256")
        if len(log) < l1 or _segment_sha(log[l0:l1]) != s["log"]["sha256"]:
            raise StageRefused("stage " + s["name"] + ": its holdout_log.jsonl lines do not match their recorded SHA-256")
        c0, l0 = c1, l1
    return claims[:c0], log[:l0], recorded[:upto]


def _rewrite(path, lines):
    with open(path, "wb") as fh:
        fh.write(b"".join(lines))


def main(argv):
    out = os.path.join(ROOT, "results")
    config = "full"
    stage = None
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
        else:
            raise SystemExit("unknown argument " + a)
    command = "python run_all.py" + ("" if config == "full" else " --config " + config)
    t_start = time.perf_counter_ns()
    os.makedirs(out, exist_ok=True)
    claims_path = os.path.join(out, "claims.jsonl")
    log_path = os.path.join(out, "holdout_log.jsonl")
    start = 0 if stage is None else STAGES.index(stage)
    kept = []
    if start == 0:
        clean(out)
        for name in (MANIFEST,):
            if os.path.exists(os.path.join(out, name)):
                os.remove(os.path.join(out, name))
    else:
        try:
            claim_lines, log_lines, kept = check_reuse(out, config, start)
        except StageRefused as exc:
            print("REFUSED: " + str(exc), flush=True)
            return 2
        nfiles = sum(len(s["files"]) for s in kept)
        print("reusing stages " + ", ".join(STAGES[:start]) + " after checking " + str(nfiles) + " file hashes and "
              "their claim and look-log segments; rerunning " + ", ".join(STAGES[start:]), flush=True)
        old_log = _lines(log_path)
        if len(old_log) > len(log_lines):
            print("replacing " + str(len(old_log) - len(log_lines)) + " look-log lines of the rerun stages; one look "
                  "means one look per run of a stage", flush=True)
        _rewrite(claims_path, claim_lines)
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
        versions = sorted({s["code_version"] for s in kept})
        if versions != [code_version(ROOT)]:
            print("note: the reused stages were produced by code version(s) " + ", ".join(versions) +
                  "; this run is " + code_version(ROOT) + " (the report lists every version)", flush=True)
    store = Store(claims_path, fresh=(start == 0))
    ctx = Ctx(config, out, store, log_path, code_version(ROOT), command, t_start)
    runners = {"A1-A2": stage_a1a2, "A3": stage_a3, "A4": stage_a4, "A5": stage_a5, "A6a": stage_a6a,
               "A6b": stage_a6b, "A6c": stage_a6c, "B1": stage_b1}
    manifest = {"config": config, "stages": list(kept)}
    for name in STAGES[start:]:
        c0, l0 = len(_lines(claims_path)), len(_lines(log_path))
        runners[name](ctx)
        cl, ll = _lines(claims_path), _lines(log_path)
        manifest["stages"].append({"name": name, "code_version": ctx.version,
                                   "claims": {"lines": len(cl) - c0, "sha256": _segment_sha(cl[c0:])},
                                   "log": {"lines": len(ll) - l0, "sha256": _segment_sha(ll[l0:])},
                                   "files": stage_files(out, name)})

    report = build_report(claims_path, log_path)
    write_text(os.path.join(out, "REPORT.md"), report + "\n")
    write_json(out, UNKNOWNS, unknown_statements(claims_path))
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
                rid, "computed", evidence({crel: ch}, {srel: sh}, "none (definition)", "n/a"),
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
                results.append(check_certificate(T, cert))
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
                        acc, why = check_certificate(Tc, bad)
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
            scope, "computed", evidence({crel: ch}, {}, "none (definition)", "n/a"))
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
        ok, why = check_certificate(D, cert)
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
        base = {"type": "discovery-reaches-rank", "applies_to": scope, "param": name, "k": k, "prediction": conj,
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
            okc, why = check_certificate(rows, cert)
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
            add({"type": "planted-control", "applies_to": iid, "identity": hq, "heldout": ho.split_id},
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
            ok, why = check_certificate(H, cert)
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
    ok, why = check_certificate(T, cert)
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
                rid, "computed", ctx.evidence({crel: ch}, {}, "none (definition)", "n/a"), rests_on=[lclaim])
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
            ok, why = check_certificate(T, cert)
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
    if file_sha256(cpath) != csha:
        ctx.failures.append("A5 rank-1: census file " + crel + " does not match its recorded SHA-256")
        return
    with open(cpath, "r", encoding="utf-8") as fh:
        graphs = [S.as_bgraph(x, 1) for x in loads_strict(fh.read())["graphs"]]
    for ref in targets:
        name = ref["statement"]["formal"]["param"]
        tc = tables[name]
        (trel, tsha), = tc["evidence"]["outputs"].items()
        tpath = os.path.join(ctx.out, *trel.split("/"))
        if file_sha256(tpath) != tsha:
            ctx.failures.append("A5 rank-1: " + trel + " does not match its recorded SHA-256")
            continue
        with open(tpath, "rb") as fh:
            T = loads_strict(gzip.decompress(fh.read()).decode("utf-8"))["table"]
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
CANDIDATE_NOTE = ("candidate; independently reviewed (REVIEW-A6; the perfect-code gadget realisability, which gives "
                  "k = 5 and every k, in REVIEW-A6-R1); literature check beyond abstracts done (LIT-A6-R1); novelty not "
                  "established")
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
# the run uses), and for the realisability proof the gadget functions below, looked up at run time.
A6_GADGET_ROOTS = ("pc_gadget_piece", "pc_witnesses")
A6_REVIEWED_SOURCES = {"hamiltonian-cycles": "ae4986269f4f37cc52774d8a5462a9235f49825fd245bfd98284be013377aea6",
                       "maximal-independent-sets": "26573c24f53a7bb1276985662c994f15b863d25bb3171734925dc6706e107d6b",
                       "perfect-codes": "f848375c6339183fde51b1a637c6f8eae0ece15ea1e375269d0f56865851a0b9"}
A6_REVIEWED_GADGET_SOURCES = "03b015304c0d55839423bacd8e4889e329c3634aaf35b5b7ac91a36ac481c986"
# card A6-R3 (nit A6R2-N1): each proof claim records the SHA-256 of the review files it relies on
# (review_sha256), copied by script from the files in the coordinator's review folder.
A6_REVIEW_FILES = {"REVIEW-A6": "b1e7f207398f10957f6538ee1dd964e6d3f39ce4e1d4029d2b273ab91d63d458", "REVIEW-A6-R1": "0d8c1e5703193cd442cfbb7f68fb50b55915306f360d159e521f50ee35c0b70b"}
MISSING_FILE_SHA256 = "0" * 64     # recorded as the bound SHA-256 of a proof file that does not exist


def _read_json_checked(ctx, rel, sha):
    path = os.path.join(ctx.out, *rel.split("/"))
    if file_sha256(path) != sha:
        raise StageRefused(rel + " does not match the SHA-256 recorded by the claim that wrote it")
    with open(path, "rb") as fh:
        data = fh.read()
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
    nonzero pattern), every entry off the blocks checked to be 0: (rank, ok, reasons, blocks)."""
    blocks = ST.blocks(M)
    total, ok_all, whys = 0, True, []
    for b in blocks:
        Mb = [[M[i][j] for j in b] for i in b]
        cert = certify_rank(Mb, p)
        ok, why = check_certificate(Mb, cert)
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
    for k in range(1, kmax + 1):
        states = states_f(k)
        index = {s: i for i, s in enumerate(states)}
        body.append({"k": k, "states": [ST.state_text(name, s) for s in states], "W": w_f(k, states),
                     "avectors": [a_f(g, index) for g in enumerate_census(k, max(k, 4))]})
    return sha256_of_obj(body)


def _code_names(code):
    names = set(code.co_names)
    for c in code.co_consts:
        if isinstance(c, types.CodeType):
            names |= _code_names(c)
    return names


def source_digest(roots):
    """SHA-256 of the exact source of the functions `roots` and of everything in skeinlab they use
    (card A6-R3): starting from the roots, every global name a function's code (or a nested function's)
    reads is followed. A skeinlab function or class contributes its source text (inspect.getsource)
    and its default arguments; a function with no source file (made at run time) contributes its
    marshalled code; a namedtuple its fields; any other skeinlab-level value its repr; an object from
    outside skeinlab its module and name. Returns (digest, sorted part names)."""
    parts, todo = {}, list(roots)
    while todo:
        obj = todo.pop()
        key = obj.__module__ + "." + obj.__qualname__
        if key in parts:
            continue
        if isinstance(obj, type):
            fields = getattr(obj, "_fields", None)
            try:
                parts[key] = inspect.getsource(obj)
            except (OSError, TypeError):
                if fields is None:
                    raise StageRefused("no source for class " + key)
                parts[key] = "namedtuple " + obj.__name__ + " " + repr(fields)
            codes = [v.__code__ for v in vars(obj).values() if isinstance(v, types.FunctionType)]
            glob = sys.modules[obj.__module__].__dict__
        else:
            try:
                text = inspect.getsource(obj)
            except (OSError, TypeError):
                text = "no source file; code " + marshal.dumps(obj.__code__).hex()
            parts[key] = text + "\ndefaults " + repr(obj.__defaults__)
            codes, glob = [obj.__code__], obj.__globals__
        mod = obj.__module__
        for name in sorted(set().union(*[_code_names(c) for c in codes])):
            if name not in glob:
                continue
            v = glob[name]
            if isinstance(v, (types.FunctionType, type)):
                if v.__module__.startswith("skeinlab"):
                    todo.append(v)
                else:
                    parts["outside:" + v.__module__ + "." + v.__qualname__] = "outside skeinlab"
            elif isinstance(v, types.ModuleType):
                raise StageRefused(key + " reads module " + name + "; its attributes cannot be followed")
            elif isinstance(v, (types.BuiltinFunctionType,)):
                parts["outside:" + name] = "builtin"
            else:
                text = repr(v)
                if " at 0x" in text:
                    raise StageRefused(key + " reads " + name + ", whose repr is not a value: " + text)
                parts["value:" + mod + "." + name] = text
    return sha256_of_obj(parts), sorted(parts)


def definition_sources(name):
    return source_digest(ST.target(name))


def gadget_sources():
    return source_digest([getattr(ST, n) for n in A6_GADGET_ROOTS])


def proof_evidence(ctx, method, review, bound, reviewed, reviews, extra):
    """Evidence of a kind-proof claim: (evidence, same). A bound object that differs from what the review
    read gives unknown with a stop naming it."""
    same = bound == reviewed
    differ = [x for x in sorted(bound) if bound[x] != reviewed.get(x)]
    ev = ctx.evidence({}, {}, method, "every bound object matches the reviewed SHA-256" if same else
                      "differs from the reviewed SHA-256: " + ", ".join(differ),
                      review=review, review_sha256=dict(reviews), bound=bound, reviewed=reviewed, **extra,
                      **({} if same else {"stop": "bound objects differ from what the review read: " + ", ".join(differ)}))
    return ev, same


def a6_lemma(ctx, tag, name):
    """The factorisation lemma for one target as a statement of kind "proof" (cards A06-R1, A6-R2):
    a hand proof with an independent review, not a computation. Gives yes only while the proof file
    and the definitions it is about (their exact source, source_digest, and their values on the probe,
    definitions_digest; card A6-R3) match what the reviews read; else unknown."""
    add = tagged(ctx.add, tag)
    path = os.path.join(ROOT, *A6_PROOF_FILE.split("/"))
    sha = file_sha256(path) if os.path.exists(path) else MISSING_FILE_SHA256
    dkey = "definitions:" + name + ":k<=" + str(A6_DEFINITIONS_KMAX)
    skey = "source:" + name
    src, src_parts = definition_sources(name)
    bound = {A6_PROOF_FILE: sha, dkey: definitions_digest(name), skey: src}
    reviewed = {A6_PROOF_FILE: A6_REVIEWED_PROOF_SHA256, dkey: A6_REVIEWED_DEFINITIONS[name],
                skey: A6_REVIEWED_SOURCES.get(name, "")}
    conv = PARAM_BY_NAME[name][1]
    scope = "lemma:factorisation:" + name
    ev, same = proof_evidence(ctx, "hand proof in " + A6_PROOF_FILE + " (section " + A6_LEMMA_SECTION[name] + ")",
                              A6_REVIEW + "; definitions: " + A6_DEFINITIONS_REVIEW, bound, reviewed,
                              {r: A6_REVIEW_FILES.get(r, "") for r in ("REVIEW-A6", "REVIEW-A6-R1")},
                              {"source_parts": src_parts})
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
    for k in range(1, kmax + 1):
        states = ST.pc_states(k)
        body["pieces"].append({"k": k, "states": [ST.state_text("perfect-codes", s) for s in states],
                               "pieces": [[g.n, list(g.edges)] for g in ST.pc_witnesses(k, states)]})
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
    sha = file_sha256(path) if os.path.exists(path) else MISSING_FILE_SHA256
    dkey = "definitions:perfect-code-gadgets:k<=" + str(A6_DEFINITIONS_KMAX)
    skey = "source:perfect-code-gadgets"
    src, src_parts = gadget_sources()
    bound = {A6_REALISABILITY_PROOF_FILE: sha, dkey: gadgets_digest(), skey: src}
    reviewed = {A6_REALISABILITY_PROOF_FILE: A6_REVIEWED_REALISABILITY_SHA256, dkey: A6_REVIEWED_GADGETS,
                skey: A6_REVIEWED_GADGET_SOURCES}
    ev, same = proof_evidence(ctx, "hand proof in " + A6_REALISABILITY_PROOF_FILE, A6_REALISABILITY_REVIEW, bound,
                              reviewed, {"REVIEW-A6-R1": A6_REVIEW_FILES.get("REVIEW-A6-R1", "")},
                              {"source_parts": src_parts})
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
                         **({} if ok else {"stop": "checker refused a block"})),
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
            ok, why = check_certificate(rows, cert) if rows else (True, "empty")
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
                         basis_pieces=bforms, **({} if ok else {"stop": "checker refused"})))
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
        base = {"target": name, "k": k, "field": fld, "upper_bound_claim": uclaim, "realisability_claim": rid,
                "factorisation_claims": fact_ids, "factorisation_evidence": evidence_text, "lemma_statement": lemma_sid,
                "note": CANDIDATE_NOTE, "pieces": GLUE_NOTE}
        if L is not None and L[0] == U:
            add(dict(base, type="a6-exact-rank", applies_to=sid, rank=U, lower_bound_claim=L[1]),
                "Candidate (" + CANDIDATE_NOTE + "): for k = " + str(k) + ", over " + fld + ", and for this convention "
                "and class of pieces, the connection rank of " + name + " is exactly " + str(U) + ", given the "
                "factorisation lemma (hand proof, independently reviewed in REVIEW-A6): the certified rank of a " +
                L[2] + " gives at least " + str(U) + ", and the certified rank of the state matrix gives at most " +
                str(U) + ". Finite factorisation checks at this k: " + evidence_text + ".",
                sid, "computed" if fact_ok else "estimate",
                ctx.evidence({}, {}, "the claims it rests on and the lemma it assumes", "computed", lower_source=L[2],
                             **({} if fact_ok else {"stop": "no factorisation check at this k"})),
                gives="yes" if fact_ok else "unknown", rests_on=[L[1], uclaim, rid] + fact_ids,
                assumptions=[lemma_sid])
            result[fld] = ("exact", U, U)
        else:
            lo = L[0] if L else None
            txt = ("at least " + str(lo) + " and " if lo is not None else "") + "at most " + str(U)
            add(dict(base, type="a6-rank-bounds", applies_to=sid, lower=lo, upper=U,
                     lower_bound_claim=L[1] if L else None, realised_span_full=full),
                "For k = " + str(k) + " and over " + fld + ", the connection rank of " + name + " is " + txt +
                (" (lower: " + L[2] + "; upper: the state matrix, given the factorisation lemma)" if L else
                 " (upper bound from the state matrix, given the factorisation lemma)") +
                ("; INFERENCE, not certified here: the realised a-vectors span the whole state space, so given the "
                 "lemma it equals the upper bound" if full else "") + ".",
                sid, "computed",
                ctx.evidence({}, {}, "the claims it rests on and the lemma it assumes", "computed",
                             realised_dimension=dim, states=len(states), lower_source=L[2] if L else None),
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


def store_formal(store, claim_id):
    for rec in reversed(store.records):
        if rec["id"] == claim_id:
            return rec["statement"]["formal"]
    raise KeyError(claim_id)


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
# pipeline is skeinlab/trackb.py; this stage hands it the binding helpers above (source_digest and
# proof_evidence, card A6-R3) so that its lemma statements are bound the way A6's are.

class _B1Helpers:
    ROOT = ROOT
    MISSING_FILE_SHA256 = MISSING_FILE_SHA256
    write_json = staticmethod(write_json)
    source_digest = staticmethod(lambda roots: source_digest(roots))
    proof_evidence = staticmethod(lambda *a: proof_evidence(*a))
    seconds = staticmethod(seconds)


def stage_b1(ctx):
    before = len(ctx.store.records)
    TRACKB.run_b1(ctx, _B1Helpers)
    print("B1 done: %d claims [%s]" % (len(ctx.store.records) - before, seconds(ctx.t_start)), flush=True)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
