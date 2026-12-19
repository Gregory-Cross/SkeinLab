"""REPORT.md, generated only from the claim store (and the held-out look log).

Statements are outcome-free (review I4): a claim states a positive proposition, its outcome is
only in `gives` (read through the status reader), and measured counts are in `evidence`.

Before rendering anything, every claim passes check_scope, which refuses (ScopeRefused):
- a statement type with no renderer here;
- a statement whose formal "applies_to" differs from the claim's scope;
- a table-rank or a5-rank statement (TABLE_RANK_TYPES) that does not mark itself as a lower
  bound on the connection rank, or any formal field that states a connection rank;
- such a statement whose text is not exactly rank_text(...) regenerated from its formal;
- any readable text with a number (digits or a number word) within OVERCLAIM_WINDOW words after
  "connection rank" or "connection matrix" (whitespace, hyphen or underscore between the words)
  unless "at least" comes right before that number;
- (StoredAnswerRefused) presented_as other than "candidate" or "finding"; a "finding"
  without integer basis_size and discovery_size, or not a prediction summary; a finding whose
  basis has at least as many pieces as the census it was fitted on. That threshold
  (basis >= discovery) is a choice made for this prototype, not a derived bound: it refuses
  the plainest case of a summary that stores the answers (PLAN.md section 5, DESIGN.md 20.14).
A refusal stops the whole report: no partial report is written.
"""
import os
import re

from .claims import load, load_lines
from .status import StatusReader
from .util import exists, loads_strict, read_bytes, sha256_hex, text_lines

RENDERED_TYPES = ("census", "census-subset", "table", "table-rank", "expected-comparison", "checker-control",
                  "split", "gluing-prediction", "discovery-reaches-rank", "fresh-prediction",
                  "algebra-closure", "algebra-commutative", "algebra-associative", "refutation-pair",
                  "refutation-pair-exists", "instance-census", "edit-matrix-rank", "identity", "identity-heldout",
                  "identity-span", "identity-comparison", "planted-control", "heldout-census", "identity-upto",
                  "matchings-matrix", "matrix-rank", "a4-finish-check", "a4-basis",
                  "a5-census", "a5-census-subset", "a5-table", "a5-rank", "a5-growth", "a5-fresh-prediction",
                  "a5-interpretable", "a5-restricted-census", "a5-ham2-factorisation", "a5-ham2-comparison",
                  "a5-ham2-basis", "a5-rank1-factorisation",
                  "a6-state-matrix-rank", "a6-factorisation", "a6-factorisation-control", "a6-realisability",
                  "a6-basis-table", "a6-exact-rank", "a6-rank-bounds", "a6-factorisation-lemma", "a6-basis-rank",
                  "a6-realisability-proof", "a6-krylov-rank-lemma", "a6-matchings-rank-prediction",
                  "a6-krylov-control", "a6-krylov-orbit-lemma", "a6-krylov-orbit-control",
                  "b1-lemma", "b1-census", "b1-f6-census", "b1-instance", "b1-metric", "b1-tour", "b1-bound",
                  "b1-opt", "b1-optimal", "b1-optimal-set", "b1-labels", "b1-lp-value", "b1-fixings", "b1-control",
                  "b1-observation", "b1-conjecture")
# B1 statements are many (one set per census instance): the status section counts them by type and reading
# instead of listing each, and UNKNOWNS.json.gz lists every open one, reading unknown or conflict (card B1-build, O5)
GROUPED_MILESTONES = ("B1",)
# A6: the only statement that may give a connection rank as a value. It must name a certified lower
# bound (a finite table) and a certified upper bound (a state matrix) and rest on both, and it must
# assume the factorisation lemma it depends on (card A06-R1, A6-I1).
EXACT_TYPES = ("a6-exact-rank",)
# statements whose bound holds only given a factorisation lemma (A6-R2, finding A6R1-N3): each must name
# its lemma's statement id in formal "lemma_statement" and in its assumptions, and build_report checks
# that the id is an a6-factorisation-lemma statement for the same target; the every-k realisability
# proof (A6-R2) concludes an every-k equality and so assumes the lemma too
LEMMA_TYPES = ("a6-state-matrix-rank", "a6-rank-bounds", "a6-exact-rank", "a6-realisability-proof")
A6_MILESTONES = (("A6a", "hamiltonian-cycles"), ("A6b", "maximal-independent-sets"), ("A6c", "perfect-codes"))
# statements of the rank of a finite gluing table: lower bounds, text fixed by rank_text
TABLE_RANK_TYPES = ("table-rank", "a5-rank", "a6-basis-rank")
BLOCK_WHAT = "gluing table (rank certified on each diagonal block, every entry off the blocks checked to be 0)"
PRESENTED = ("candidate", "finding")
OVERCLAIM_WINDOW = 8
_PHRASE = re.compile(r"connection[\s\-_]+(rank|matrix)", re.I)
_WORD = re.compile(r"[a-z]+|[0-9]+", re.I)
NUMBER_WORDS = frozenset(("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen "
                          "fifteen sixteen seventeen eighteen nineteen twenty thirty forty fifty sixty seventy "
                          "eighty ninety hundred thousand million").split())


class ScopeRefused(ValueError):
    pass


class StoredAnswerRefused(ScopeRefused):
    pass


def rank_text(field, rows, param, scope, rank, k, what="gluing table"):
    """The one template for every rank statement (reviews N3, R1-N2). check_scope regenerates
    it from the formal and refuses a table-rank claim whose text differs."""
    return ("For k = " + str(k) + " boundary vertices, over " + str(field) + ": the " + str(rows) + " x " + str(rows) +
            " " + what + " of " + str(param) + " on " + str(scope) + " has rank exactly " + str(rank) + ". This finite "
            "table is a submatrix of the connection matrix; the only bound it gives is connection rank at least " +
            str(rank) + ", never its value.")


def overclaims(text):
    """True if a number (digits or a number word) appears within OVERCLAIM_WINDOW words after
    "connection rank" or "connection matrix" (any whitespace, hyphen or underscore between the
    words), unless the two words right before that number are "at least" or "at most" (a bound,
    not a value; "at most" arises only from a state matrix, A6)."""
    for m in _PHRASE.finditer(text):
        words = [w.lower() for w in _WORD.findall(text[m.end():])[:OVERCLAIM_WINDOW]]
        for i, w in enumerate(words):
            if w.isdigit() or w in NUMBER_WORDS:
                if words[max(0, i - 2):i] not in (["at", "least"], ["at", "most"]):
                    return True
    return False


