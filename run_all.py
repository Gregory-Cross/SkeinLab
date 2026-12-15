"""One command: census -> tables -> certified ranks -> A2 (split, prediction, held-out look,
algebra, refutation pairs) -> claims -> REPORT.md.

    python run_all.py                              full configuration, writes results/
    python run_all.py --config small --out DIR     small configuration (used by the tests)

Deterministic: no clocks, no randomness, sorted keys, LF endings, gzip with mtime 0; two runs
give byte-identical files. A fresh run deletes only the files this script writes
(claims.jsonl, REPORT.md, holdout_log.jsonl, and *.json / *.json.gz in census/, tables/,
certs/, a2/) and starts a fresh store and a fresh held-out log.
Exit status 1 if a coverage, symmetry, certificate or checker-control check fails.

Census sizes (full, card A02): every simple boundaried graph with n <= 5 vertices for k = 1..4
(N = 119, 290, 648, 1088). The random control, whose table has full rank, runs on the first
RANDOM_CAP = 300 graphs in census order when N > 300; its claims name that subset as scope.
"""
import gzip
import os
import sys
import time

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)

from skeinlab import algebra as A  # noqa: E402
from skeinlab.census import GENERATOR, burnside_count, census_id, census_record, enumerate_census  # noqa: E402
from skeinlab.claims import Store, make_claim  # noqa: E402
from skeinlab.graphs import glue  # noqa: E402
from skeinlab.holdout import HeldOut  # noqa: E402
from skeinlab.linalg import P_LARGE, certify_rank, field_name  # noqa: E402
from skeinlab.linalg_check import check_certificate, det_nonzero_q  # noqa: E402
from skeinlab.params import PARALLEL_EDGE_CONVENTION, PARAMS  # noqa: E402
from skeinlab.report import build_report  # noqa: E402
from skeinlab.tables import ValueCache, as_mgraph, build_value_table, is_symmetric, project  # noqa: E402
from skeinlab.util import canonical_json, code_version, file_sha256, sha256_of_obj, write_text  # noqa: E402

