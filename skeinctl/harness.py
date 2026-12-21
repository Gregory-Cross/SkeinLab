"""The harness: runs a controller on an instance inside explicit budgets, keeps an append-only log, compares
controllers on an instance set, and runs a held-out split under skeinlab.holdout's one-look protocol.

Words (see the package docstring for the rest):
- budget: {"per_action": {unit: cap}, "per_run": {unit: cap}, "check_per_action": {"check": cap},
  "max_actions": N}. Every unit a test counts needs a cap in both maps (core.Meter refuses a unit without one).
  An action runs under min(per-action cap, what is left of the run cap). A test that reaches a cap returns
  unknown; a run whose run cap or action count is used up ends with status "budget: ...". Nothing reached by
  budget is ever read as no: the reading of an atom is excluded, witnessed or unknown.
- charge: what the meters counted, by unit, for the proposer ("charge") and apart from it for the checker
  ("check_charge"). Wall time ("wall_ns", integer nanoseconds) is logged beside each action and enters neither
  the history, nor a controller's input, nor the digest.
- history: the list of observations (core.read_history reads it); a controller sees it and the public
  description, nothing else. It sees copies (card 0023, SkeinRev card 0033 F1): its own copy of the public
  description, made once per run, and a copy of each observation, made once when the observation is recorded.
  So nothing a controller writes reaches the fact base, the log, the digest or the summary; a write into its
  copies changes only what it sees itself later. digest: SHA-256 of the canonical JSON of the history: equal
  digests mean the same run, clock aside.
- log: a JSONL file, one canonical JSON object per line, written only by appending (skeinlab.util.append_text).
  Each line carries seq (1, 2, ...) and prev, the SHA-256 of the previous line's text ("" for the first), so a
  changed, dropped or reordered line is detected by read_log.
- replay: with certificates "full" the log holds every certificate, and replay rebuilds the fact base from the
  log alone with the kind's checker and the core's rules, no proposer involved.
- held-out split: instances that do not exist until one logged look (skeinlab.holdout.HeldOut). heldout first
  appends a "frozen" line per controller (its ident and the budget; the line's query id is the SHA-256 of that
  record), then takes the look with those ids as the frozen queries, then runs. HeldOut refuses a look whose
  queries were not frozen and any second look at the split.
"""
import copy
import time

from skeinlab.util import append_text, canonical_json, exists, loads_strict, read_lines, sha256_hex, sha256_of_obj

from .core import BudgetHit, FactBase, Meter, OUTCOMES, refused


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
        rec = dict(event, seq=len(self.events) + 1, prev=self.prev)
        text = canonical_json(rec)
        if self.path is not None:
            append_text(self.path, text + "\n")
        self.prev = sha256_hex(text)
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


def _size(facts):
    """Card 0023 (SkeinRev card 0032, N3): the sizes of the fact base's four records. Only FactBase.add and derive
    grow them, so a change across a proposer's call means the proposer wrote the fact base. An in-place change of
    a stored claim keeps the sizes and is not detected; a read-only view would be the stronger guard."""
    return len(facts.order), len(facts.claims), len(facts.how), len(facts.levels)