def expected_rank_text(rec):
    f = rec["statement"]["formal"]
    what = "discovery block of the gluing table" if f.get("block") == "discovery" else "gluing table"
    if f.get("type") == "a6-basis-rank":
        what = BLOCK_WHAT
    return rank_text(f.get("field"), f.get("rows"), f.get("param"), rec["scope"], f.get("rank"), f.get("k"), what)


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
    if kind in TABLE_RANK_TYPES and formal.get("bound_on_connection_rank") != "lower":
        raise ScopeRefused(rec["id"] + ": a finite table gives only a lower bound on the connection rank")
    if kind in TABLE_RANK_TYPES and rec["statement"]["text"] != expected_rank_text(rec):
        raise ScopeRefused(rec["id"] + ": a rank text must be exactly the rank_text template for its formal")
    if kind in LEMMA_TYPES:
        lemma = formal.get("lemma_statement")
        if not lemma or lemma not in rec["assumptions"]:
            raise ScopeRefused(rec["id"] + ": a statement that holds only given the factorisation lemma must "
                               "assume it")
    named = sorted(key for key in formal if key.endswith(("_claim", "_claims")))
    if named:                       # card A6-R4: a statement's identity must not change with its evidence
        raise ScopeRefused(rec["id"] + ": the statement names claims (" + ", ".join(named) + "); the claims it rests "
                           "on belong in its evidence and rests_on")
    if kind in EXACT_TYPES:
        need = [rec["evidence"].get("lower_bound_claim"), rec["evidence"].get("upper_bound_claim")]
        if not all(need) or not all(x in rec["rests_on"] for x in need):
            raise ScopeRefused(rec["id"] + ": an exact rank must rest on a certified lower and upper bound")
        return
    if overclaims(rec["statement"]["text"]):
        raise ScopeRefused(rec["id"] + ": text states a connection rank as a value")


def check_lemma_targets(records):
    """Every LEMMA_TYPES statement names, as its lemma, an a6-factorisation-lemma statement of the
    same target (A6-R2, finding A6R1-N3); ScopeRefused otherwise."""
    lemma_target = {r["statement_id"]: r["statement"]["formal"].get("target") for r in records
                    if r["statement"]["formal"].get("type") == "a6-factorisation-lemma"}
    for rec in records:
        f = rec["statement"]["formal"]
        if f.get("type") in LEMMA_TYPES and lemma_target.get(f.get("lemma_statement")) != f.get("target"):
            raise ScopeRefused(rec["id"] + ": its lemma is not the factorisation lemma of " + repr(f.get("target")))


def _short(h):
    return h.split(":")[-1][:16]


def _readable(f, symbol="f"):
    terms = []
    for c, name in zip(f["coefficients"], f["columns"]):
        if c:
            mag = "" if abs(c) == 1 else str(abs(c)) + " "
            terms.append(("-" if c < 0 else "+", mag + symbol + "(" + name + ")"))
    if not terms:
        return "0 = 0"
    out = ("-" if terms[0][0] == "-" else "") + terms[0][1]
    for s, t in terms[1:]:
        out += " " + s + " " + t
    return out + " = 0"


def _a4_section(w, by_type, status):
    mats = by_type.get("matchings-matrix", [])
    if not mats:
        return
    w("## A4: the matchings connectivity matrix H_t")
    w("")
    w("Definition: " + mats[0]["statement"]["formal"]["definition"] + ". Each rank is the exact rank of the whole "
      "matrix, certified by a nonzero minor and an exact recombination of every row, re-checked by "
      "`skeinlab/linalg_check.py`.")
    w("")
    ranks = {}
    fields = []
    for r in by_type.get("matrix-rank", []):
        g = r["statement"]["formal"]
        ranks[(g["t"], g["field"])] = str(g["rank"]) + ("" if status(r) == "yes" else "?")
        if g["field"] not in fields:
            fields.append(g["field"])
    w("| t | size | " + " | ".join("rank over " + f for f in fields) + " | matrix reads |")
    w("|---|---|" + "---|" * len(fields) + "---|")
    for m in mats:
        g = m["statement"]["formal"]
        w("| " + " | ".join([str(g["t"]), str(g["size"])] + [ranks.get((g["t"], f), "-") for f in fields] +
                            [status(m)]) + " |")
    w("")
    fin = by_type.get("a4-finish-check", [])
    if fin:
        w("Finish check (literature comparison, not evidence): the certified GF(2) rank against 2^(t/2 - 1), from " +
          fin[0]["statement"]["formal"]["expected_source"] + ".")
        w("")
        w("| t | certified GF(2) rank | 2^(t/2 - 1) | reads |")
        w("|---|---|---|---|")
        for r in fin:
            g = r["statement"]["formal"]
            w("| " + " | ".join([str(g["t"]), str(r["evidence"].get("certified_rank")), str(g["expected_value"]),
                                 status(r)]) + " |")
        w("")
    bases = by_type.get("a4-basis", [])
    if bases:
        w("GF(2) bases (the basis rows of the certificate; every row of H_t recombines from them). Observation "
          "columns are computed facts about the basis found, not claims about any basis in the literature.")
        w("")
        w("\"Two-choice\": the matching arises by repeatedly pairing the smallest unmatched point with one of the "
          "two smallest other unmatched points.")
        w("")
        w("| t | basis size | size 2^(t/2 - 1) | pairs common to all basis matchings | every basis matching is two-choice | two-choice matchings | basis = the two-choice matchings | reads |")
        w("|---|---|---|---|---|---|---|---|")
        for r in bases:
            g, e = r["statement"]["formal"], r["evidence"]
            w("| " + " | ".join([str(g["t"]), str(e.get("basis_size")), str(e.get("paper_size")),
                                 str(e.get("common_pairs")) if e.get("common_pairs") else "none",
                                 "yes" if e.get("every_basis_matching_two_choice") else "no",
                                 str(e.get("two_choice_matchings")),
                                 "yes" if e.get("basis_equals_two_choice_set") else "no", status(r)]) + " |")
        w("")


