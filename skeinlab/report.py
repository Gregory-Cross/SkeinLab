"""REPORT.md, generated only from the claim store (and the held-out look log).

Statements are outcome-free (review I4): a claim states a positive proposition, its outcome is
only in `gives` (read through the status reader), and measured counts are in `evidence`.

Before rendering anything, every claim passes check_scope, which refuses (ScopeRefused):
- a statement type with no renderer here;
- a statement whose formal "applies_to" differs from the claim's scope;
- a table-rank statement that does not mark itself as a lower bound on the connection rank,
  or any formal field that states a connection rank;
- readable text with a number within OVERCLAIM_WINDOW words after "connection rank" or
  "connection matrix" that is not preceded there by "at least" (rank texts come from
  rank_text, one template);
- (StoredAnswerRefused) presented_as other than "candidate" or "finding"; a "finding"
  without integer basis_size and discovery_size, or not a prediction summary; a finding whose
  basis has at least as many pieces as the census it was fitted on. That threshold
  (basis >= discovery) is a choice made for this prototype, not a derived bound: it refuses
  the plainest case of a summary that stores the answers (PLAN.md section 5, DESIGN.md 20.14).
A refusal stops the whole report: no partial report is written.
"""
import re

from .claims import load
from .holdout import read_log
from .status import StatusReader
from .util import file_sha256

RENDERED_TYPES = ("census", "census-subset", "table", "table-rank", "expected-comparison", "checker-control",
                  "split", "gluing-prediction", "discovery-reaches-rank", "fresh-prediction",
                  "algebra-closure", "algebra-commutative", "algebra-associative", "refutation-pair",
                  "refutation-pair-exists")
PRESENTED = ("candidate", "finding")
OVERCLAIM_WINDOW = 8
_PHRASE = re.compile(r"connection (rank|matrix)", re.I)
_NUMBER = re.compile(r"(?<![\w.])[0-9]+(?![\w])")


class ScopeRefused(ValueError):
    pass


class StoredAnswerRefused(ScopeRefused):
    pass


def rank_text(field, rows, param, scope, rank, k, what="gluing table"):
    """The one template for every rank statement (review N3)."""
    return ("Over " + field + ", the " + str(rows) + " x " + str(rows) + " " + what + " of " + param + " on " +
            scope + " has rank exactly " + str(rank) + ". Scope: this finite table only. It is a submatrix of "
            "the connection matrix, so the lower bound it gives is: connection rank at least " + str(rank) +
            ", for k = " + str(k) + " boundary vertices over " + field + ". It does not give that rank's value.")


def overclaims(text):
    """True if a number follows "connection rank/matrix" within the window without "at least"."""
    for m in _PHRASE.finditer(text):
        window = " ".join(text[m.end():].split()[:OVERCLAIM_WINDOW])
        for num in _NUMBER.finditer(window):
            if "at least" not in window[:num.start()].lower():
                return True
    return False


def stores_answers(formal):
    b, d = formal.get("basis_size"), formal.get("discovery_size")
    return type(b) is int and type(d) is int and b >= d


def check_scope(rec):
    formal = rec["statement"]["formal"]
    kind = formal.get("type")
    if kind not in RENDERED_TYPES:
        raise ScopeRefused(rec["id"] + ": no renderer for statement type " + repr(kind))
    if "presented_as" in formal:
        pa = formal["presented_as"]
        if pa not in PRESENTED:
            raise StoredAnswerRefused(rec["id"] + ": presented_as must be one of " + repr(PRESENTED))
        if pa == "finding":
            if kind not in ("gluing-prediction", "fresh-prediction"):
                raise StoredAnswerRefused(rec["id"] + ": only a prediction summary can be presented as a finding")
            if type(formal.get("basis_size")) is not int or type(formal.get("discovery_size")) is not int:
                raise StoredAnswerRefused(rec["id"] + ": a finding must state integer basis and discovery sizes")
            if stores_answers(formal):
                raise StoredAnswerRefused(rec["id"] + ": the summary's basis is the whole census it was fitted "
                                          "on; it stores the answers and is not a finding")
    if formal.get("applies_to") != rec["scope"]:
        raise ScopeRefused(rec["id"] + ": statement applies to " + repr(formal.get("applies_to"))
                           + " but its scope is " + repr(rec["scope"]))
    for key in formal:
        if "connection_rank" in key and key != "bound_on_connection_rank":
            raise ScopeRefused(rec["id"] + ": formal field " + key + " states a connection rank")
    if kind == "table-rank" and formal.get("bound_on_connection_rank") != "lower":
        raise ScopeRefused(rec["id"] + ": a finite table gives only a lower bound on the connection rank")
    if overclaims(rec["statement"]["text"]):
        raise ScopeRefused(rec["id"] + ": text states a connection rank as a value")


