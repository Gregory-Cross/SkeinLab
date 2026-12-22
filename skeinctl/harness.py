"""The harness: runs a controller on an instance inside explicit budgets, keeps an append-only log, compares
controllers on an instance set, and runs a held-out split under skeinlab.holdout's one-look protocol.

Words (see the package docstring for the rest):
- budget: {"per_action": {unit: cap}, "per_run": {unit: cap}, "check_per_action": {"check": cap},
  "max_actions": N}. Every unit a test counts needs a cap in both maps (core.Meter refuses a unit without one).
  An action runs under min(per-action cap, what is left of the run cap). A test that reaches a cap returns
  unknown; a run whose run cap or action count is used up ends with status "budget: ...". Nothing reached by
  budget is ever read as no: the reading of an atom is excluded, witnessed or unknown.
- charge: what the meters counted, by unit, for the proposer ("charge") and apart from it for the record kind's
  tests ("check_charge"). Wall time ("wall_ns", integer nanoseconds) is logged beside each action and enters neither
  the history, nor a controller's input, nor the digest. No record holds a charge.
- history: the list of observations (facts.read_history reads it); a controller sees it and the public
  description, nothing else. An observation lists the records its test gave and those derived after it, each as
  {"id", "stmt"}. digest: SHA-256 of the canonical JSON of the history: equal digests mean the same run, clock aside.
- own copies (card 0026, SkeinRev card 0037 F1; cards 0028, 0029): run never reads again an object that a
  controller or a proposer holds. The public description and each observation are copied once for the controller;
  its ident and its actions and the budget (which the caller may have given the controller too) are copied when they
  come in; a proposer's records are admitted from their canonical text (SPEC 3.4, A1), so a record or certificate is
  checked as the log shows it, and its evidence is copied; a proposer reads its own copy of the action and a
  facts.FactView, which holds texts and nothing that leads to the fact base, its store or a kind. So whatever a
  controller does to the objects it was given or gave, by a plain write (which raises: they are read-only records),
  heapq or a base-class call, changes only what that controller reads next. Three things stay shared with the
  proposers: the kind (run is a method of it; the trusted part is its record kind, which the store holds), the
  instance, which must be immutable (facts.ProblemKind), and an action's meter, until its charge is recorded.
- log: a JSONL file, one canonical JSON object per line, written only by appending (skeinlab.util.append_text).
  Each line carries seq (1, 2, ...) and prev, the SHA-256 of the previous line's text ("" for the first), so a
  changed, dropped or reordered line is detected by read_log. Log.events holds each line read back from its text.
  The start line holds the record log's header and instance line (SPEC 9.2) as texts; with certificates "full"
  each action line holds the texts of the records admitted in it, in order. record_log reads them back out.
- record log and replay (SPEC 9.2, 9.3): record_log(events) gives the lines of one run's record log: the header,
  the instance line, then every record text in the order of admission. skeinctl/replay.py replays such a log in a
  fresh process; that replay, not anything in this process, is what makes the records evidence.
- held-out split: instances that do not exist until one logged look (skeinlab.holdout.HeldOut). heldout first
  appends a "frozen" line per controller (its ident and the budget; the line's query id is the SHA-256 of that
  record), then takes the look with those ids as the frozen queries, then runs. HeldOut refuses a look whose
  queries were not frozen and any second look at the split.
"""
import hashlib
import os
import sys
import time

from skeinlab.util import append_text, canonical_json, exists, loads_strict, read_lines, sha256_hex, sha256_of_obj

from . import core
from .core import BudgetHit, Meter, refused
from .facts import FactBase
from .readonly import read_only

OUTCOMES = ("yes", "no", "unknown")
LOG_FORMAT = "skeinctl-record-log-1"


class LogError(ValueError):
    pass