def _a5_section(w, by_type, status, title="## A5: scaling, rank against interior size"):
    cens = by_type.get("a5-census", [])
    if not cens:
        return
    w(title)
    w("")
    w("Census rule: " + cens[0]["statement"]["formal"]["rule"] + ". Each level is a prefix of the next, so its table is "
      "a leading block of the next level's table. A level named `m<=a+bnb` adds a partial layer: pieces with b interior "
      "vertices and no edges among the boundary vertices (a subset of the full layer, chosen for the run-time budget; "
      "its ranks are lower bounds on the full layer's). Every rank is the certified rank over Q of one finite table, a "
      "lower bound on the connection rank, never its value.")
    w("")
    w("| k | level | interior size at most | pieces | layer sizes | coverage reads |")
    w("|---|---|---|---|---|---|")
    for r in cens:
        f = r["statement"]["formal"]
        w("| " + " | ".join([str(f["k"]), "`" + f["level"] + "`", str(f["m_max"]) + (" (partial)" if f["partial"] else ""),
                             str(f["count"]), ", ".join(str(x[3]) for x in f["layers"]), status(r)]) + " |")
    w("")
    subs = by_type.get("a5-census-subset", [])
    if subs:
        w("The random control's tables are on the first " + subs[0]["statement"]["formal"]["rule"].split("first ")[1] +
          " (sizes: " + ", ".join("k = " + str(r["statement"]["formal"]["k"]) + " `" + r["statement"]["formal"]["level"] +
                                  "` " + str(r["statement"]["formal"]["count"]) for r in subs) + "); smaller levels "
          "use the whole level.")
        w("")
    ranks, levels, params = {}, {}, []
    gf2 = any(r["statement"]["formal"]["field"] == "GF(2)" for r in by_type.get("a5-rank", [])
              if r["statement"]["formal"]["level"].startswith(("n<=", "m<=")))
    if gf2:
        w("Cells read `rank over Q / rank over GF(2)`.")
        w("")
    for r in by_type.get("a5-rank", []):
        f = r["statement"]["formal"]
        if f.get("restricted") or not f["level"].startswith(("n<=", "m<=")):
            continue
        key = (f["param"], f["k"], f["level"])
        txt = str(f["rank"]) + ("" if status(r) == "yes" else "?")
        old = ranks.get(key)
        if old:
            txt = old[0] + " / " + txt if f["field"] != "Q" else txt + " / " + old[0]
        ranks[key] = (txt, f["rows"])
        levels.setdefault(f["k"], [])
        if f["level"] not in levels[f["k"]]:
            levels[f["k"]].append(f["level"])
        if f["param"] not in params:
            params.append(f["param"])
    growth = {(r["statement"]["formal"]["param"], r["statement"]["formal"]["k"]): r for r in by_type.get("a5-growth", [])}
    for k in sorted(levels):
        w("### k = " + str(k) + ": certified rank over Q by level (table size in brackets)")
        w("")
        w("| parameter | " + " | ".join("`" + l + "`" for l in levels[k]) + " | same rank on the two largest levels |")
        w("|---|" + "---|" * len(levels[k]) + "---|")
        for prm in params:
            cells = []
            for l in levels[k]:
                x = ranks.get((prm, k, l))
                cells.append(x[0] + " (" + str(x[1]) + ")" if x else "-")
            g = growth.get((prm, k))
            w("| " + prm + " | " + " | ".join(cells) + " | " + (status(g) if g else "-") + " |")
        w("")
    fresh = [r for r in by_type.get("a5-fresh-prediction", []) if r["kind"] != "conjecture"]
    if fresh:
        w("### Out-of-sample growth check")
        w("")
        w("For each (parameter, k), the basis R of the largest level's Q certificate and M = T[R][R] were frozen in the "
          "store before one look at new pieces with one more interior vertex, generated inside the look by a fixed hash "
          "rule. ND = new x (census minus basis) pairs, NN = new x new pairs. A pass means the new pieces add nothing to "
          "the rank: rank(census and new block) = r.")
        w("")
        w("| parameter | k | basis / census | new pieces (interior size) | ND pairs | ND failures | NN pairs | NN failures | unproved | reads |")
        w("|---|---|---|---|---|---|---|---|---|---|")
        for r in fresh:
            f, e = r["statement"]["formal"], r["evidence"]
            w("| " + " | ".join([f["param"], str(f["k"]), str(f["basis_size"]) + " / " + str(f["discovery_size"]),
                                 str(e.get("new_pieces")) + " (" + str(f["new_interior_size"]) + ")",
                                 str(e.get("pairs_ND")), str(e.get("failures_ND")), str(e.get("pairs_NN")),
                                 str(e.get("failures_NN")), str(e.get("unproved_ND", 0) + e.get("unproved_NN", 0)),
                                 status(r)]) + " |")
        w("")
    interp = by_type.get("a5-interpretable", [])
    if interp:
        yes = [r for r in interp if status(r) == "yes"]
        w("### Interpretable algebra")
        w("")
        w("Definition, fixed before the run: " + interp[0]["statement"]["formal"]["definition"] + ".")
        w("")
        w("Count: " + str(len(yes)) + " of " + str(len(interp)) + " (parameter, k) pairs read yes: " +
          (", ".join(r["statement"]["formal"]["param"] + " (k = " + str(r["statement"]["formal"]["k"]) + ")" for r in yes)
           or "none") + ".")
        rnd = [r for r in interp if r["statement"]["formal"]["param"] == "random-control"]
        w("")
        w("Random control: " + ", ".join("k = " + str(r["statement"]["formal"]["k"]) + " reads " + status(r) for r in rnd) +
          " (it must not qualify).")
        w("")
        w("| parameter | k | rank unchanged on the two largest levels | out-of-sample check | reads |")
        w("|---|---|---|---|---|")
        for r in interp:
            f, e = r["statement"]["formal"], r["evidence"]
            w("| " + " | ".join([f["param"], str(f["k"]), str(e.get("growth")), str(e.get("out_of_sample")),
                                 status(r)]) + " |")
        w("")
    rc = by_type.get("a5-restricted-census", [])
    if rc:
        w("### Restricted Hamiltonian gluing table (every boundary vertex of degree 1 in each piece)")
        w("")
        w("INFERENCE (checked entry by entry, column \"factorisation\"): a Hamiltonian cycle of glue(G, H) meets each "
          "piece in a path cover whose paths pair the boundary points, so T = A H_k A^t, with A[G][P] the number of path "
          "covers of G realising the perfect matching P and H_k the A4 matrix. The pieces with no interior vertex are "
          "exactly the perfect matchings of the boundary as edge sets, so T contains H_k as a principal block and its rank "
          "equals that of H_k over every field. Comparison with H_k is a literature comparison, not evidence.")
        w("")
        comp = {r["statement"]["formal"]["k"]: r for r in by_type.get("a5-ham2-comparison", [])}
        fac = {r["statement"]["formal"]["k"]: r for r in by_type.get("a5-ham2-factorisation", [])}
        bas = {r["statement"]["formal"]["k"]: r for r in by_type.get("a5-ham2-basis", [])}
        rk = {}
        for r in by_type.get("a5-rank", []):
            f = r["statement"]["formal"]
            if f.get("restricted"):
                rk[(f["k"], f["field"])] = str(f["rank"]) + ("" if status(r) == "yes" else "?")
        w("| k | interior size at most | pieces | rank over GF(2) | rank over Q | H_k: GF(2) / Q | comparison reads | factorisation failures (entries) | A4 basis appears |")
        w("|---|---|---|---|---|---|---|---|---|")
        for r in rc:
            f = r["statement"]["formal"]
            k = f["k"]
            c, fa, b = comp.get(k), fac.get(k), bas.get(k)
            w("| " + " | ".join([str(k), str(f["m_max"]), str(f["count"]), rk.get((k, "GF(2)"), "-"), rk.get((k, "Q"), "-"),
                                 (str(c["statement"]["formal"]["expected_gf2"]) + " / " +
                                  str(c["statement"]["formal"]["expected_q"])) if c else "-",
                                 status(c) if c else "-",
                                 (str(fa["evidence"].get("failures")) + " (" + str(fa["evidence"].get("entries")) + ")")
                                 if fa else "-",
                                 status(b) if b else "n/a (odd k)"]) + " |")
        w("")
    r1 = by_type.get("a5-rank1-factorisation", [])
    if r1:
        w("### Rank-1 factorisation certificates at k = 1")
        w("")
        w("For each k = 1 table whose refutation search found no pair: T[G][H] = c u(G) u(H), u(G) the parameter's count "
          "of the piece itself, checked on every entry. This proves, for that table, that the count determines the "
          "gluing row.")
        w("")
        w("| parameter | c | entries | failures | reads |")
        w("|---|---|---|---|---|")
        for r in r1:
            f, e = r["statement"]["formal"], r["evidence"]
            w("| " + " | ".join([f["param"], f["c"], str(e.get("entries")), str(e.get("failures")), status(r)]) + " |")
        w("")


