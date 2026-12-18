"""The status reader (PLAN.md section 5; Loom DESIGN.md section 4.5).

Status is a reading of the store, never stored. For one piece of evidence (a claim) whose
assumptions and rests_on read r_1..r_j, in this order:
  1. some r_i is no: the piece gives nothing (nothing is named as missing);
  2. otherwise some r_i is conflict: nothing, and the conflict is reported;
  3. otherwise some r_i is unknown: unknown, naming each missing one;
  4. otherwise the piece gives what it records: yes, no, or (for a run stopped at its budget)
     unknown naming the stop. A piece of kind "estimate" always gives unknown: an estimate
     licenses nothing (D:2281), even if it was recorded with gives = yes.
For one statement with several pieces: yes and no from different pieces is a conflict; a yes
with no no is yes; a no with no yes is no; otherwise unknown, with what each piece is missing.
A statement with no evidence reads unknown, naming itself.

Grounded support: following a chain that comes back to a statement already on the chain
supplies nothing from that route (unknown, the unresolved statement named), never no.

assumptions are names: a name that is a statement id in the store is read; any other name is
missing. rests_on are claim ids: each is read through its statement (so a conflict on that
statement blocks every claim resting on it); an id not in the store is missing.

Live reading (card S1-R5; Claude A's lean on what a yes certifies). A stored claim is history: it
records what the run that wrote it found. The reader may be handed `stale`, a map from claim ids to
a reason, for the claims that would not be written the same way now (run_all.live_stale: a proof
whose stage's code version, read files or gate entry have changed since). In step 4 such a piece
gives unknown, naming "live: <reason>"; steps 1 to 3 are unchanged, so everything resting on it
reads accordingly. With no `stale` the reading is the stored, historical one.
"""


class Reading:
    __slots__ = ("value", "missing", "conflicts", "circular")

    def __init__(self, value, missing=(), conflicts=(), circular=()):
        self.value = value
        self.missing = sorted(set(missing))
        self.conflicts = sorted(set(conflicts))
        self.circular = sorted(set(circular))

    def as_dict(self):
        return {"value": self.value, "missing": self.missing, "conflicts": self.conflicts,
                "circular": self.circular}

    def __repr__(self):
        return "Reading(" + repr(self.as_dict()) + ")"


class StatusReader:
    def __init__(self, records, stale=None):
        self.stale = dict(stale or {})
        self.by_id = {}
        self.by_statement = {}
        for rec in records:
            self.by_id[rec["id"]] = rec
            self.by_statement.setdefault(rec["statement_id"], []).append(rec)

    def read_claim(self, claim_id):
        rec = self.by_id.get(claim_id)
        if rec is None:
            return Reading("unknown", missing=["claim:" + claim_id])
        return self._read_piece(rec, (rec["statement_id"],))

    def read_statement(self, sid):
        return self._read_statement(sid, ())

    def _read_statement(self, sid, chain):
        if sid in chain:
            return Reading("unknown", circular=[sid])
        pieces = self.by_statement.get(sid)
        if not pieces:
            return Reading("unknown", missing=[sid])
        chain = chain + (sid,)
        readings = [self._read_piece(p, chain) for p in pieces]
        values = {r.value for r in readings}
        missing, conflicts, circular = [], [], []
        for r in readings:
            conflicts += r.conflicts
            if r.value == "unknown":
                missing += r.missing
                circular += r.circular
        if "yes" in values and "no" in values:
            return Reading("conflict", conflicts=conflicts + [sid])
        if "yes" in values:
            return Reading("yes", conflicts=conflicts)
        if "no" in values:
            return Reading("no", conflicts=conflicts)
        return Reading("unknown", missing=missing, conflicts=conflicts, circular=circular)

    def _read_piece(self, rec, chain):
        deps = []
        for name in rec["assumptions"]:
            deps.append(self._read_statement(name, chain))
        for cid in rec["rests_on"]:
            dep = self.by_id.get(cid)
            if dep is None:
                deps.append(Reading("unknown", missing=["claim:" + cid]))
            else:
                deps.append(self._read_statement(dep["statement_id"], chain))
        if any(d.value == "no" for d in deps):
            return Reading("nothing")
        if any(d.value == "conflict" for d in deps):
            conflicts = []
            for d in deps:
                conflicts += d.conflicts
            return Reading("nothing", conflicts=conflicts)
        if any(d.value == "unknown" for d in deps):
            missing, circular, conflicts = [], [], []
            for d in deps:
                conflicts += d.conflicts
                if d.value == "unknown":
                    missing += d.missing
                    circular += d.circular
            return Reading("unknown", missing=missing, conflicts=conflicts, circular=circular)
        if rec["id"] in self.stale:
            return Reading("unknown", missing=["live: " + str(self.stale[rec["id"]])])
        if rec["kind"] == "estimate":
            return Reading("unknown", missing=["estimate: licenses nothing (" +
                                               str(rec["evidence"].get("stop") or
                                                   rec["evidence"].get("checker_result")) + ")"])
        if rec["gives"] == "unknown":
            return Reading("unknown", missing=["stop: " + str(rec["evidence"]["stop"])])
        return Reading(rec["gives"])
