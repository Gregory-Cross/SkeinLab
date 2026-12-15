"""The claim store (PLAN.md section 5).

A claim is a JSON object with these fields:
  statement     {"formal": <structured object>, "text": <readable sentence>}
  statement_id  "stmt:" + SHA-256 of canonical JSON of {"formal", "scope"}; claims with the
                same statement_id are pieces of evidence for one statement
  scope         a census id or an instance id
  kind          one of KINDS (no scores, no ranks)
  gives         "yes" (evidence for), "no" (evidence against) or "unknown" (the run stopped,
                e.g. at its budget; evidence["stop"] then names why)
  evidence      {"code_version", "command", "inputs", "outputs", "checker", ...}
  assumptions   names (statement ids or free names) the evidence used and did not discharge
  rests_on      ids of claims this claim depends on
  id            SHA-256 of canonical JSON of all the other fields

The store is results/claims.jsonl: one canonical JSON object per line, append-only. Loading
uses util.loads_strict, which raises on any float, and recomputes every id.
"""
import os

from .util import canonical_json, check_no_floats, loads_strict, sha256_of_obj

KINDS = ("computed", "enumerated-with-coverage", "conjecture", "observation", "estimate")
GIVES = ("yes", "no", "unknown")
EVIDENCE_KEYS = ("code_version", "command", "inputs", "outputs", "checker")


class ClaimError(ValueError):
    pass


def statement_id(formal, scope):
    return "stmt:" + sha256_of_obj({"formal": formal, "scope": scope})


def make_claim(formal, text, scope, kind, evidence, gives="yes", assumptions=(), rests_on=()):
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
    """Append-only claim store backed by a JSONL file."""

    def __init__(self, path, fresh=False):
        self.path = path
        if fresh and os.path.exists(path):
            os.remove(path)
        self.records = load(path) if os.path.exists(path) else []
        self.ids = {r["id"] for r in self.records}

    def append(self, rec):
        validate_claim(rec)
        if rec["id"] in self.ids:
            raise ClaimError("duplicate claim id " + rec["id"])
        for dep in rec["rests_on"]:
            if dep not in self.ids:
                raise ClaimError("rests_on names a claim not yet in the store: " + dep)
        parent = os.path.dirname(self.path)
        if parent:
            os.makedirs(parent, exist_ok=True)
        with open(self.path, "a", encoding="utf-8", newline="\n") as fh:
            fh.write(canonical_json(rec) + "\n")
        self.records.append(rec)
        self.ids.add(rec["id"])
        return rec["id"]


def load(path):
    out = []
    with open(path, "r", encoding="utf-8", newline="") as fh:
        for n, line in enumerate(fh, 1):
            if not line.strip():
                continue
            rec = loads_strict(line)
            try:
                validate_claim(rec)
            except ClaimError as exc:
                raise ClaimError("line " + str(n) + ": " + str(exc))
            out.append(rec)
    return out