A6_NOTES = {
    "hamiltonian-cycles": (
        "Reading (cards A06-R1, A6-R4): related to published work. The rank of W is 2 + sum over even t <= k of "
        "C(k, t) 2^(k - t) r_t, with r_t = rank H_t (the block formula, handoffs/A6.md): for t < k the degree vectors "
        "d and 2 - d pair off, and for t = k (every boundary vertex an endpoint) the block is H_k alone, where "
        "2^(k - t) = 1. The leading 2 is the endpoint-free pair of states E and C. At k = 1 the gluing of two "
        "one-vertex pieces is one vertex, which A6 counts as having no Hamiltonian cycle (W[E][E] = 0); any other "
        "value h makes that block [[h, 1], [1, 0]], still of rank 2. Over Q, Curticapean, Lindzey and Nederlof (SODA "
        "2018, Theorem 4.4) give r_t exactly: their matchings connectivity matrix M_k on k points is our H_t with "
        "k = t (they do not state the t = 2 entry, but the theorem gives r_2 = 1, our H_2 = [1]). Only that theorem "
        "is imported: their Fact 2.3 fingerprint matrix differs from W in its endpoint-free block (2^k states in "
        "place of E and C), and with E and C (the zero-endpoint correction) the block formula gives the Q row. "
        "r_t = (t - 1)!! (full rank) for t <= 10, certified in A4, so the standard state space is minimal over Q "
        "through k = 11 (INFERENCE from the block formula and the subdivision witnesses of handoffs/A6.md; certified "
        "here for k <= 6). At t = 12 the theorem gives r_12 = 9,933 < 10,395, tested below; so at k = 12 the block "
        "formula gives rank W_12 = 2,425,799 against |S_12| = 2,426,261 states (a consequence of the theorem, not "
        "computed here), and minimality fails for every k >= 12. The GF(2) row follows "
        "from Cygan, Kratsch and Nederlof's rank of H_t over GF(2) (a literature comparison, not a new result)."),
    "maximal-independent-sets": (
        "Reading (cards A06-R1, A6-R4, D8-2): related to published work. 3^k is certified here for k <= 5. For every k, "
        "3^k is an upper bound by the reviewed factorisation lemma (a stored proof); the matching lower bound for every "
        "k, from gadget products whose k = 1 a-vectors have determinant 1 (handoffs/A6.md), is a hand argument "
        "(INFERENCE) and not a stored proof. Over Q, 3^k is also a specialisation of Cai and Govorov (arXiv "
        "1909.03693v2), Theorem 9.2, for a rigid twin-free weighted target with three vertices."),
    "perfect-codes": (
        "Reading (cards A06-R1, A6-I2, A6-R4): the strongest candidate; novelty not established. The upper bound "
        "|S_k| = sum_p C(k, p) (p + 2)^(k - p) (e.g.f. exp(x(2 + e^x)), OEIS A367874; also the entry T(k + 1, k + 1) "
        "of OEIS A258579, AlNadabi 2015) is a count of states, and grows faster than any c^k. Equality with the "
        "connection rank is certified where a row reads \"exactly\"; for every k, given the factorisation lemma, "
        "equality follows from the gadget witnesses, whose a-vectors are unit vectors: the realisability statement "
        "above, of kind proof (hand proof, handoffs/A6-R1.md, independently reviewed in REVIEW-A6-R1), whose reading "
        "is the reading of this sentence; the unit vectors are also checked directly at each k run. Three outside "
        "checks found no earlier statement of this rank (the third could not open the exercises of Lovasz's book or "
        "Kotek's thesis), and nor did a later prior-art search and a full-text search of the whole of both (card "
        "A6-R4): not found in the checked sources, which is not a proof of novelty; the candidate new part is the "
        "exact identification of the rank with the count of states. Schrijver's 2013 rank-growth theorem allows "
        "repeated marks, so it does not bound this distinct-label rank; related work: Cutler and Radcliffe's existence "
        "homomorphisms (arXiv 1503.00998). "
        "Remarks proved in handoffs/A6-R4.md (INFERENCE, not claims of this run): |S_k| = sum_j C(k, j) 2^(k - j) "
        "i(j), with i(j) the idempotent maps of a j-set (OEIS A000248); on pieces with no edge between boundary "
        "vertices the rank is exactly 3^k, so the growth comes from those edges; and perfect-code counting is not the "
        "partition function of any finite weighted target over any field (stars K_(1,m) give 1, 2, 1, 1, ...), "
        "which the rank alone shows only for edge weights that multiply over parallel edges or are 0 and 1."),
}


