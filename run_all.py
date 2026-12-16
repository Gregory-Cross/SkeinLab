"""One command: census -> tables -> certified ranks -> A2 (split, prediction, held-out looks,
algebra, refutation pairs) -> claims -> REPORT.md.

    python run_all.py                              full configuration, writes results/
    python run_all.py --config small --out DIR     small configuration (used by the tests)

Deterministic: no clocks, no randomness, sorted keys, LF endings, gzip with mtime 0; two runs
give byte-identical files. A fresh run deletes only the files this script writes
(claims.jsonl, REPORT.md, holdout_log.jsonl, and *.json / *.json.gz in census/, tables/,
certs/, a2/) and starts a fresh store and a fresh held-out look log; it says so when it
replaces a previous look log. "One look" therefore means one look per run.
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
import os
import sys
import time
from fractions import Fraction

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)

from skeinlab import algebra as A  # noqa: E402
from skeinlab import identities as I  # noqa: E402
from skeinlab import tsp as TSP  # noqa: E402
from skeinlab.census import FRESH_RULE, GENERATOR, piece_class, burnside_count, census_id, census_record, enumerate_census  # noqa: E402
from skeinlab.claims import Store, make_claim  # noqa: E402
from skeinlab.graphs import glue  # noqa: E402
from skeinlab.holdout import HeldOut  # noqa: E402
from skeinlab.linalg import P_LARGE, certify_rank, field_name  # noqa: E402
from skeinlab.linalg_check import check_certificate, det_nonzero_q  # noqa: E402
from skeinlab.params import PARALLEL_EDGE_CONVENTION, PARAMS  # noqa: E402
from skeinlab.report import build_report, rank_text  # noqa: E402
from skeinlab.tables import ValueCache, as_mgraph, build_value_table, is_symmetric, project  # noqa: E402
from skeinlab.util import canonical_json, code_version, file_sha256, sha256_of_obj, write_text  # noqa: E402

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
    for name in ("claims.jsonl", "REPORT.md", "holdout_log.jsonl"):
        path = os.path.join(out, name)
        if os.path.exists(path):
            os.remove(path)
    for sub in ("census", "tables", "certs", "a2", "a3", "a4"):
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


def main(argv):
    out = os.path.join(ROOT, "results")
    config = "full"
    args = list(argv)
    while args:
        a = args.pop(0)
        if a == "--out":
            out = os.path.abspath(args.pop(0))
        elif a == "--config":
            config = args.pop(0)
        else:
            raise SystemExit("unknown argument " + a)
    sizes = CONFIGS[config]
    command = "python run_all.py" + ("" if config == "full" else " --config " + config)
    t_start = time.perf_counter_ns()
    os.makedirs(out, exist_ok=True)
    clean(out)
    store = Store(os.path.join(out, "claims.jsonl"), fresh=True)
    log_path = os.path.join(out, "holdout_log.jsonl")
    version = code_version(ROOT)
    failures = []
    cache = ValueCache(PARAMS)
    pindex = {name: i for i, (name, _, _) in enumerate(PARAMS)}

    def evidence(inputs, outputs, checker, result, **extra):
        ev = {"code_version": version, "command": command, "inputs": inputs, "outputs": outputs,
              "checker": checker, "checker_result": result}
        ev.update(extra)
        return ev

    def add(formal, text, scope, kind, ev, gives="yes", rests_on=()):
        return store.append(make_claim(formal, text, scope, kind, ev, gives=gives, rests_on=rests_on))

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

    a3_claims = run_a3(config, store, add, evidence, log_path, failures, out, pindex, t_start)
    print("A3 done: %d claims [%s]" % (a3_claims, seconds(t_start)), flush=True)
    a4_claims = run_a4(config, add, evidence, failures, out, t_start)
    print("A4 done: %d claims [%s]" % (a4_claims, seconds(t_start)), flush=True)

    report = build_report(os.path.join(out, "claims.jsonl"), log_path)
    write_text(os.path.join(out, "REPORT.md"), report + "\n")
    print("claims: %d; report written; elapsed %s" % (len(store.records), seconds(t_start)), flush=True)
    if failures:
        print("FAILURES:", flush=True)
        for f in failures:
            print("  " + f, flush=True)
        return 1
    return 0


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


def a3_values(graphs, t):
    """Edit values (seven tuples of all parameters) and the planted column for each instance."""
    vc = ValueCache(PARAMS)
    vals, planted = [], []
    for g in graphs:
        ed = I.edits(g)
        vals.append([vc.values(x) for x in ed])
        planted.append(I.matchings_up_to(ed[5], t))
    return vals, planted


def run_a3(config, store, add, evidence, log_path, failures, out, pindex, t_start):
    before = len(store.records)
    nmax, m = A3_NMAX[config], A3_M[config]
    t = (nmax - 1) // 2
    graphs = I.instance_census(nmax)
    forms = [[g.n, [list(e) for e in g.edges]] for g in graphs]
    body = {"rule": I.INSTANCE_RULE, "n_max": nmax, "instances": forms}
    iid = "instances:n<=" + str(nmax) + ":" + sha256_of_obj(body)
    irel = "a3/instances.json"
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
    vals, planted_vals = a3_values(graphs, t)
    by_class = {c: [i for i, g in enumerate(graphs) if I.instance_class(g) == c] for c in ("edge", "non-edge")}
    print("A3 census: %d instances (edge %d, non-edge %d), edit values computed [%s]" % (
        len(graphs), len(by_class["edge"]), len(by_class["non-edge"]), seconds(t_start)), flush=True)

    ho = HeldOut.instances(nmax + 1, m, log_path, store.ids)
    frozen = []   # (frozen claim id, class, parameter index or None for planted, vector, formal, text, census claim)
    spans = {}
    table = []
    for name, _, conv in PARAMS:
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
    hrel = "a3/heldout.json"
    hh = write_json(out, hrel, {"split": ho.split_id, "rule": I.HELDOUT_RULE, "n": nmax + 1,
                                "instances": [[g.n, [list(e) for e in g.edges]] for g in new]})
    hvals, hplanted = a3_values(new, t)
    hclass = {c: [i for i, g in enumerate(new) if I.instance_class(g) == c] for c in ("edge", "non-edge")}
    print("A3 look: %d held-out instances (edge %d, non-edge %d) evaluated [%s]" % (
        len(new), len(hclass["edge"]), len(hclass["non-edge"]), seconds(t_start)), flush=True)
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
    for name, cls, cmap, label in LITERATURE:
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
    write_json(out, "a3/identities.json", {"census": iid, "heldout": ho.split_id, "identities": table})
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


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