def _short(h):
    return h.split(":")[-1][:16]


def build_report(claims_path, holdout_log_path):
    records = load(claims_path)
    for rec in records:
        check_scope(rec)
    reader = StatusReader(records)
    store_hash = file_sha256(claims_path)
    versions = sorted({r["evidence"]["code_version"] for r in records})

    def status(rec):
        return reader.read_statement(rec["statement_id"]).value

    by_type = {}
    for rec in records:
        by_type.setdefault(rec["statement"]["formal"]["type"], []).append(rec)

    out = []
    w = out.append
    w("# SkeinLab report")
    w("")
    w("Generated by `python run_all.py` from `results/claims.jsonl` only. Do not edit by hand.")
    w("")
    w("- Claim store: " + str(len(records)) + " claims, SHA-256 `" + store_hash + "`")
    w("- Code version(s): " + ", ".join("`" + v + "`" for v in versions))
    w("- Every rank below is the exact rank of one finite gluing table, certified by a nonzero "
      "minor and an exact recombination of every row, both re-checked by `skeinlab/linalg_check.py`. "
      "A finite table is a submatrix of the parameter's infinite connection matrix, so each rank is "
      "a lower bound on the connection rank, never its value.")
    w("- Each claim states a positive proposition; its outcome is its status reading (yes, no, unknown, "
      "conflict), and measured counts are its evidence.")
    w("")

    counts = {}
    problems = []
    seen_sids = set()
    for rec in records:
        if rec["statement_id"] in seen_sids:
            continue
        seen_sids.add(rec["statement_id"])
        rd = reader.read_statement(rec["statement_id"])
        counts[rd.value] = counts.get(rd.value, 0) + 1
        if rd.value != "yes":
            problems.append((rec, rd))
    w("## Status readings")
    w("")
    w("Read now from the store (PLAN.md section 5), " + str(len(records)) + " claims on " + str(len(seen_sids)) +
      " statements: " + ", ".join(v + " " + str(counts[v]) for v in sorted(counts)) +
      ". Statements that do not read yes (first claim id shown):")
    for rec, rd in problems:
        f = rec["statement"]["formal"]
        w("- `" + rec["id"][:16] + "` " + f["type"] + (" " + f["param"] if "param" in f else "") +
          (" k=" + str(f["k"]) if "k" in f else "") + ": " + rd.value +
          ("; missing " + ", ".join(rd.missing) if rd.missing else "") +
          ("; conflicts " + ", ".join(rd.conflicts) if rd.conflicts else ""))
    w("")

    w("## Census")
    w("")
    w("| k | n_max | graphs | Burnside count | reads | census sha256 (first 16) |")
    w("|---|---|---|---|---|---|")
    census_n = {}
    for rec in by_type.get("census", []):
        f = rec["statement"]["formal"]
        census_n[f["k"]] = f["count"]
        w("| " + " | ".join([str(f["k"]), str(f["n_max"]), str(f["count"]), str(rec["evidence"]["burnside_count"]),
                             status(rec), "`" + _short(rec["scope"]) + "`"]) + " |")
    if by_type.get("census"):
        w("")
        w("Generator: " + by_type["census"][0]["statement"]["formal"]["generator"] + ".")
    w("")

    tables = by_type.get("table", [])
    if tables:
        w("## Tables")
        w("")
        bad = [r for r in tables if status(r) != "yes"]
        w(str(len(tables)) + " tables, every entry computed from both sides. Statement: the table has the "
          "recorded SHA-256 and is symmetric. Reads yes: " + str(len(tables) - len(bad)) + " of " +
          str(len(tables)) + ".")
        for r in bad:
            f = r["statement"]["formal"]
            w("- reads " + status(r) + ": " + f["param"] + " at k = " + str(f["k"]))
        w("")
        w("Multigraph conventions (also on every claim):")
        w("")
        seen = []
        for r in tables:
            f = r["statement"]["formal"]
            if f["param"] not in seen:
                seen.append(f["param"])
                w("- `" + f["param"] + "`: " + f["convention"])
        w("")

    ranks = [r for r in by_type.get("table-rank", []) if r["statement"]["formal"].get("block") != "discovery"]
    if ranks:
        params, ks, fields = [], [], []
        cell = {}
        for rec in ranks:
            f = rec["statement"]["formal"]
            for lst, v in ((params, f["param"]), (ks, f["k"]), (fields, f["field"])):
                if v not in lst:
                    lst.append(v)
            cell[(f["param"], f["k"], f["field"])] = str(f["rank"]) + ("" if status(rec) == "yes" else "?")
        ks.sort()
        w("## Certified table ranks")
        w("")
        w("Entry = exact rank of the N x N table (lower bound on the connection rank). "
          "A `?` marks a rank whose claim does not read yes (for example, the checker refused its certificate).")
        for fld in fields:
            w("")
            w("### Over " + fld)
            w("")
            w("| parameter | " + " | ".join("k = " + str(k) + " (N = " + str(census_n.get(k, "?")) + ")" for k in ks) + " |")
            w("|---|" + "---|" * len(ks))
            for prm in params:
                w("| " + prm + " | " + " | ".join(cell.get((prm, k, fld), "-") for k in ks) + " |")
        w("")
        for rec in by_type.get("census-subset", []):
            f = rec["statement"]["formal"]
            w("At k = " + str(f["k"]) + " the random control's table is on " + f["rule"] + " (" +
              str(f["count"]) + " graphs, scope `" + _short(rec["scope"]) + "`).")
        w("")

    comps = by_type.get("expected-comparison", [])
    if comps:
        w("## A1 finish check: q-colourings against partition counts")
        w("")
        w("Statement: the certified rank over Q equals the number of partitions of {1..k} into at most q "
          "blocks (sum of S(k, j), j = 1..q). A comparison, not evidence: the rank stands on its certificate.")
        w("")
        w("| q | k | certified rank over Q | expected | reads |")
        w("|---|---|---|---|---|")
        for rec in comps:
            f = rec["statement"]["formal"]
            w("| " + " | ".join([str(f["q"]), str(f["k"]), str(rec["evidence"].get("certified_rank")),
                                 str(f["expected_value"]), status(rec)]) + " |")
        w("")

    ctrls = by_type.get("checker-control", [])
    if ctrls:
        w("## Checker controls")
        w("")
        w("Statement: the checker refuses this deliberately wrong certificate (or, for perturbed-table, the "
          "original certificate against a table with one entry changed). Reads yes when it refuses.")
        w("")
        w("| control | table | field | reason | reads |")
        w("|---|---|---|---|---|")
        for rec in ctrls:
            f = rec["statement"]["formal"]
            w("| " + " | ".join([f["control"], f["param"] + ", k = " + str(f["k"]), f["field"],
                                 str(rec["evidence"].get("reason")), status(rec)]) + " |")
        w("")

    splits = by_type.get("split", [])
    if splits:
        w("## A2: discovery / held-out split of each census")
        w("")
        w("Rule: " + splits[0]["statement"]["formal"]["rule"] + ".")
        w("")
        w("| k | scope | discovery | held out |")
        w("|---|---|---|---|")
        for rec in splits:
            f = rec["statement"]["formal"]
            w("| " + " | ".join([str(f["k"]), "`" + rec["scope"].split(":")[0] + ":" + _short(rec["scope"]) + "`",
                                 str(f["discovery"]), str(f["held_out"])]) + " |")
        w("")

    # the frozen (pre-look) pieces carry no counts; the table shows the post-look pieces
    fresh = [r for r in by_type.get("fresh-prediction", []) if r["kind"] != "conjecture"]
    if fresh:
        w("## A2: genuine held-out prediction on new pieces")
        w("")
        w("The prediction f(glue(G, H)) = v(G) M^-1 v(H)^t, with the basis R and M fitted on the discovery "
          "census, was frozen in the store before the look. The new pieces have one more vertex than any "
          "census piece; they are generated inside the look and no value on them exists before it. ND = new x "
          "(discovery minus basis) pairs, NN = new x new pairs. A new piece's coordinates come from its values "
          "on the basis pieces only. Statement: the frozen prediction holds on all these pairs.")
        w("")
        w("| parameter | k | basis / discovery | new pieces | ND pairs | ND failures | NN pairs | NN failures | unproved | reads | stores the answers |")
        w("|---|---|---|---|---|---|---|---|---|---|---|")
        for rec in fresh:
            f, e = rec["statement"]["formal"], rec["evidence"]
            w("| " + " | ".join([f["param"], str(f["k"]), str(f["basis_size"]) + " / " + str(f["discovery_size"]),
                                 str(e.get("new_pieces")), str(e.get("pairs_ND")), str(e.get("failures_ND")),
                                 str(e.get("pairs_NN")), str(e.get("failures_NN")),
                                 str(e.get("unproved_ND", 0) + e.get("unproved_NN", 0)), status(rec),
                                 "yes" if stores_answers(f) else "no"]) + " |")
        w("")

    reach = by_type.get("discovery-reaches-rank", [])
    if reach:
        w("## A2: the discovery block reaches the full-table rank")
        w("")
        w("Statement: the frozen prediction holds on every held-out pair of the census split. As the A2 "
          "review showed, this holds exactly when the discovery block's rank equals the full table's rank, and "
          "both ranks were certified before the look: this is a consistency check, not out-of-sample evidence. "
          "HH = held-out x held-out pairs; HD = held-out x non-basis discovery pairs.")
        w("")
        w("| parameter | k | basis / discovery | HH pairs | HH failures | HD pairs | HD failures | unproved | reads |")
        w("|---|---|---|---|---|---|---|---|---|")
        for rec in reach:
            f, e = rec["statement"]["formal"], rec["evidence"]
            w("| " + " | ".join([f["param"], str(f["k"]), str(f["basis_size"]) + " / " + str(f["discovery_size"]),
                                 str(e.get("pairs_HH")), str(e.get("failures_HH")), str(e.get("pairs_HD_nontrivial")),
                                 str(e.get("failures_HD")), str(e.get("unproved_HH", 0) + e.get("unproved_HD", 0)),
                                 status(rec)]) + " |")
        w("")

    alg = {}
    for t in ("algebra-closure", "algebra-commutative", "algebra-associative"):
        for rec in by_type.get(t, []):
            f = rec["statement"]["formal"]
            alg.setdefault((f["param"], f["k"]), {})[t] = rec
    if alg:
        w("## A2: the gluing algebra on the basis")
        w("")
        w("Products are gluings that keep the boundary. Closure: every basis product's row is an exact "
          "combination of the basis rows on all discovery columns (no: the basis is not closed on this census, a "
          "finding about the census, not an error). Commutativity is a sanity check of parameter invariance (it "
          "holds by construction for invariant parameters); associativity is a consistency check on the census. "
          "Neither is a finding. Scope: the discovery census.")
        w("")
        w("| parameter | k | basis | closure | commutative (sanity) | associative (consistency) |")
        w("|---|---|---|---|---|---|")

        def cellv(rec):
            v = status(rec)
            if v == "unknown" and rec["evidence"].get("stop"):
                return "unknown (" + str(rec["evidence"]["stop"]) + ")"
            return v

        for (prm, k), d in alg.items():
            w("| " + " | ".join([prm, str(k), str(d["algebra-closure"]["statement"]["formal"]["basis_size"]),
                                 cellv(d["algebra-closure"]), cellv(d["algebra-commutative"]),
                                 cellv(d["algebra-associative"])]) + " |")
        w("")

    refs = by_type.get("refutation-pair", []) + by_type.get("refutation-pair-exists", [])
    if refs:
        w("## A2: storing only the count is not enough (refutation pairs)")
        w("")
        w("Statement: pieces G1, G2 (census indices) have f(G1) = f(G2), the piece itself as a graph, and differ "
          "when glued to H. Where the search (every pair of census pieces with equal value) finds none, the statement "
          "\"the census contains such a pair\" reads no: within this census the value determines the gluing row. A "
          "larger census may still contain one.")
        w("")
        w("| parameter | k | G1 | G2 | f(G1) = f(G2) | H | f(G1 H) | f(G2 H) | reads |")
        w("|---|---|---|---|---|---|---|---|---|")
        for rec in sorted(refs, key=lambda r: (r["statement"]["formal"]["k"], r["statement"]["formal"]["param"])):
            f, e = rec["statement"]["formal"], rec["evidence"]
            if f["type"] == "refutation-pair-exists":
                w("| " + f["param"] + " | " + str(f["k"]) + " | none found | | | | | | " + status(rec) + " |")
                continue
            w("| " + " | ".join([f["param"], str(f["k"]), str(f["G1"]), str(f["G2"]), str(e.get("f_G1")), str(f["H"]),
                                 str(e.get("glued_G1")), str(e.get("glued_G2")), status(rec)]) + " |")
        w("")

    w("## Held-out look log")
    w("")
    w("One look means one look per run of `run_all.py`: each run starts a fresh store and a fresh look log, and "
      "because a rerun is deterministic it repeats the same look on the same frozen queries.")
    w("")
    log = read_log(holdout_log_path)
    if not log:
        w("No held-out set has been created.")
    else:
        for e in log:
            w("- " + str(e.get("seq")) + ": " + e["event"] + " `" + e["split"] + "`" +
              (" (" + str(e["size"]) + " items" + (", items SHA-256 `" + e["items_sha256"][:16] + "`" if "items_sha256" in e else "") + ")"
               if "size" in e else "") +
              ("; frozen queries (claim ids, first 12 hex): " + ", ".join(q[:12] for q in e["queries"])
               if e.get("queries") else ""))
    w("")
    return "\n".join(out)