def _a6_section(w, bt, status, ms, target):
    w("## " + ms + ": " + target + ", exact connection ranks by a state matrix")
    w("")
    w("Method (cards A06, A06-R1): a finite state space S_k and an integer matrix W with f(G1 o G2) = a(G1)^t W a(G2) "
      "for every pair of k-boundaried pieces, a(G) counting the partial structures of G by their boundary state. "
      "This factorisation lemma is a hand proof, independently reviewed (REVIEW-A6), and is recorded as its own "
      "statement of kind proof, assumed by every upper bound and every exact rank. As of the run that wrote it, it "
      "reads yes only while three things match what the reviews read: the bytes of the proof file; the exact source "
      "of the state, W and a-vector functions and of everything they reach by name; and the values of S_k, W_k and "
      "the a-vectors of all pieces with at most 4 vertices, for k <= 4 (only these values bind a method the functions "
      "reach through an object they are handed, and only on these inputs). Then the connection matrix is A W A^t, so its "
      "rank is at most rank(W) (upper bound, certified block by block), and equals the rank of W restricted to the "
      "span of the realisable a-vectors. A gluing table of pieces whose a-vectors are a basis of the realised span "
      "has exactly that rank (lower bound, certified, no lemma needed). The factorisation is also checked exactly on "
      "every gluing of the census, sample and basis tables (column \"factorisation evidence\"); the same check "
      "against the random control's table must fail.")
    w("")
    w("Every row is for this convention and this class of pieces: k-boundaried simple graphs, glued keeping the "
      "edges of both sides (a shared boundary edge becomes two parallel edges), with the parameter's stated "
      "multigraph convention. Exact ranks are independently reviewed (REVIEW-A6; the perfect-code gadget "
      "realisability, which gives k = 5 and every k, in REVIEW-A6-R1). Literature status after two outside checks "
      "(card A6-R4): Hamiltonian cycles and maximal independent sets are related to published work; perfect codes "
      "are the strongest candidate, novelty not established.")
    w("")
    def hashes(d):
        return ", ".join("`" + x + "` `" + str(v)[:16] + "`" for x, v in sorted(d.items()))

    for r in bt.get("a6-factorisation-lemma", []):
        f, e = r["statement"]["formal"], r["evidence"]
        w("Factorisation lemma statement for " + f["target"] + " (kind " + r["kind"] + "): reads " + status(r) +
          " (proof " + f["proof"] + "; bound objects " + hashes(e.get("bound", {})) + "; review " +
          str(e.get("review")) + "; review files " + hashes(e.get("review_sha256", {})) + ").")
        w("")
    for r in bt.get("a6-realisability-proof", []):
        f, e = r["statement"]["formal"], r["evidence"]
        w("Realisability statement for " + f["target"] + ", every k (kind " + r["kind"] + "): reads " + status(r) +
          ", given the factorisation lemma, which it assumes (proof " + f["proof"] + "; bound objects " +
          hashes(e.get("bound", {})) + "; review " + str(e.get("review")) + "; review files " +
          hashes(e.get("review_sha256", {})) + "). " + r["statement"]["text"])
        w("")
    for r in bt.get("a6-krylov-rank-lemma", []):
        f, e = r["statement"]["formal"], r["evidence"]
        w("Lemma KR statement (kind " + r["kind"] + ", card A6-R4): reads " + status(r) + " (proof " + f["proof"] +
          "; bound objects " + hashes(e.get("bound", {})) + "; review " + str(e.get("review") or "none yet") +
          "). " + r["statement"]["text"])
        w("")
    for r in bt.get("a6-krylov-orbit-lemma", []):
        f, e = r["statement"]["formal"], r["evidence"]
        w("Lemma KR-Q statement (kind " + r["kind"] + ", card 0007): reads " + status(r) + ", given Lemma KR, which it "
          "assumes (proof " + f["proof"] + "; bound objects " + hashes(e.get("bound", {})) + "; review " +
          str(e.get("review") or "none yet") + "). " + r["statement"]["text"])
        w("")
    for r in bt.get("a6-matchings-rank-prediction", []):
        if r["kind"] != "computed":
            continue
        if r["evidence"].get("route") == "orbit quotient":
            f, e = r["statement"]["formal"], r["evidence"]
            w("Held-out test (card 0007): \"" + r["statement"]["text"] + "\" Frozen as a conjecture before one look "
              "(split `" + _short(str(e.get("split"))) + "`), from " + f["source"] + " (" + f["derivation"] + "), a "
              "proved theorem: agreement confirms the theorem and the method, and is not a new rank formula. The "
              "certificate on the orbit quotient (" + str(e.get("types")) + " partitions) gives rank " +
              str(e.get("rank")) + " and kernel dimension " + str(e.get("kernel_dimension")) + ". It assumes Lemma "
              "KR-Q; the statement reads " + status(r) + ".")
            w("")
            continue
        f, e = r["statement"]["formal"], r["evidence"]
        w("Held-out test (card A6-R4): \"" + r["statement"]["text"] + "\" Frozen as a conjecture before one look "
          "(split `" + _short(str(e.get("split"))) + "`), from " + f["source"] + " (" + f["derivation"] + "). The "
          "certificate gives rank " + str(e.get("rank")) + " and kernel dimension " + str(e.get("kernel_dimension")) +
          " (" + str(e.get("entries_checked")) + " row entries checked). It assumes Lemma KR; the statement reads " +
          status(r) + ".")
        w("")
    kctl = bt.get("a6-krylov-control", [])
    if kctl:
        w("Controls (card A6-R4): the same route gives A4's certified ranks over Q at " +
          ", ".join("t = " + str(r["statement"]["formal"]["t"]) + " (" + str(r["evidence"].get("rank")) + " against " +
                    str(r["statement"]["formal"]["expected"]) + "; reads " + status(r) + ")" for r in kctl) + ".")
        w("")
    octl = bt.get("a6-krylov-orbit-control", [])
    if octl:
        w("Controls (card 0007): the certificate on the orbit quotient gives, over Q, " +
          ", ".join("at t = " + str(r["statement"]["formal"]["t"]) + " rank " + str(r["evidence"].get("rank")) +
                    " (against " + r["statement"]["formal"]["against"] + ", " + str(r["statement"]["formal"]["expected"]) +
                    "; reads " + status(r) + ")" for r in octl) + ".")
        w("")
    w(A6_NOTES[target])
    w("")
    sm = {(r["statement"]["formal"]["k"], r["statement"]["formal"]["field"]): r for r in bt.get("a6-state-matrix-rank", [])}
    rl = {(r["statement"]["formal"]["k"], r["statement"]["formal"]["field"]): r for r in bt.get("a6-realisability", [])}
    res = {}
    for t in ("a6-exact-rank", "a6-rank-bounds"):
        for r in bt.get(t, []):
            res[(r["statement"]["formal"]["k"], r["statement"]["formal"]["field"])] = r
    ks = sorted({k for k, _ in sm})
    for fld in ("Q", "GF(2)"):
        w("### Over " + fld)
        w("")
        w("| k | states | rank of W (upper, given the lemma) | realised span | lower bound (source) | connection rank | factorisation evidence | reads |")
        w("|---|---|---|---|---|---|---|---|")
        for k in ks:
            s, rr, x = sm.get((k, fld)), rl.get((k, fld)), res.get((k, fld))
            if s is None:
                continue
            f = s["statement"]["formal"]
            if x is None:
                cell, low = "-", "-"
            elif x["statement"]["formal"]["type"] == "a6-exact-rank":
                cell = "exactly " + str(x["statement"]["formal"]["rank"]) + ", given the lemma"
                low = str(x["statement"]["formal"]["rank"]) + " (" + str(x["evidence"].get("lower_source")) + ")"
            else:
                g = x["statement"]["formal"]
                cell = ("at least " + str(g["lower"]) + ", " if g["lower"] is not None else "") + "at most " + str(g["upper"])
                low = (str(g["lower"]) + " (" + str(x["evidence"].get("lower_source")) + ")") if g["lower"] is not None else "none"
            w("| " + " | ".join([str(k), str(f["states"]), str(f["rank"]) + ("" if status(s) == "yes" else "?"),
                                 (str(rr["statement"]["formal"]["dimension"]) + " (" + rr["statement"]["formal"]["source"] + ")")
                                 if rr else "-", low, cell,
                                 str(x["statement"]["formal"].get("factorisation_evidence")) if x else "-",
                                 status(x) if x else "-"]) + " |")
        w("")
    fac = bt.get("a6-factorisation", [])
    if fac:
        w("### Factorisation check f(G1 o G2) = a(G1)^t W a(G2)")
        w("")
        w("| k | census | entries | failures | reads |")
        w("|---|---|---|---|---|")
        for r in fac:
            f, e = r["statement"]["formal"], r["evidence"]
            parts = r["scope"].split(":")
            w("| " + " | ".join([str(f["k"]), "`" + parts[0] + ":" + _short(r["scope"]) + "`" +
                                 (" (basis over " + parts[3] + ")" if parts[0] == "a6-basis" else ""),
                                 str(e.get("entries")), str(e.get("failures")), status(r)]) + " |")
        w("")
    ctl = bt.get("a6-factorisation-control", [])
    if ctl:
        w("Random control: the same check against the random control's table is refused at " +
          ", ".join("k = " + str(r["statement"]["formal"]["k"]) + " (" + str(r["evidence"].get("failures")) + " of " +
                    str(r["evidence"].get("entries")) + " entries differ; reads " + status(r) + ")" for r in ctl) + ".")
        w("")
    _a5_section(w, bt, status, "### " + ms + ": rank against census size and interior size")
    _a3_section(w, bt, status, "### " + ms + ": identities among local edits")