def run(kind, inst, controller, budget, log=None, certificates="digest", split=None):
    """One run. Returns {"summary", "history", "facts"}. certificates: "digest" logs each certificate's SHA-256,
    "full" the certificate too (needed by replay)."""
    check_budget(budget)
    if certificates not in ("digest", "full"):
        raise ValueError("certificates is digest or full")
    log = Log() if log is None else log
    public = kind.describe(inst)
    shown_public = copy.deepcopy(public)                # what the controller gets (F1): never the harness's own
    facts = FactBase(kind, inst)
    history, shown, spent, check_spent, refusals = [], [], {}, {}, 0
    log.append({"event": "start", "instance": public["id"], "kind": public["kind"], "controller": controller.ident,
                "budget": budget, "certificates": certificates, "split": split})
    while True:
        if len(history) >= budget["max_actions"]:
            status = "budget: actions"
            break
        used_up = sorted(u for u, cap in budget["per_run"].items() if spent.get(u, 0) >= cap)
        if used_up:
            status = "budget: " + used_up[0]
            break
        action = controller(shown_public, tuple(shown))
        if action is None:
            status = "stopped"
            break
        test, target = action
        meter = Meter({u: min(cap, budget["per_run"][u] - spent.get(u, 0)) for u, cap in budget["per_action"].items()})
        cmeter = Meter(budget["check_per_action"])
        t0 = time.perf_counter_ns()
        size = _size(facts)
        res = kind.run(inst, test, target, facts, meter)
        if _size(facts) != size:
            raise ValueError("the test " + str(test) + " wrote the fact base; a proposer only reads it")
        outcome, stop = res["outcome"], res["stop"]
        if outcome not in OUTCOMES or (outcome != "yes" and res["claims"]):
            raise ValueError("a test returns yes, no or unknown, and claims only with yes")
        accepted, certs = [], []
        try:
            for claim, cert in res["claims"]:
                got = facts.add(claim, cert, cmeter)
                if refused(got):
                    outcome, stop = "unknown", "refused: " + got.reason
                    refusals += 1
                else:
                    accepted.append(got)
                    certs.append(cert)
        except BudgetHit as hit:
            outcome, stop = "unknown", "budget: " + hit.unit
        if outcome == "yes" and len(accepted) != len(res["claims"]):
            outcome = "unknown"
        derived = facts.close()
        wall = time.perf_counter_ns() - t0
        obs = {"seq": len(history) + 1, "test": test, "target": target, "outcome": outcome, "stop": stop,
               "claims": [facts.claims[i] for i in accepted], "derived": [facts.claims[i] for i in derived],
               "evidence": copy.deepcopy(res["evidence"]), "charge": dict(meter.spent),
               "check_charge": dict(cmeter.spent)}
        history.append(obs)
        shown.append(copy.deepcopy(obs))                # the controller's copy (F1): obs holds stored claims
        entry = dict(obs, event="action", wall_ns=wall,
                     certificate_sha256=[sha256_of_obj(c) for c in certs],
                     derived_how=[{k: facts.how[i][k] for k in ("rule", "premises", "params")} for i in derived])
        if certificates == "full":
            entry["certificates"] = certs
        log.append(entry)
        _add(spent, meter.spent)
        _add(check_spent, cmeter.spent)
    up, lo = facts.best_upper(), facts.best_lower()
    atoms = {a: facts.status(a) for a in public["atoms"]}
    counts = {r: sum(1 for v in atoms.values() if v == r) for r in ("excluded", "witnessed", "unknown")}
    summary = {"instance": public["id"], "controller": controller.ident, "status": status, "actions": len(history),
               "charge": spent, "check_charge": check_spent, "readings": counts, "atoms": atoms,
               "upper": None if up is None else up["value"], "lower": None if lo is None else lo["value"],
               "closed": facts.opt() is not None, "refused": refusals,
               "outcomes": {o: sum(1 for h in history if h["outcome"] == o) for o in OUTCOMES},
               "digest": sha256_of_obj(history), "split": split}
    log.append(dict(summary, event="end"))
    return {"summary": summary, "history": history, "facts": facts}


class ReplayError(ValueError):
    pass


def replay(kind, inst, events):
    """Check one run's events (from its start line to its end line, logged with certificates "full") with the
    kind's checker and the core's rules only: every claim is re-accepted from its logged certificate, every
    derived claim re-derived by its logged rule, and the end line's readings recomputed. Returns the fact base;
    ReplayError names the first event that does not check."""
    if not events or events[0]["event"] != "start" or events[-1]["event"] != "end":
        raise ReplayError("a run's events begin with its start line and end with its end line")
    if events[0]["certificates"] != "full":
        raise ReplayError("the run was logged without its certificates")
    facts = FactBase(kind, inst)
    if facts.scope != events[0]["instance"]:
        raise ReplayError("the log is about another instance")
    cap = Meter(events[0]["budget"]["check_per_action"])
    for ev in events[1:-1]:
        where = "action " + str(ev.get("seq"))
        if ev["event"] != "action" or len(ev["claims"]) != len(ev["certificates"]):
            raise ReplayError(where + " is not an action with one certificate per claim")
        for claim, cert in zip(ev["claims"], ev["certificates"]):
            got = facts.add(claim, cert, Meter(cap.caps))
            if refused(got):
                raise ReplayError(where + ": " + got.reason)
        for claim, how in zip(ev["derived"], ev["derived_how"]):
            got = facts.derive(how["rule"], how["premises"], how["params"])
            if refused(got) or got != claim["id"]:
                raise ReplayError(where + ": a derived claim does not follow by its rule")
    end = events[-1]
    atoms = {a: facts.status(a) for a in end["atoms"]}
    up, lo = facts.best_upper(), facts.best_lower()
    if (atoms != end["atoms"] or (facts.opt() is not None) != end["closed"]
            or (None if up is None else up["value"]) != end["upper"]
            or (None if lo is None else lo["value"]) != end["lower"]):
        raise ReplayError("the end line's readings do not follow from the claims")
    return facts


def compare(kind, items, controllers, budget, log=None, certificates="digest", split=None):
    """Every controller on every instance of items (pairs (key, instance)). Returns the list of
    {"key", "summary"}, controller by controller."""
    out = []
    for controller in controllers:
        for key, inst in items:
            res = run(kind, inst, controller, budget, log=log, certificates=certificates, split=split)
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

