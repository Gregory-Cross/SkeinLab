"""One command: census -> tables -> certified ranks -> claims -> REPORT.md.

    python run_all.py                    full configuration, writes results/
    python run_all.py --config small --out DIR    small configuration (used by the tests)

Deterministic: no clocks, no randomness, sorted keys, LF endings; two runs give byte-identical
files. A fresh run deletes only the files this script writes (claims.jsonl, REPORT.md,
holdout_log.jsonl, census/*.json, tables/*.json, certs/*.json) and starts a fresh store.
Exit status 1 if a coverage check, symmetry check, certificate check or checker control fails.

Census sizes (full): for each k the largest n_max whose census has at most 300 graphs. The
bound 300 comes from the run-time budget (about 10 minutes): the random control has full rank,
so its rank certificate needs an N x N integer Bareiss determinant, which costs about N^3 big
integer steps.
"""
import os
import sys
import time

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)

from skeinlab.census import GENERATOR, burnside_count, census_id, census_record, enumerate_census  # noqa: E402
from skeinlab.claims import Store, make_claim  # noqa: E402
from skeinlab.linalg import P_LARGE, certify_rank, field_name  # noqa: E402
from skeinlab.linalg_check import check_certificate  # noqa: E402
from skeinlab.params import PARALLEL_EDGE_CONVENTION, PARAMS  # noqa: E402
from skeinlab.report import build_report  # noqa: E402
from skeinlab.tables import build_table, is_symmetric  # noqa: E402
from skeinlab.util import canonical_json, code_version, file_sha256, sha256_of_obj, write_text  # noqa: E402

CONFIGS = {
    "full": {1: 5, 2: 5, 3: 4, 4: 4},
    "small": {1: 3, 2: 3, 3: 3, 4: 4},
}
FIELDS = (None, 2, P_LARGE)
CONTROL_TARGETS = (("proper-colourings-q3", 4), ("hamiltonian-cycles", 4))
CONTROL_FIELDS = (None, 2)
CHECKER = ("skeinlab.linalg_check.check_certificate (Bareiss determinant of the minor; "
           "exact recombination of every row)")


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
    for name in ("claims.jsonl", "REPORT.md", "holdout_log.jsonl"):
        path = os.path.join(out, name)
        if os.path.exists(path):
            os.remove(path)
    for sub in ("census", "tables", "certs"):
        d = os.path.join(out, sub)
        if os.path.isdir(d):
            for name in os.listdir(d):
                if name.endswith(".json"):
                    os.remove(os.path.join(d, name))


def write_json(out, rel, obj):
    path = os.path.join(out, *rel.split("/"))
    write_text(path, canonical_json(obj) + "\n")
    return file_sha256(path)