CONFIGS = {
    "full": {1: 5, 2: 5, 3: 5, 4: 5},
    "small": {1: 3, 2: 3, 3: 3, 4: 4},
}
RANDOM_CAP = 300
RANDOM = "random-control"
FIELDS = (None, 2, P_LARGE)
CONTROL_TARGETS = (("proper-colourings-q3", 4), ("hamiltonian-cycles", 4))
CONTROL_FIELDS = (None, 2)
CHECKER = ("skeinlab.linalg_check.check_certificate (Bareiss determinant of the minor, over Q "
           "mod 2^31-1 with exact integer fallback; exact recombination of every row)")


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
    for sub in ("census", "tables", "certs", "a2"):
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
             "burnside_count": burn, "generator": GENERATOR, "census_sha256": rec["sha256"]},
            "The census " + cid + " lists every simple graph with " + str(k) + " labelled boundary vertices and "
            "at most " + str(nmax) + " vertices, one per isomorphism class fixing the boundary: " + str(N) + " graphs.",
            cid, "enumerated-with-coverage" if ok else "observation",
            evidence({}, {crel: ch}, "skeinlab.census.burnside_count (orbit count by Burnside's lemma)",
                     ("pass: " if ok else "FAIL: ") + str(burn) + " orbits vs " + str(N) + " graphs",
                     coverage="every edge subset of K_n enumerated for each n"),
            gives="yes" if ok else "no")
        # random-control subset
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
                 "parallel_edges": PARALLEL_EDGE_CONVENTION, "k": k, "rows": len(T),
                 "table_sha256": tsha, "symmetric": sym},
                "The table T[G][H] = " + name + "(glue(G, H)) over " + scope + " (" + str(len(T)) + " x " +
                str(len(T)) + ") has SHA-256 " + tsha + ".",
                scope, "computed",
                evidence({crel: ch}, {trel: th},
                         "none for the values (skeinlab.params, unit-tested against literal enumeration "
                         "in tests/test_params.py); symmetry T = T^T checked here, every entry computed",
                         "symmetric" if sym else "NOT symmetric"),
                rests_on=[scope_claim])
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
                rank_ids[fld] = add(
                    {"type": "table-rank", "applies_to": scope, "param": name, "convention": conv,
                     "k": k, "field": fld, "rank": cert["rank"], "rows": len(T),
                     "table_sha256": tsha, "bound_on_connection_rank": "lower"},
                    "Over " + fld + ", the " + str(len(T)) + " x " + str(len(T)) + " gluing table of " + name +
                    " on " + scope + " has rank exactly " + str(cert["rank"]) + ". Scope: this finite table only. "
                    "It shows that the connection rank of " + name + " with " + str(k) + " boundary vertices over " +
                    fld + " is at least " + str(cert["rank"]) + "; it does not give that rank's value.",
                    scope, "computed" if ok else "estimate",
                    evidence({trel: th}, {krel: kh}, CHECKER, ("pass: " if ok else "FAIL: ") + why,
                             proposer="skeinlab.linalg.certify_rank (" + cert["method"] + ")"),
                    rests_on=[tclaim])
            if name.startswith("proper-colourings-q") and q_rank is not None:
                q = int(name[len("proper-colourings-q"):])
                expected = sum(stirling2(k, j) for j in range(1, q + 1))
                add({"type": "expected-comparison", "applies_to": cid, "param": name, "q": q, "k": k,
                     "field": "Q", "certified_rank": q_rank, "expected_value": expected,
                     "expected_source": "number of partitions of {1..k} into at most q blocks, "
                                        "sum of S(k, j) for j = 1..q (run_all.stirling2)",
                     "agrees": q_rank == expected, "role": "comparison, not evidence"},
                    "Comparison only: certified rank " + str(q_rank) + " over Q of the " + name + " table on census " +
                    cid + " against the expected partition count " + str(expected) +
                    (": they agree." if q_rank == expected else ": they DIFFER."),
                    cid, "observation",
                    evidence({krel: kh}, {}, "none (comparison)", "agree" if q_rank == expected else "differ"),
                    rests_on=[rank_ids["Q"]])
            if (name, k) in CONTROL_TARGETS:
                for p, cert in zip(FIELDS, certs):
                    if p not in CONTROL_FIELDS:
                        continue
                    for cname, bad, note in corrupt_controls(T, cert):
                        formal = {"type": "checker-control", "applies_to": scope, "control": cname,
                                  "param": name, "k": k, "field": field_name(p), "table_sha256": tsha,
                                  "expected": "refuse"}
                        if bad is None:
                            formal.update({"checker_result": "not run", "reason": note})
                            add(formal, "Control " + cname + " on the " + name + " table: not constructible (" + note + ").",
                                scope, "computed", evidence({trel: th}, {}, CHECKER, "not run", stop=note), gives="unknown")
                            continue
                        ok, why = check_certificate(T, bad)
                        formal.update({"checker_result": "accepted" if ok else "refused", "reason": why,
                                       "corruption": note})
                        if ok:
                            failures.append("control " + cname + " " + name + " k=" + str(k) + " accepted")
                        add(formal, "The checker refuses a deliberately wrong certificate (" + cname + ": " + note +
                            ") for the " + name + " table on " + scope + " over " + field_name(p) + ".",
                            scope, "computed",
                            evidence({trel: th}, {}, CHECKER, "refused: " + why if not ok else "ACCEPTED"),
                            gives="no" if ok else "yes")
            info[name] = (scope, tsha, trel, th, rank_ids["Q"])
            print("  %-22s N=%-4d ranks Q/GF(2)/GF(p) = %s  [%s]" % (
                name, len(T), "/".join(str(c["rank"]) for c in certs), seconds(t_start)), flush=True)

        # ---------------- A2: split, basis, frozen prediction ----------------
        a2_claims = run_a2(k, graphs, vt, info, cache, pindex, nr, rid, cid, crel, ch, store, add, evidence,
                           log_path, failures, out)
        print("  A2 done: %d claims [%s]" % (a2_claims, seconds(t_start)), flush=True)
        del vt

    report = build_report(os.path.join(out, "claims.jsonl"), log_path)
    write_text(os.path.join(out, "REPORT.md"), report + "\n")
    print("claims: %d; report written; elapsed %s" % (len(store.records), seconds(t_start)), flush=True)
    if failures:
        print("FAILURES:", flush=True)
        for f in failures:
            print("  " + f, flush=True)
        return 1
    return 0