def read_log(path):
    """The events of a log file, after checking seq and the prev chain of every line."""
    events, prev = [], ""
    if path is None or not exists(path):
        return events
    for n, line in enumerate(read_lines(path), 1):
        text = line.rstrip("\n")
        rec = loads_strict(text)
        if rec.get("seq") != n or rec.get("prev") != prev or canonical_json(rec) != text:
            raise LogError("line " + str(n) + " of " + path + " breaks the chain")
        prev = sha256_hex(text)
        events.append(rec)
    return events


class Log:
    """An append-only log. path None keeps the events in memory only."""

    def __init__(self, path=None):
        self.path = path
        self.events = read_log(path)
        self.prev = sha256_hex(canonical_json(self.events[-1])) if self.events else ""

    def append(self, event):
        text = canonical_json(dict(event, seq=len(self.events) + 1, prev=self.prev))
        if self.path is not None:
            append_text(self.path, text + "\n")
        self.prev = sha256_hex(text)
        rec = loads_strict(text)                        # what the line says: shares nothing with event (card 0026)
        self.events.append(rec)
        return rec


def check_budget(budget):
    if set(budget) != {"per_action", "per_run", "check_per_action", "max_actions"}:
        raise ValueError("a budget has exactly per_action, per_run, check_per_action and max_actions")
    for key in ("per_action", "per_run", "check_per_action"):
        if any(type(v) is not int or v < 0 for v in budget[key].values()):
            raise ValueError("caps are non-negative integers")
    if set(budget["per_action"]) != set(budget["per_run"]) or "check" not in budget["check_per_action"]:
        raise ValueError("per_action and per_run cap the same units, and check_per_action caps the unit check")
    if type(budget["max_actions"]) is not int or budget["max_actions"] < 0:
        raise ValueError("max_actions is a non-negative integer")


def _add(total, part):
    for unit, k in part.items():
        total[unit] = total.get(unit, 0) + k


def _count(atoms):
    return {r: sum(1 for v in atoms.values() if v == r) for r in ("excluded", "witnessed", "unknown")}


_CODE = {}


def code_hashes(kind):
    """{path relative to the repository: SHA-256 of its bytes} for the core, the record kind's module and the
    repository modules that module holds: what the header of a record log names (information only, SPEC 9.2)."""
    rk = type(kind.record_kind).__module__
    if rk not in _CODE:
        root = os.path.dirname(os.path.dirname(os.path.abspath(core.__file__)))
        mods = [core, sys.modules[rk]] + [m for m in vars(sys.modules[rk]).values()
                                           if type(m) is type(core) and getattr(m, "__file__", None)
                                           and os.path.abspath(m.__file__).startswith(root + os.sep)]
        out = {}
        for m in mods:
            path = os.path.abspath(m.__file__)
            with open(path, "rb") as f:
                out[os.path.relpath(path, root).replace(os.sep, "/")] = hashlib.sha256(f.read()).hexdigest()
        _CODE[rk] = out
    return dict(_CODE[rk])