def corrupt_controls(T, cert):
    """Yield (name, corrupted certificate or None, note) for the three controls."""
    import copy
    p = cert["p"]
    r = cert["rank"]
    R, C = cert["minor_rows"], cert["minor_cols"]
    zero = "0" if p is None else 0
    n = len(T)

    # 1. inflated rank: add one more row and column to the minor; coefficients padded with 0,
    #    so only the minor check can refuse it.
    x = next((i for i in range(n) if i not in R), None)
    y = next((j for j in range(n) if j not in C), None)
    if x is None or y is None:
        yield "inflated-rank", None, "table has full rank; no larger minor exists"
    else:
        bad = copy.deepcopy(cert)
        bad["rank"] = r + 1
        bad["minor_rows"] = R + [x]
        bad["minor_cols"] = C + [y]
        bad["basis_rows"] = R + [x]
        bad["coefficients"] = [[i, cs + [zero]] for i, cs in cert["coefficients"] if i != x]
        yield "inflated-rank", bad, "rank r+1 claimed with a minor that must be singular"

    # 2. wrong coefficient: first coefficient of the first non-basis row, plus one.
    if not cert["coefficients"]:
        yield "wrong-coefficient", None, "no non-basis row"
    else:
        bad = copy.deepcopy(cert)
        cs = bad["coefficients"][0][1]
        if p is None:
            from fractions import Fraction
            cs[0] = str(Fraction(cs[0]) + 1)
        else:
            cs[0] = (cs[0] + 1) % p
        yield "wrong-coefficient", bad, "one coefficient changed by +1"

    # 3. corrupted minor index: replace minor row R[j] by a non-basis row x whose (already
    #    checked) coefficient on basis row j is 0. Then T[x] is a combination of the other
    #    minor rows, so by multilinearity the new minor has determinant 0 and must be refused.
    found = None
    if cert["minor_rows"] == cert["basis_rows"]:
        for x, cs in cert["coefficients"]:
            j = next((t for t, c in enumerate(cs) if c in ("0", 0)), None)
            if j is not None:
                found = (j, x)
                break
    if found is None:
        yield "corrupted-minor-index", None, "no non-basis row has a zero coefficient"
    else:
        pos, i = found
        bad = copy.deepcopy(cert)
        bad["minor_rows"][pos] = i
        yield "corrupted-minor-index", bad, "minor row " + str(R[pos]) + " replaced by row " + str(i)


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
    version = code_version(ROOT)
    failures = []

    def evidence(inputs, outputs, checker, result, **extra):
        ev = {"code_version": version, "command": command, "inputs": inputs, "outputs": outputs,
              "checker": checker, "checker_result": result}
        ev.update(extra)
        return ev

    censuses = {}
    for k in sorted(sizes):
        nmax = sizes[k]
        graphs = enumerate_census(k, nmax)
        rec = census_record(k, nmax, graphs)
        cid = census_id(rec)
        rel = "census/k" + str(k) + ".json"
        h = write_json(out, rel, rec)
        burn = burnside_count(k, nmax)
        ok = burn == len(graphs)
        if not ok:
            failures.append("census k=" + str(k) + " Burnside mismatch")
        formal = {"type": "census", "applies_to": cid, "k": k, "n_max": nmax, "count": len(graphs),
                  "burnside_count": burn, "generator": GENERATOR, "census_sha256": rec["sha256"]}
        text = ("The census " + cid + " lists every simple graph with " + str(k) +
                " labelled boundary vertices and at most " + str(nmax) +
                " vertices, one per isomorphism class fixing the boundary: " + str(len(graphs)) + " graphs.")
        claim = make_claim(formal, text, cid, "enumerated-with-coverage" if ok else "observation",
                           evidence({}, {rel: h}, "skeinlab.census.burnside_count (orbit count by Burnside's lemma)",
                                    ("pass: " if ok else "FAIL: ") + str(burn) + " orbits vs " + str(len(graphs)) + " graphs",
                                    coverage="every edge subset of K_n enumerated for each n"),
                           gives="yes" if ok else "no")
        censuses[k] = (graphs, cid, rel, h, store.append(claim))
        print("census k=%d n_max=%d: %d graphs" % (k, nmax, len(graphs)), flush=True)

    for name, fn, conv in PARAMS:
        for k in sorted(sizes):
            graphs, cid, crel, ch, census_claim = censuses[k]
            T = build_table(fn, graphs)
            sym = is_symmetric(T)
            if not sym:
                failures.append("table " + name + " k=" + str(k) + " not symmetric")
            trel = "tables/" + name + "-k" + str(k) + ".json"
            tsha = sha256_of_obj(T)
            th = write_json(out, trel, {"param": name, "k": k, "census": cid, "table_sha256": tsha, "table": T})
            formal = {"type": "table", "applies_to": cid, "param": name, "convention": conv,
                      "parallel_edges": PARALLEL_EDGE_CONVENTION, "k": k, "rows": len(T),
                      "table_sha256": tsha, "symmetric": sym}
            text = ("The table T[G][H] = " + name + "(glue(G, H)) over census " + cid + " (" +
                    str(len(T)) + " x " + str(len(T)) + ") has SHA-256 " + tsha + ".")
            tclaim = store.append(make_claim(
                formal, text, cid, "computed",
                evidence({crel: ch}, {trel: th},
                         "none for the values (skeinlab.params, unit-tested against literal enumeration "
                         "in tests/test_params.py); symmetry T = T^T checked here",
                         "symmetric" if sym else "NOT symmetric"),
                rests_on=[census_claim]))
            certs, results = [], []
            for p in FIELDS:
                cert = certify_rank(T, p)
                ok, why = check_certificate(T, cert)
                certs.append(cert)
                results.append((ok, why))
            krel = "certs/" + name + "-k" + str(k) + ".json"
            kh = write_json(out, krel, {"param": name, "k": k, "table_sha256": tsha, "certificates": certs})
            q_rank = None
            rank_ids = {}
            for p, cert, (ok, why) in zip(FIELDS, certs, results):
                fld = field_name(p)
                if not ok:
                    failures.append("certificate " + name + " k=" + str(k) + " " + fld + ": " + why)
                if p is None and ok:
                    q_rank = cert["rank"]
                formal = {"type": "table-rank", "applies_to": cid, "param": name, "convention": conv,
                          "k": k, "field": fld, "rank": cert["rank"], "rows": len(T),
                          "table_sha256": tsha, "bound_on_connection_rank": "lower"}
                text = ("Over " + fld + ", the " + str(len(T)) + " x " + str(len(T)) + " gluing table of " +
                        name + " on census " + cid + " has rank exactly " + str(cert["rank"]) +
                        ". Scope: this finite table only. It shows that the connection rank of " + name +
                        " with " + str(k) + " boundary vertices over " + fld + " is at least " +
                        str(cert["rank"]) + "; it does not give that rank's value.")
                rank_ids[fld] = store.append(make_claim(
                    formal, text, cid, "computed" if ok else "estimate",
                    evidence({trel: th}, {krel: kh}, CHECKER, ("pass: " if ok else "FAIL: ") + why,
                             proposer="skeinlab.linalg.certify_rank (" + cert["method"] + ")"),
                    rests_on=[tclaim]))
            if name.startswith("proper-colourings-q") and q_rank is not None:
                q = int(name[len("proper-colourings-q"):])
                expected = sum(stirling2(k, j) for j in range(1, q + 1))
                rank_claim = rank_ids["Q"]
                formal = {"type": "expected-comparison", "applies_to": cid, "param": name, "q": q, "k": k,
                          "field": "Q", "certified_rank": q_rank, "expected_value": expected,
                          "expected_source": "number of partitions of {1..k} into at most q blocks, "
                                             "sum of S(k, j) for j = 1..q (run_all.stirling2)",
                          "agrees": q_rank == expected, "role": "comparison, not evidence"}
                text = ("Comparison only: certified rank " + str(q_rank) + " over Q of the " + name +
                        " table on census " + cid + " against the expected partition count " +
                        str(expected) + (": they agree." if q_rank == expected else ": they DIFFER."))
                store.append(make_claim(formal, text, cid, "observation",
                                        evidence({krel: kh}, {}, "none (comparison)",
                                                 "agree" if q_rank == expected else "differ"),
                                        rests_on=[rank_claim]))
            if (name, k) in CONTROL_TARGETS:
                for p, cert in zip(FIELDS, certs):
                    if p not in CONTROL_FIELDS:
                        continue
                    for cname, bad, note in corrupt_controls(T, cert):
                        formal = {"type": "checker-control", "applies_to": cid, "control": cname,
                                  "param": name, "k": k, "field": field_name(p), "table_sha256": tsha,
                                  "expected": "refuse"}
                        if bad is None:
                            formal.update({"checker_result": "not run", "reason": note})
                            text = ("Control " + cname + " on the " + name + " table: not constructible (" + note + ").")
                            store.append(make_claim(formal, text, cid, "computed",
                                                    evidence({trel: th}, {}, CHECKER, "not run", stop=note),
                                                    gives="unknown"))
                            continue
                        ok, why = check_certificate(T, bad)
                        formal.update({"checker_result": "accepted" if ok else "refused", "reason": why,
                                       "corruption": note})
                        if ok:
                            failures.append("control " + cname + " " + name + " k=" + str(k) + " accepted")
                        text = ("The checker refuses a deliberately wrong certificate (" + cname + ": " + note +
                                ") for the " + name + " table on census " + cid + " over " + field_name(p) + ".")
                        store.append(make_claim(formal, text, cid, "computed",
                                                evidence({trel: th}, {}, CHECKER,
                                                         "refused: " + why if not ok else "ACCEPTED"),
                                                gives="no" if ok else "yes"))
            print("%-22s k=%d N=%-4d ranks Q/GF(2)/GF(p) = %s  [%s]" % (
                name, k, len(T), "/".join(str(c["rank"]) for c in certs), seconds(t_start)), flush=True)

    report = build_report(os.path.join(out, "claims.jsonl"), os.path.join(out, "holdout_log.jsonl"))
    write_text(os.path.join(out, "REPORT.md"), report + "\n")
    print("claims: %d; report written; elapsed %s" % (len(store.records), seconds(t_start)), flush=True)
    if failures:
        print("FAILURES:", flush=True)
        for f in failures:
            print("  " + f, flush=True)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