def run_a2(k, graphs, vt, info, cache, pindex, nr, rid, cid, crel, ch, store, add, evidence, log_path, failures, out):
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

    # basis and conjecture per parameter, discovery block only
    frozen = {}
    for name, _, conv in PARAMS:
        scope, tsha, trel, th, _ = info[name]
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
        drank = add(
            {"type": "table-rank", "applies_to": disc_id, "param": name, "convention": conv, "k": k, "field": "Q",
             "rank": cert["rank"], "rows": len(disc), "table_sha256": sha256_of_obj(D),
             "bound_on_connection_rank": "lower", "block": "discovery"},
            "Over Q, the discovery block (" + str(len(disc)) + " x " + str(len(disc)) + ") of the " + name +
            " table has rank exactly " + str(cert["rank"]) + ". Scope: this finite block only; the connection rank "
            "is at least " + str(cert["rank"]) + ".",
            disc_id, "computed" if ok else "estimate",
            evidence({trel: th}, {brel: bh}, CHECKER, ("pass: " if ok else "FAIL: ") + why),
            rests_on=[split_claim])
        stores = len(R) >= len(disc)
        conj = add(
            {"type": "gluing-prediction", "applies_to": disc_id, "param": name, "k": k,
             "basis": R, "basis_size": len(R), "discovery_size": len(disc), "M_sha256": sha256_of_obj(M),
             "M_nonsingular": m_how, "stores_answers": stores, "presented_as": "candidate",
             "rule": "f(glue(G, H)) = v(G) M^-1 v(H)^t, v(X) = (f(glue(X, B)))_{B in basis}, M = basis x basis table"},
            "Conjecture for " + name + " at k = " + str(k) + ": with the " + str(len(R)) + " basis pieces chosen on the "
            "discovery census " + disc_id + ", every gluing value is phi(G)^t M phi(H), phi(X) = v(X) M^-1 from X's values "
            "against the basis pieces. Holds on the discovery census by its rank certificate; frozen before the held-out look." +
            (" This summary stores the answers (basis = every discovery piece)." if stores else ""),
            disc_id, "conjecture", evidence({trel: th}, {brel: bh}, CHECKER, "discovery block certified"),
            rests_on=[drank])
        frozen[name] = (conj, R, disc, scope)

    # one held-out look per k: the held-out pieces of every scope, all queries frozen above
    held_items = []
    for scope, (gl, disc, held, disc_id, _) in sorted(pieces.items()):
        held_items += [[scope, i, gl[i].n, [list(e) for e in gl[i].edges]] for i in held]
    ho = HeldOut(held_items, log_path, store.ids)
    items = ho.look([frozen[name][0] for name, _, _ in PARAMS])
    for name, _, _ in PARAMS:
        conj, R, disc, scope = frozen[name]
        held = [x[1] for x in items if x[0] == scope]
        p_i = pindex[name]
        T = _Rows(vt, p_i)
        res = A.prediction_check(T, R, held, disc)
        fails = res["failures_HH"] + res["failures_HD"]
        unproved = res["unproved_HH"] + res["unproved_HD"]
        gives = "no" if fails else ("unknown" if unproved else "yes")
        extra = {"stop": "agreement mod p only on " + str(unproved) + " pairs"} if gives == "unknown" else {}
        add(dict({"type": "heldout-check", "applies_to": scope, "param": name, "k": k, "conjecture": conj,
                  "split": ho.split_id, "basis_size": len(R), "discovery_size": len(disc),
                  "stores_answers": len(R) >= len(disc)}, **res),
            "Held-out check of the frozen " + name + " prediction at k = " + str(k) + ": " + str(res["pairs_HH"]) +
            " held-out x held-out pairs (" + str(res["failures_HH"]) + " failures), " + str(res["pairs_HD_nontrivial"]) +
            " non-trivial held-out x discovery pairs (" + str(res["failures_HD"]) + " failures), " +
            str(res["pairs_HD_trivial"]) + " trivial pairs not counted. Scope: this census only.",
            scope, "computed", evidence({}, {}, "exact integer comparison (skeinlab.algebra.prediction_check)",
                                        res["method"], **extra),
            gives=gives, rests_on=[conj])

    # algebra and refutation pairs, structured parameters only, discovery data only
    for name, _, _ in PARAMS:
        if name == RANDOM:
            continue
        conj, R, disc, scope = frozen[name]
        p_i = pindex[name]
        T = _Rows(vt, p_i)
        base = {"applies_to": pieces[scope][3], "param": name, "k": k, "basis_size": len(R)}
        if len(R) > A.ALGEBRA_R_MAX or not R:
            stop = ("budget: basis size " + str(len(R)) + " > " + str(A.ALGEBRA_R_MAX)) if R else "empty basis"
            for prop in ("closure", "commutative", "associative"):
                add(dict(base, type="algebra-" + prop, holds=None),
                    "Algebra " + prop + " for " + name + " at k = " + str(k) + ": not computed (" + stop + ").",
                    base["applies_to"], "computed", evidence({}, {}, "none", "not run", stop=stop), gives="unknown",
                    rests_on=[conj])
            continue
        basis = [graphs[b] for b in R]
        d, Nc, closure_fail = A.structure_constants(cache, p_i, basis, R, T, disc, [graphs[x] for x in disc])
        comm = A.commutative(Nc)
        assoc, wit = A.associative(Nc)
        arel = "a2/algebra-" + name + "-k" + str(k) + ".json.gz"
        ah = write_json(out, arel, {"param": name, "k": k, "basis": R, "denominator": d, "N": Nc,
                                    "closure_failures": closure_fail})
        ev = evidence({}, {arel: ah}, "exact integer recombination on every discovery column; exact tensor identities",
                      "computed")
        cid_ = add(dict(base, type="algebra-closure", holds=not closure_fail, failures=len(closure_fail),
                        products=len(R) ** 2, columns=len(disc)),
                   "Closure for " + name + " at k = " + str(k) + ": the rows of all " + str(len(R) ** 2) +
                   " basis products G_i.G_j " + ("are" if not closure_fail else "are NOT all") +
                   " combinations of the basis rows on the " + str(len(disc)) + " discovery columns (" +
                   str(len(closure_fail)) + " failures). Scope: the discovery census.",
                   base["applies_to"], "computed", ev, gives="no" if closure_fail else "yes", rests_on=[conj])
        if closure_fail:
            stop = "closure refuted on this census: the constants do not define a product on the basis"
            for prop in ("commutative", "associative"):
                add(dict(base, type="algebra-" + prop, holds=None),
                    "Algebra " + prop + " for " + name + " at k = " + str(k) + ": not meaningful (" + stop + ").",
                    base["applies_to"], "computed", dict(ev, stop=stop), gives="unknown", rests_on=[cid_])
            continue
        add(dict(base, type="algebra-commutative", holds=comm, denominator=d),
            "Structure constants of " + name + " at k = " + str(k) + (" are" if comm else " are NOT") +
            " commutative on the basis. Scope: the discovery census.",
            base["applies_to"], "computed", ev, gives="yes" if comm else "no", rests_on=[cid_])
        add(dict(base, type="algebra-associative", holds=assoc, witness=wit),
            "Structure constants of " + name + " at k = " + str(k) + (" are" if assoc else " are NOT") +
            " associative on the basis (all r^3 triples). Scope: the discovery census.",
            base["applies_to"], "computed", ev, gives="yes" if assoc else "no", rests_on=[cid_])

    for name, fn, _ in PARAMS:
        if name == RANDOM:
            continue
        p_i = pindex[name]
        T = _Rows(vt, p_i)
        wit = A.refutation_pair(cache, p_i, graphs, T)
        base = {"type": "refutation-pair", "applies_to": cid, "param": name, "k": k}
        if wit is None:
            add(dict(base, found=False),
                "No refutation pair for " + name + " at k = " + str(k) + " within census " + cid + ": unknown at this census.",
                cid, "computed", evidence({crel: ch}, {}, "none", "not found", stop="no witness within the census"),
                gives="unknown")
            continue
        g1, g2, h, val = wit
        # independent recomputation: the parameter function on the actual graphs, no cache or canon
        f1, f2 = fn(as_mgraph(graphs[g1])), fn(as_mgraph(graphs[g2]))
        t1, t2 = fn(glue(graphs[g1], graphs[h])), fn(glue(graphs[g2], graphs[h]))
        good = f1 == f2 == val and t1 == T[g1][h] and t2 == T[g2][h] and t1 != t2
        if not good:
            failures.append("refutation pair recheck " + name + " k=" + str(k))
        add(dict(base, found=True, G1=g1, G2=g2, H=h, f_G1=f1, f_G2=f2, glued_G1=t1, glued_G2=t2,
                 G1_form=[graphs[g1].n, [list(e) for e in graphs[g1].edges]],
                 G2_form=[graphs[g2].n, [list(e) for e in graphs[g2].edges]],
                 H_form=[graphs[h].n, [list(e) for e in graphs[h].edges]]),
            "Storing only the count is not enough for " + name + " at k = " + str(k) + ": pieces " + str(g1) + " and " +
            str(g2) + " of census " + cid + " both have value " + str(f1) + ", but glued to piece " + str(h) +
            " they give " + str(t1) + " and " + str(t2) + ".",
            cid, "computed",
            evidence({crel: ch}, {}, "recomputed by the parameter function directly on the three graphs and two gluings "
                     "(no value cache, no canonical form)", "pass" if good else "FAIL"),
            gives="yes" if good else "no")
    return len(store.records) - before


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