def run(kind, inst, controller, budget, log=None, certificates="digest", split=None, cache=None):
    """One run. Returns {"summary", "history", "facts"}. certificates: "digest" logs each record's id and statement
    (the id is the hash of the whole record, certificate included), "full" each record's text too (needed by the
    record log and its replay). cache: a core.Cache for the record kind's tests, which runs on one instance in one
    process may share (a hit is charged as the computation; SPEC 9.4); None gives the run its own; False, none (to
    compare runs with the cache and without it).

    What stops a run with ValueError, beyond a malformed budget or result: at the end, a stored record whose text
    no longer hashes to its id (a tripwire for trusted code: nothing a proposer is given leads to the store), or an
    instance whose description changed. core.Inconsistent stops it at once."""
    check_budget(budget)
    if certificates not in ("digest", "full"):
        raise ValueError("certificates is digest or full")
    log = Log() if log is None else log
    budget = read_only(budget, anew=True)               # own copies (card 0026; the module docstring says why)
    public = read_only(kind.describe(inst), anew=True)
    their_public, their_history = read_only(public, anew=True), []      # the controller's
    ident = read_only(controller.ident, anew=True)      # once (C1): the start line and the summary agree
    facts = FactBase(kind, inst, cache=core.Cache() if cache is None else (None if cache is False else cache))
    if facts.scope != public["id"]:
        raise ValueError("the record kind's scope is not the instance's id")
    history, spent, check_spent, refusals = [], {}, {}, 0
    header = core.header_line(loads_strict(canonical_json(       # plain values: read-only records are subclasses
        {"format": LOG_FORMAT, "kind": kind.record_kind.name, "code": code_hashes(kind), "controller": ident,
         "budget": budget, "split": split})))
    log.append({"event": "start", "instance": public["id"], "kind": public["kind"], "controller": ident,
                "budget": budget, "certificates": certificates, "split": split, "header": header,
                "instance_line": facts.store.instance_line(facts.scope)})
    while True:
        if len(history) >= budget["max_actions"]:
            status = "budget: actions"
            break
        used_up = sorted(u for u, cap in budget["per_run"].items() if spent.get(u, 0) >= cap)
        if used_up:
            status = "budget: " + used_up[0]
            break
        action = controller(their_public, tuple(their_history))
        if action is None:
            status = "stopped"
            break
        test, target = read_only(action, anew=True)     # C1: what is recorded is what was asked
        meter = Meter({u: min(cap, budget["per_run"][u] - spent.get(u, 0)) for u, cap in budget["per_action"].items()})
        cmeter = Meter(budget["check_per_action"])
        before = len(facts)
        t0 = time.perf_counter_ns()
        res = kind.run(inst, *read_only((test, target), anew=True), facts.view(), meter)
        outcome, stop = res["outcome"], res["stop"]
        if outcome not in OUTCOMES or (outcome != "yes" and res["records"]):
            raise ValueError("a test returns yes, no or unknown, and records only with yes")
        proposed, accepted = list(res["records"]), []
        try:
            for rec in proposed:
                got = facts.add(rec, cmeter)
                if refused(got):
                    outcome, stop = "unknown", "refused: " + got.reason
                    refusals += 1
                else:
                    accepted.append(got)
        except BudgetHit as hit:
            outcome, stop = "unknown", "budget: " + hit.unit
        if outcome == "yes" and len(accepted) != len(proposed):
            outcome = "unknown"
        derived = facts.close()
        wall = time.perf_counter_ns() - t0
        obs = read_only({"seq": len(history) + 1, "test": test, "target": target, "outcome": outcome, "stop": stop,
                         "records": [{"id": i, "stmt": facts.statement(i)} for i in accepted],
                         "derived": [{"id": i, "stmt": facts.statement(i)} for i in derived],
                         "evidence": res["evidence"], "charge": meter.spent, "check_charge": cmeter.spent}, anew=True)
        history.append(obs)
        their_history.append(read_only(obs, anew=True))
        entry = dict(obs, event="action", wall_ns=wall)
        if certificates == "full":
            entry["texts"] = [facts.store.text(i) for i in facts.store.ids()[before:]]
        log.append(entry)
        _add(spent, meter.spent)
        _add(check_spent, cmeter.spent)
    changed = facts.store.verify()
    if changed:                                         # a tripwire (card 0024): nothing should have reached here
        raise ValueError("a stored record was changed in place or replaced: " + changed[0])
    if kind.describe(inst) != public:                   # card 0026 (SkeinRev card 0037, N7)
        raise ValueError("the instance changed during the run: a kind's instance must be immutable")
    r = facts.readings()
    atoms = {a: r.status(a) for a in public["atoms"]}
    summary = {"instance": public["id"], "controller": ident, "status": status, "actions": len(history),
               "charge": spent, "check_charge": check_spent, "readings": _count(atoms), "atoms": atoms,
               "upper": None if r.upper is None else str(r.upper[0]),
               "lower": None if r.lower is None else str(r.lower[0]),
               "closed": r.closed, "refused": refusals,
               "outcomes": {o: sum(1 for h in history if h["outcome"] == o) for o in OUTCOMES},
               "digest": sha256_of_obj(history), "split": split}
    log.append(dict(summary, event="end"))
    return {"summary": summary, "history": history, "facts": facts}