def _a3_section(w, by_type, status, title="## A3: identities among local edits"):
    census = by_type.get("instance-census", [])
    if not census:
        return
    c = census[0]
    f = c["statement"]["formal"]
    w(title)
    w("")
    w("Scope: identities are conjectures about all graphs; they hold on the discovery census and the held-out "
      "instances where the columns below read yes, and nowhere else is claimed.")
    w("")
    w("- Discovery census `" + _short(c["scope"]) + "`: " + str(f["count"]) + " instances, " + f["rule"] + ". Burnside "
      "count " + str(c["evidence"].get("burnside_count")) + "; reads " + status(c) + ".")
    w("- Edits: " + f["edits"])
    w("- Search: for each parameter and each class (edge or non-edge instances), the exact rational nullspace of the "
      "matrix of the seven edit values, as all its minimal-support integer identities (circuits), exhaustive over "
      "all 127 column supports. Each identity is checked directly on every instance, then frozen as a conjecture "
      "before one look at held-out instances with one more vertex, generated inside the look.")
    w("")
    post = {}
    for rec in by_type.get("identity-heldout", []):
        if rec["kind"] != "conjecture":
            post[rec["statement_id"]] = rec
    heldout_of = {}
    for rec in by_type.get("identity-heldout", []):
        g = rec["statement"]["formal"]
        heldout_of[(g["param"], g["class"], tuple(g["coefficients"]), g["planted"])] = post.get(rec["statement_id"])
    ranks = {(r["statement"]["formal"]["param"], r["statement"]["formal"]["class"]): r
             for r in by_type.get("edit-matrix-rank", [])}
    spans = {(r["statement"]["formal"]["param"], r["statement"]["formal"]["class"]): r
             for r in by_type.get("identity-span", [])}
    upto = {}
    for r in by_type.get("identity-upto", []):
        g = r["statement"]["formal"]
        upto[(g["param"], g["class"], tuple(g["coefficients"]), g["planted"])] = r
    for r in by_type.get("heldout-census", []):
        g = r["statement"]["formal"]
        w("Held-out set: every instance on exactly " + str(g["n"]) + " vertices, " + str(g["count"]) +
          " instances (Burnside count " + str(r["evidence"].get("burnside_count")) + "; reads " + status(r) + ").")
        w("")
    w("| parameter | class | rank of edit matrix | identity (f = the parameter) | census | held-out instances | held-out failures | held-out reads | holds for every n <= " +
      str(max([r["statement"]["formal"]["n_max"] for r in upto.values()] or [0])) + " |")
    w("|---|---|---|---|---|---|---|---|---|")
    found = set()
    for rec in by_type.get("identity", []):
        g = rec["statement"]["formal"]
        if g["planted"]:
            continue
        found.add((g["param"], g["class"]))
        key = (g["param"], g["class"], tuple(g["coefficients"]), False)
        h = heldout_of.get(key)
        u = upto.get(key)
        rk = ranks.get((g["param"], g["class"]))
        w("| " + " | ".join([g["param"], g["class"], str(rk["statement"]["formal"]["rank"]) if rk else "?",
                             _readable(g) + ("" if rec["evidence"].get("in_reduced_basis") else " (dependent)"),
                             status(rec), str(h["evidence"].get("instances")) if h else "-",
                             str(h["evidence"].get("failures")) if h else "-", status(h) if h else "-",
                             status(u) if u else "-"]) + " |")
    w("")
    none = [k for k in ranks if k not in found]
    if none:
        w("No identity on the discovery census (edit matrix of full rank 7): " +
          ", ".join(p + " (" + cl + ")" for p, cl in none) + ".")
        w("")
    w("\"(dependent)\": a minimal identity that is a combination of the sparser ones listed before it; the others "
      "form a basis. Span check (the listed identities span every identity on the census): " +
      str(sum(1 for r in spans.values() if status(r) == "yes")) + " of " + str(len(spans)) + " read yes.")
    w("")
    planted = [r for r in by_type.get("identity", []) if r["statement"]["formal"]["planted"]]
    controls = by_type.get("planted-control", [])
    if planted:
        w("### Planted false identity (control)")
        w("")
        for rec in planted:
            g = rec["statement"]["formal"]
            h = heldout_of.get((g["param"], g["class"], tuple(g["coefficients"]), True))
            w("- " + g["param"] + ", " + g["class"] + " instances: " + _readable(g, "m") + ". Why: " +
              g["planted_reason"] + ".")
            w("- On the discovery census: reads " + status(rec) + " (" + str(rec["evidence"].get("instances")) +
              " instances, " + str(rec["evidence"].get("failures")) + " failures).")
            if h:
                w("- On the held-out instances: reads " + status(h) + " (" + str(h["evidence"].get("instances")) +
                  " instances, " + str(h["evidence"].get("failures")) + " failures).")
        for rec in controls:
            w("- Statement \"the held-out check refuses the planted identity\": reads " + status(rec) + ".")
        w("")
    comps = by_type.get("identity-comparison", [])
    if comps:
        w("### Literature comparisons (comparisons, not evidence)")
        w("")
        w("| parameter | class | known identity | source | in the span of the found identities | found as a minimal identity |")
        w("|---|---|---|---|---|---|")
        for rec in comps:
            g = rec["statement"]["formal"]
            w("| " + " | ".join([g["param"], g["class"], _readable(g), g["source"], status(rec),
                                 "yes" if rec["evidence"].get("found_as_minimal_identity") else "no"]) + " |")
        w("")
        w("Where the colouring rows read yes, the search matches the known deletion-contraction recurrence "
          "(literature comparison, not evidence).")
        w("")


def unknown_statements(claims_paths):
    """Card B1-build (O5): every open statement in the store, that is, every one that reads unknown or conflict,
    with its type, milestone, scope, reading, what it misses (statement ids, claim ids or a named stop), the
    conflicts it meets, and the first claim id. A statement that reads no is settled, not open, and is only counted.
    B5 ranks the open ones; B1 only lists them. Names of the B1 lemma statements are given beside the list."""
    paths = store_paths(claims_paths)
    return unknown_statements_from([(name, read_bytes(p)) for name, p in zip(_store_names(paths), paths)])


def unknown_statements_from(files):
    """Card D8-2 (outside review, M8): unknown_statements from bytes already read, as build_report_from takes them: files,
    [(store file name relative to the output folder, its bytes)] in store order."""
    records = []
    for _, data in files:
        records.extend(load_lines(text_lines(data)))
    reader = StatusReader(records)
    seen, rows, names, settled_no = set(), [], {}, 0
    for rec in records:
        f = rec["statement"]["formal"]
        if f.get("type") == "b1-lemma":
            names[rec["statement_id"]] = "B1 lemma " + f["lemma"] + " (" + f["title"] + ")"
        if rec["statement_id"] in seen:
            continue
        seen.add(rec["statement_id"])
        rd = reader.read_statement(rec["statement_id"])
        if rd.value == "yes":
            continue
        if rd.value == "no":
            settled_no += 1
            continue
        rows.append({"statement_id": rec["statement_id"], "type": f.get("type"), "milestone": f.get("milestone"),
                     "scope": rec["scope"], "reading": rd.value, "missing": rd.missing, "conflicts": rd.conflicts,
                     "circular": rd.circular, "first_claim": rec["id"]})
    return {"claims_sha256": {name: sha256_hex(data) for name, data in files},
            "statements_open": len(rows), "statements_no": settled_no,
            "names": names, "statements": rows}


