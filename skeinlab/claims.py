"""The claim store (PLAN.md section 5).

A claim is a JSON object with these fields:
  statement     {"formal": <structured object>, "text": <readable sentence>}
  statement_id  "stmt:" + SHA-256 of canonical JSON of {"formal", "scope"}; claims with the
                same statement_id are pieces of evidence for one statement
  scope         a census id or an instance id
  kind          one of KINDS (no scores, no ranks)
  gives         "yes" (evidence for), "no" (evidence against) or "unknown" (the run stopped,
                e.g. at its budget; evidence["stop"] then names why); a conjecture gives
                "unknown" (card D8-2)
  evidence      {"code_version", "command", "inputs", "outputs", "checker", ...}
  assumptions   names (statement ids or free names) the evidence used and did not discharge
  rests_on      ids of claims this claim depends on
  id            SHA-256 of canonical JSON of all the other fields

The store (card S1) is results/claims.jsonl (Track A) and results/claims/<stage>.jsonl for each later stage,
read in stage order as one append-only store: one canonical JSON object per line. Loading uses
util.loads_strict, which raises on any float, and recomputes every id.
"""
import os

from .util import append_text, canonical_json, check_no_floats, exists, loads_strict, read_lines, sha256_of_obj

KINDS = ("computed", "enumerated-with-coverage", "conjecture", "observation", "estimate", "proof")
# kind "proof" (A6-R2): a hand proof. Its evidence names the review ("review"), the SHA-256 of each review
# file ("review_sha256", A6-R3), and the SHA-256 of each bound object at the run that wrote it ("bound") and
# as the review read it ("reviewed"), all 64 lowercase hex digits; it may give yes only when the two agree.
GIVES = ("yes", "no", "unknown")
EVIDENCE_KEYS = ("code_version", "command", "inputs", "outputs", "checker")


class ClaimError(ValueError):
    pass


def is_sha256(v):
    return isinstance(v, str) and len(v) == 64 and all(c in "0123456789abcdef" for c in v)


def statement_id(formal, scope):
    return "stmt:" + sha256_of_obj({"formal": formal, "scope": scope})


def make_claim(formal, text, scope, kind, evidence, gives, assumptions=(), rests_on=()):
    """Card D8-2 (outside review, M7): gives has no default, so no claim reads yes because its caller left it out."""
    rec = {
        "statement": {"formal": formal, "text": text},
        "statement_id": statement_id(formal, scope),
        "scope": scope,
        "kind": kind,
        "gives": gives,
        "evidence": evidence,
        "assumptions": list(assumptions),
        "rests_on": list(rests_on),
    }
    validate_claim(rec, require_id=False)
    rec["id"] = sha256_of_obj(rec)
    return rec


def validate_claim(rec, require_id=True):
    check_no_floats(rec)
    for key in ("statement", "statement_id", "scope", "kind", "gives", "evidence",
                "assumptions", "rests_on"):
        if key not in rec:
            raise ClaimError("missing field " + key)
    st = rec["statement"]
    if not isinstance(st, dict) or set(st) != {"formal", "text"}:
        raise ClaimError("statement must have exactly formal and text")
    if not isinstance(st["formal"], dict) or not isinstance(st["text"], str):
        raise ClaimError("bad statement")
    if rec["kind"] not in KINDS:
        raise ClaimError("bad kind " + repr(rec["kind"]))
    if rec["gives"] not in GIVES:
        raise ClaimError("bad gives " + repr(rec["gives"]))
    ev = rec["evidence"]
    if not isinstance(ev, dict) or any(k not in ev for k in EVIDENCE_KEYS):
        raise ClaimError("evidence must name " + ", ".join(EVIDENCE_KEYS))
    if rec["gives"] == "unknown" and not ev.get("stop"):
        raise ClaimError("an unknown result must name its stop")
    if rec["kind"] == "conjecture" and rec["gives"] != "unknown":       # card D8-2 (outside review, M7)
        raise ClaimError("a conjecture gives unknown, never " + rec["gives"] + ": it is no evidence for or against")
    if rec["kind"] == "proof":
        bound, reviewed, reviews = ev.get("bound"), ev.get("reviewed"), ev.get("review_sha256")
        if (not ev.get("review") or not isinstance(bound, dict) or not isinstance(reviewed, dict) or not reviewed
                or not isinstance(reviews, dict) or not reviews):
            raise ClaimError("a proof must name its review, the SHA-256 of each review file, and the bound and "
                             "reviewed SHA-256 of each object")
        if set(bound) != set(reviewed):
            raise ClaimError("a proof must bind the same objects as its review read")
        if not all(is_sha256(v) for d in (bound, reviewed, reviews) for v in d.values()):
            raise ClaimError("every SHA-256 of a proof must be 64 lowercase hexadecimal digits")
        if rec["gives"] == "yes" and bound != reviewed:
            raise ClaimError("a proof gives yes only while its review binds the exact bytes it names")
        if rec["gives"] == "no":
            raise ClaimError("a proof gives yes or unknown, never no")
    if not isinstance(rec["scope"], str) or not rec["scope"]:
        raise ClaimError("scope must be a non-empty string")
    if rec["statement_id"] != statement_id(st["formal"], rec["scope"]):
        raise ClaimError("statement_id does not match statement and scope")
    if not all(isinstance(a, str) for a in rec["assumptions"]):
        raise ClaimError("assumptions must be names")
    if not all(isinstance(a, str) for a in rec["rests_on"]):
        raise ClaimError("rests_on must be claim ids")
    if require_id:
        body = {k: v for k, v in rec.items() if k != "id"}
        if rec.get("id") != sha256_of_obj(body):
            raise ClaimError("id does not match content")


class Store:
    """Append-only claim store backed by a JSONL file. Card S1: `prior` names earlier store files, read first and
    never written, so that one store may span several files read in order (Track A's results/claims.jsonl, then
    results/claims/<stage>.jsonl for each later stage); appends go to `path` only."""

    def __init__(self, path, fresh=False, prior=()):
        self.path = path
        if fresh and exists(path):              # card S1-R4: through util, which records the answer
            os.remove(path)
        self.records = []
        for p in list(prior) + [path]:
            if exists(p):
                self.records.extend(load(p))
        self.ids = {r["id"] for r in self.records}
        if len(self.ids) != len(self.records):
            raise ClaimError("duplicate claim id across the store files")

    def append(self, rec):
        validate_claim(rec)
        if rec["id"] in self.ids:
            raise ClaimError("duplicate claim id " + rec["id"])
        for dep in rec["rests_on"]:
            if dep not in self.ids:
                raise ClaimError("rests_on names a claim not yet in the store: " + dep)
        append_text(self.path, canonical_json(rec) + "\n")     # card S1-R3: all file access through util
        self.records.append(rec)
        self.ids.add(rec["id"])
        return rec["id"]


def load(path):
    return load_lines(read_lines(path))


def load_lines(lines):
    """Card S1-R6: the claims of a store file's lines (text, as util.read_lines gives them), as load reads a file."""
    out = []
    for n, line in enumerate(lines, 1):
        if not line.strip():
            continue
        rec = loads_strict(line)
        try:
            validate_claim(rec)
        except ClaimError as exc:
            raise ClaimError("line " + str(n) + ": " + str(exc))
        out.append(rec)
    return out