def record_log(events):
    """The lines of one run's record log (SPEC 9.2), from its events (start line to end line, logged with
    certificates "full"): the header, the instance line, then every record text in the order of admission."""
    if not events or events[0]["event"] != "start" or events[-1]["event"] != "end":
        raise LogError("a run's events begin with its start line and end with its end line")
    if events[0]["certificates"] != "full":
        raise LogError("the run was logged without its records")
    lines = [events[0]["header"], events[0]["instance_line"]]
    for ev in events[1:-1]:
        if ev["event"] != "action":
            raise LogError("action " + str(ev.get("seq")) + " is not an action")
        lines += ev["texts"]
    return lines


def compare(kind, items, controllers, budget, log=None, certificates="digest", split=None):
    """Every controller on every instance of items (pairs (key, instance)). Returns the list of
    {"key", "summary"}, controller by controller. The budget and the lists of items and of controllers are
    read once, before the first run (SkeinRev card 0039, N1; card 0028): a controller may hold the caller's own, and a
    write to them must not change a later run, its own or another's. The runs on one instance share one check cache
    (SPEC 9.4: verdicts and charges are those without it)."""
    budget, items, controllers = read_only(budget, anew=True), list(items), list(controllers)
    caches = [core.Cache() for _ in items]
    out = []
    for controller in controllers:
        for (key, inst), cache in zip(items, caches):
            res = run(kind, inst, controller, budget, log=log, certificates=certificates, split=split, cache=cache)
            out.append({"key": key, "summary": res["summary"]})
    return out


def tabulate(results):
    """Totals per controller (in order of first appearance): instances, closed, the three readings, actions,
    outcomes, refusals, and charge by unit."""
    rows = {}
    for r in results:
        s = r["summary"]
        name = canonical_json(s["controller"])
        row = rows.setdefault(name, {"controller": s["controller"], "instances": 0, "closed": 0, "actions": 0,
                                     "refused": 0, "readings": {}, "outcomes": {}, "charge": {}, "check_charge": {},
                                     "statuses": {}})
        row["instances"] += 1
        row["closed"] += 1 if s["closed"] else 0
        row["actions"] += s["actions"]
        row["refused"] += s["refused"]
        _add(row["readings"], s["readings"])
        _add(row["outcomes"], s["outcomes"])
        _add(row["charge"], s["charge"])
        _add(row["check_charge"], s["check_charge"])
        _add(row["statuses"], {s["status"]: 1})
    return list(rows.values())


def query_id(kind, controller, budget):
    return "query:" + sha256_of_obj({"kind": kind.name, "controller": controller.ident, "budget": budget})


def heldout(kind, make_split, controllers, budget, log, certificates="digest"):
    """The held-out protocol. make_split(frozen_ids) returns a skeinlab.holdout.HeldOut whose items, pairs
    (key, instance), do not exist before its look, built over the given set of frozen ids. Each controller with
    the budget is frozen in the log first; then the one look; then every run. Returns (split id, results)."""
    check_budget(budget)
    budget, controllers = read_only(budget, anew=True), list(controllers)       # what is frozen is what runs (card 0028)
    ids = set()
    for controller in controllers:
        qid = query_id(kind, controller, budget)
        log.append({"event": "frozen", "query": qid, "kind": kind.name, "controller": controller.ident,
                    "budget": budget})
        ids.add(qid)
    split = make_split(ids)
    items = split.look(sorted(ids))
    log.append({"event": "look", "split": split.split_id, "queries": sorted(ids), "size": len(items)})
    return split.split_id, compare(kind, items, controllers, budget, log=log, certificates=certificates,
                                   split=split.split_id)