def _b1_opt_pieces(w, bt):
    """Card B1-R1 (finding B1-I1): how many pieces each OPT statement has, by tier, and the instances whose OPT
    rests on the dynamic program alone (brute force runs at T1 only, and the LP piece exists only where
    ceil(LP) = OPT)."""
    insts = {r["scope"]: r["statement"]["formal"] for r in bt.get("b1-instance", [])}
    pieces = {}
    for r in bt.get("b1-opt", []):
        pieces.setdefault(r["statement_id"], []).append(r)
    if not pieces:
        return
    by_tier, single = {}, []
    for rs in pieces.values():
        f = insts.get(rs[0]["scope"], {})
        key = (f.get("tier", "?"), len(rs))
        by_tier[key] = by_tier.get(key, 0) + 1
        if len(rs) < 2:
            single.append(f.get("key", rs[0]["scope"]))
    parts = []
    for t, k in sorted(by_tier):
        cnt = by_tier[(t, k)]
        parts.append(t + ": " + str(cnt) + " statement" + ("" if cnt == 1 else "s") + " with " + str(k) + " piece" +
                     ("" if k == 1 else "s"))
    w("OPT pieces: " + "; ".join(parts) + ". An OPT with one piece rests on the dynamic program alone: brute force "
      "runs at T1 only, and the LP gives a piece only where ceil(LP) = OPT. Its second, independent piece is "
      "B3's branch-and-bound proof tree (PLAN.md section 4)." +
      (" One piece: " + ", ".join(sorted(single)) + "." if single else ""))
    w("")


def _b1_section(w, bt, status, reader):
    """Track B, milestone B1: lemmas, census, per family and tier counts, T3 gaps, controls and the held-out look."""
    w("## B1: exact answers and proved limits (Track B, TSP)")
    w("")
    w("Every bound below comes with a certificate that an exact checker in `skeinlab/tspcheck.py` accepted, and "
      "each bound claim assumes the lemma that makes its checker sound (`handoffs/B1-LEMMAS.md`). A lemma "
      "statement is a `proof` claim that reads yes only while the lemma file, the exact source of its checkers and "
      "of everything they reach by name, and the checkers' values on a finite probe match what its independent "
      "review read (REVIEW-B1; a method a checker reaches only through an object it is handed is bound by the probe "
      "alone, on the probe's inputs); otherwise it reads unknown, and so does every claim that "
      "assumes it. The counts below are exact counts on this census, read off the claims, and say nothing about "
      "TSP beyond it.")
    w("")
    lemmas = bt.get("b1-lemma", [])
    if lemmas:
        w("| lemma | title | reads |")
        w("|---|---|---|")
        seen = set()
        for r in lemmas:
            if r["statement_id"] in seen:
                continue
            seen.add(r["statement_id"])
            f = r["statement"]["formal"]
            w("| " + f["lemma"] + " | " + f["title"] + " | " + status(r) + " |")
        w("")
    for r in bt.get("b1-census", []):
        f = r["statement"]["formal"]
        w("Census `" + r["scope"][:27] + "`: " + str(f["count"]) + " instances, one per class up to relabelling (" +
          str(f["dropped_as_relabellings"]) + " repeats dropped); generator `" + f["generator_version"] + "`.")
        w("")
    for r in bt.get("b1-f6-census", []):
        f = r["statement"]["formal"]
        w("- F6 at n = " + str(f["n"]) + ": all " + str(f["count"]) + " graphs (Burnside count check): reads " +
          status(r))
    if bt.get("b1-f6-census"):
        w("")
    obs = bt.get("b1-observation", [])
    if obs:
        w("| tier | family | n | instances | OPT known | ceil(LP) = OPT | largest OPT/LP | ceil(1-tree) = ceil(LP) | "
          "best gap 0 | required / optional / excluded | reads |")
        w("|---|---|---|---|---|---|---|---|---|---|---|")
        for r in sorted(obs, key=lambda r: (r["statement"]["formal"]["tier"], r["statement"]["formal"]["family"])):
            f = r["statement"]["formal"]
            c = f["counts"]
            w("| " + " | ".join([f["tier"], f["family"], ",".join(str(n) for n in f["ns"]), str(c["instances"]),
                                 str(c["with_opt"]), str(c["ceil_lp_equals_opt"]) + " of " + str(c["lp_known"]),
                                 str(c["largest_opt_over_lp"]),
                                 str(c["ceil_one_tree_equals_ceil_lp"]) + " of " + str(c["one_tree_with_lp"]),
                                 str(c["best_gap_counts"].get("0", 0)),
                                 (str(c["required"]) + " / " + str(c["optional"]) + " / " + str(c["excluded"]))
                                 if c["labelled"] else "-", status(r)]) + " |")
        w("")
        t3 = [r for r in obs if r["statement"]["formal"]["tier"] == "T3"]
        if t3:
            w("T3 (OPT unknown): number of instances with each best gap U - ceil(L):")
            w("")
            for r in sorted(t3, key=lambda r: r["statement"]["formal"]["family"]):
                f = r["statement"]["formal"]
                gc = f["counts"]["best_gap_counts"]
                w("- " + f["family"] + ": " + ", ".join("gap " + k + ": " + str(gc[k])
                                                        for k in sorted(gc, key=lambda x: int(x))))
            w("")
    _b1_opt_pieces(w, bt)
    ctl = bt.get("b1-control", [])
    if ctl:
        w("Controls:")
        w("")
        for r in ctl:
            w("- " + r["statement"]["formal"]["control"] + ": " + r["statement"]["text"] + " Reads " + status(r) + ".")
        w("")
    conj = bt.get("b1-conjecture", [])
    if conj:
        w("Held-out look: the conjectures were frozen as claims before the look, and the split's instances were made "
          "inside it.")
        w("")
        # the frozen piece (kind conjecture) and the post-look piece (kind computed) share one statement
        tested = {r["statement_id"]: r for r in conj if r["kind"] != "conjecture"}
        for r in conj:
            if r["kind"] != "conjecture":
                continue
            h = tested.get(r["statement_id"])
            w("- " + r["statement"]["formal"]["conjecture"] + ": " + r["statement"]["formal"]["prediction"] +
              " After the look, the statement reads " + status(r) +
              (" (gives " + h["gives"] + "; " + json_short(h["evidence"].get("detail")) + ")" if h else
               " (not tested)") + ".")
        w("")
    counts = {}
    seen = set()
    for typ, rs in bt.items():
        for r in rs:
            if r["statement_id"] in seen:
                continue
            seen.add(r["statement_id"])
            v = reader.read_statement(r["statement_id"]).value
            counts[v] = counts.get(v, 0) + 1
    w("B1 statements read " + ", ".join(v + " " + str(counts[v]) for v in sorted(counts)) + "; every one that reads "
      "unknown or conflict is listed in `UNKNOWNS.json.gz` with what it misses. A statement that reads no is "
      "settled: for example, a `b1-metric` statement reads no on a matrix that breaks the triangle inequality.")
    w("")


def json_short(obj):
    from .util import canonical_json
    s = canonical_json(obj)
    return s if len(s) <= 200 else s[:197] + "..."


def store_paths(claims_paths):
    """Card S1: the claim store is one file (a path) or several read in order as one store (a list of paths)."""
    return [claims_paths] if isinstance(claims_paths, str) else list(claims_paths)


def load_store(claims_paths):
    """The records of every store file, in order (card S1)."""
    records = []
    for path in store_paths(claims_paths):
        records.extend(load(path))
    return records


def _store_names(paths):
    base = os.path.dirname(paths[0])
    return [os.path.relpath(p, base).replace("\\", "/") for p in paths]


def build_report(claims_paths, holdout_log_path, stale=None):
    """REPORT.md's text from the store files and the look log on disk (build_report_from their bytes). Card S1-R5:
    with `stale` (run_all.live_stale), the live reading (status.py); without it, the readings as of the run that wrote
    the store."""
    paths = store_paths(claims_paths)
    files = [(name, read_bytes(p)) for name, p in zip(_store_names(paths), paths)]
    return build_report_from(files, read_bytes(holdout_log_path) if exists(holdout_log_path) else b"", stale)


def build_report_from(files, log_data, stale=None):
    """Card S1-R6 (Codex Q's S1-R5 finding 1): REPORT.md's text from bytes already read: files, [(store file name
    relative to the output folder, its bytes)] in store order, and log_data, the look log's bytes (empty when there is
    none). The live reading passes the lines it verified (run_all.live_reading), so its report and its readings come
    from one record set and nothing is read again."""
    per_file, records = [], []
    for name, data in files:
        recs = load_lines(text_lines(data))
        per_file.append((name, len(recs), sha256_hex(data)))
        records.extend(recs)
    log = [loads_strict(line) for line in text_lines(log_data) if line.strip()]
    for rec in records:
        check_scope(rec)
    check_lemma_targets(records)
    reader = StatusReader(records, stale)
    versions = sorted({r["evidence"]["code_version"] for r in records})

    def status(rec):
        return reader.read_statement(rec["statement_id"]).value

    by_type = {}
    by_milestone = {}
    for rec in records:
        ms = rec["statement"]["formal"].get("milestone")
        bt = by_type if ms is None else by_milestone.setdefault(ms, {})
        bt.setdefault(rec["statement"]["formal"]["type"], []).append(rec)

    out = []
    w = out.append
    w("# SkeinLab report")
    w("")
    w("Generated by `python run_all.py` from the claim store only (`results/claims.jsonl`, then "
      "`results/claims/<stage>.jsonl` for each later stage, read in stage order as one store). Do not edit by "
      "hand.")
    w("")
    if stale is None:
        w("Readings are as of the run that wrote the store. `python run_all.py --check` reads every proof again now, "
          "against its stage's code, the files it read and `reviews/gate.json`, and `--check --report FILE` writes "
          "this report with those live readings (card S1-R5).")
    else:
        w("Live reading (card S1-R5): every proof was read again when this report was written; " + str(len(stale)) +
          " no longer read as stored, and they and what rests on them read unknown here (\"live: ...\").")
    w("")
    files = "" if len(per_file) == 1 else " in " + str(len(per_file)) + " files"
    w("- Claim store: " + str(len(records)) + " claims" + files + "; " +
      "; ".join("`" + name + "` " + str(n) + " claims, SHA-256 `" + sha + "`" for name, n, sha in per_file))
    w("- Code version(s): " + ", ".join("`" + v + "`" for v in versions))
    w("- Every rank below is the exact rank of one finite gluing table, certified by a nonzero "
      "minor and an exact recombination of every row, both re-checked by `skeinlab/linalg_check.py`. "
      "A finite table is a submatrix of the parameter's infinite connection matrix, so each rank is "
      "a lower bound on the connection rank, never its value. The one exception is the A6 sections: an exact "
      "connection rank there is a certified lower bound equal to a certified state-matrix upper bound, given a "
      "reviewed factorisation lemma.")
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
    w("Read now from the store (PLAN.md section 5): " + str(len(records)) + " claims on " + str(len(seen_sids)) +
      " statements; the statements read " + ", ".join(v + " " + str(counts[v]) for v in sorted(counts)) +
      ". The other " + str(len(records) - len(seen_sids)) + " claims are further claims on statements already "
      "counted. Statements that do not read yes (first claim id shown):")
    grouped = {}
    for rec, rd in problems:
        if rec["statement"]["formal"].get("milestone") in GROUPED_MILESTONES:
            key = (rec["statement"]["formal"]["milestone"], rec["statement"]["formal"]["type"], rd.value)
            grouped[key] = grouped.get(key, 0) + 1
    problems = [(rec, rd) for rec, rd in problems
                if rec["statement"]["formal"].get("milestone") not in GROUPED_MILESTONES]
    for (ms, typ, value), cnt in sorted(grouped.items()):
        w("- " + ms + ": " + str(cnt) + " " + typ + " statement" + ("" if cnt == 1 else "s") + " read " + value +
          (" (settled; see the " + ms + " section)" if value == "no" else
           " (each listed, with what it misses, in UNKNOWNS.json.gz)"))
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
          "on the basis pieces only. Statement: the frozen prediction holds on all these pairs; a pass means "
          "rank(discovery and new block) = r, with r the discovery basis size. Every interior component of a new "
          "piece meets the boundary (no floating components); \"one / several\" counts new pieces with one "
          "interior component and with several (a product of smaller pieces).")
        w("")
        w("| parameter | k | basis / discovery | new pieces (one / several) | ND pairs | ND failures | NN pairs | NN failures | unproved | reads | stores the answers |")
        w("|---|---|---|---|---|---|---|---|---|---|---|")
        for rec in fresh:
            f, e = rec["statement"]["formal"], rec["evidence"]
            cl = e.get("new_piece_classes") or {}
            w("| " + " | ".join([f["param"], str(f["k"]), str(f["basis_size"]) + " / " + str(f["discovery_size"]),
                                 str(e.get("new_pieces")) + " (" + str(cl.get("one")) + " / " + str(cl.get("several")) + ")",
                                 str(e.get("pairs_ND")), str(e.get("failures_ND")),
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

    _a3_section(w, by_type, status)
    _a4_section(w, by_type, status)
    _a5_section(w, by_type, status)
    for ms, target in A6_MILESTONES:
        bt = by_milestone.get(ms)
        if bt:
            _a6_section(w, bt, status, ms, target)
    if by_milestone.get("B1"):
        _b1_section(w, by_milestone["B1"], status, reader)

    w("## Held-out look log")
    w("")
    w("One look means one look per run of `run_all.py`: each run starts a fresh store and a fresh look log, and "
      "because a rerun is deterministic it repeats the same look on the same frozen queries.")
    w("")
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
