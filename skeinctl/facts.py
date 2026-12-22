"""The run layer (card 0003 of Claude SkeinB2): what turns a run's actions into records of the core. It holds the
problem interface, one instance's fact base (a core.Store) with the derivations D1 to D5 and step R of SPEC 10.3,
the view a proposer is given, and the readings a controller may compute from the history. Nothing here is trusted:
every record it makes is admitted by the core, which refuses what its rule does not prove.

Words (the package docstring and core's have the rest):
- excluded(a), witnessed(a), upper, lower, closed: the readings of core.Readings (SPEC 9.5).
- a through record: Cnt[a+ meet X- ; hi = h] <= 0 for one atom a (the old through(a, h + 1)); of level label when X
  is not empty: it speaks only of the solutions that avoid X.
- a lower record of level label: Cnt[X- ; hi = h] <= 0 with X not empty.
- step R (SPEC 10.3): from the records excluded(x) for each x in X, a record rho = Cnt[Gamma meet X- ; p] <= 0 with
  no x in Gamma, and a predicate q with opt = 0 and q => p, the record Cnt[Gamma ; q] <= 0: each excluded(x_i)
  weakened to Gamma, x_1..x_(i-1) out, x_i in, and q; rho weakened to q; then SUM over CHAIN with the literals
  ["out", x_1], .., ["out", x_k]. A statement already in the store is not made again.
"""
from skeinlab.util import canonical_json

from . import core

TOUR = "test:TOUR"


class ProblemKind:
    """What a problem kind supplies to a run. The core relies on its record kind and on nothing else it returns. An
    instance must be immutable: a proposer and the record kind read the same one (card 0026, SkeinRev card 0037 N7);
    harness.run raises at the end if describe(inst) no longer says what it said at the start.

    record_kind: the trusted record kind (decode, scope, atoms, tests), e.g. tsp_check.KIND.
    value(inst) -> the instance as a value of SPEC 3.1, the instance line's "instance". Its scope is the instance id.
    describe(inst) -> dict with "kind" (name), "id" (the instance's id), "atoms" (the list of atom names), "tests" (a
        list of test descriptions: name, target "atom" or "instance", the statements it proposes, precondition,
        units, whether no is possible, the certificate's trust level) and "data" (the instance as JSON).
    check_solution(inst, sol) -> (value, atoms of the solution) or a refusal; trusted.
    run(inst, test, target, view, meter) -> {"outcome", "stop", "records", "evidence"}. A proposer: nothing it
        returns is relied on. It reads a FactView, which holds texts and the scope and nothing else (card 0024,
        0026, 0028: no fact base, no store, no kind), and counts its work on the meter, which raises BudgetHit at a
        cap.
    encode(inst) -> the instance as a JSON value (for the hold-out log).
    """
    name = None
    record_kind = None

    def value(self, inst):
        raise NotImplementedError

    def describe(self, inst):
        raise NotImplementedError

    def check_solution(self, inst, sol):
        raise NotImplementedError

    def run(self, inst, test, target, view, meter):
        raise NotImplementedError

    def encode(self, inst):
        raise NotImplementedError


class FactBase:
    """The records of one instance, in a core.Store, in the order they were admitted. A record enters by add (a
    proposer's, admitted by its test) or by close (derived by the rules WEAKEN, OPTSUB, SUM). add does not admit a
    record whose statement is already stored, as the core before the move did not check a claim already stored: the
    check charges stay those of the old core (SPEC section 11, check 5), and admitting it would add nothing."""

    def __init__(self, kind, inst, cache=None):
        self.kind, self.inst = kind, inst
        rk = kind.record_kind
        self.store = core.Store([rk], cache=cache)
        scope = self.store.register(rk.name, kind.value(inst))
        if core.refused(scope):
            raise ValueError("the instance is refused: " + scope.reason)
        self.scope, self.kind_name = scope, rk.name

    def __len__(self):
        return len(self.store)

    def add(self, record, meter=None):
        """A proposer's record. Returns its id (or that of the record already stored with its statement), or a
        refusal. A BudgetHit raised by its test is passed on."""
        text = core.statement_text(record.get("stmt")) if type(record) is dict else None
        if text is not None:
            known = self.store.find(text)
            if known is not None:
                return known
        return self.store.admit(record, meter)

    def readings(self):
        return self.store.readings(self.scope)

    def status(self, atom):
        return self.readings().status(atom)

    def statement(self, i):
        return self.store.statement(i)

    def view(self):
        """What a proposer is given: the record texts and the scope, nothing that leads back here."""
        return FactView(self.scope, [self.store.text(i) for i in self.store.ids()])

    # ---- derivations (SPEC 10.3)

    def _stmt(self, ctx, pred, op, N):
        return core.statement(self.kind_name, self.scope, ctx, pred, op, N)

    def _derive(self, st, rule, inputs, params=None):
        known = self.store.find(core.canon(st))
        if known is not None:
            return known
        got = self.store.admit(core.make_record(st, rule, params, inputs))
        if core.refused(got):
            raise ValueError("a derivation of the run layer was refused (" + got.reason + "): a fault here")
        return got

    def _step_r(self, gamma, rho, q, excluded):
        """Step R: Cnt[gamma ; q] <= 0 from rho = Cnt[gamma meet X- ; p] <= 0 and excluded(x) for x in X."""
        st = self.store.statement(rho)
        xs = [x for x in st["ctx"]["out"] if x not in gamma["out"]]
        if any(x not in excluded for x in xs) or any(x in gamma["in"] for x in xs):
            return None
        inputs = []
        for i, x in enumerate(xs):
            ctx = core.context(gamma["in"] + [x], gamma["out"] + xs[:i])
            inputs.append(self._derive(self._stmt(ctx, q, "<=", 0), "WEAKEN", [excluded[x]]))
        if core.same(st["pred"], q):
            inputs.append(rho)
        else:
            inputs.append(self._derive(self._stmt(st["ctx"], q, "<=", 0), "WEAKEN", [rho]))
        return self._derive(self._stmt(gamma, q, "<=", 0), "SUM", inputs,
                            {"cover": "CHAIN", "cp": {"lits": [["out", x] for x in xs]}})

    def close(self):
        """Derive until nothing new follows (the staircase: an improved upper bound turns stored bounds into labels
        at no test's cost). D1, D2: excluded(a) from a through record with h >= upper. D4: every lower record of level
        label is carried to the root by step R. D5: once closed, witnessed(a) for every atom a in of a record
        Cnt[Gamma ; hi = upper] >= N, N >= 1 (a TOUR record; for the table problem a solution stated with its other
        atoms out): one OPTSUB, which carries the count from Gamma to a+ since Gamma refines a+. Returns the ids of the
        new records, in order; raises core.Inconsistent on a contradiction."""
        start = len(self.store)
        while True:
            before = len(self.store)
            ids = self.store.ids()
            stmts = [(i, self.store.statement(i)) for i in ids]
            r = self.readings()
            excluded = dict(r.excluded)
            if r.upper is not None:
                u, ub = r.upper
                for i, st in stmts:
                    ctx, pred = st["ctx"], st["pred"]
                    if not (len(ctx["in"]) == 1 and set(pred) == {"hi"} and st["op"] == "<=" and st["N"] == 0):
                        continue
                    a = ctx["in"][0]
                    if pred["hi"] < u or a in excluded:
                        continue
                    opt0 = {"opt": 0}
                    if not ctx["out"]:                                      # D1
                        excluded[a] = self._derive(self._stmt(ctx, opt0, "<=", 0), "OPTSUB", [i, ub])
                    else:                                                   # D2
                        rho = self._derive(self._stmt(ctx, opt0, "<=", 0), "OPTSUB", [i, ub])
                        got = self._step_r(core.context([a]), rho, opt0, excluded)
                        if got is not None:
                            excluded[a] = got
            for i, st in stmts:                                             # D4
                ctx, pred = st["ctx"], st["pred"]
                if (not ctx["in"] and ctx["out"] and set(pred) == {"hi"} and st["op"] == "<=" and st["N"] == 0):
                    self._step_r(core.context(), i, {"hi": pred["hi"], "opt": 0}, excluded)
            r = self.readings()
            if r.closed:                                                    # D5
                u, lb = r.upper[0], r.lower[1]
                witnessed = set(r.witnessed)
                for i, st in stmts:
                    ctx, pred = st["ctx"], st["pred"]
                    if not (set(pred) == {"hi"} and pred["hi"] == u and st["op"] == ">=" and st["N"] >= 1):
                        continue
                    for a in ctx["in"]:
                        if a not in witnessed:
                            self._derive(self._stmt(core.context([a]), {"opt": 0}, ">=", 1), "OPTSUB", [i, lb])
                            witnessed.add(a)
            if len(self.store) == before:
                break
        self.readings()                                                     # raises on a contradiction
        return self.store.ids()[start:]


class FactView:
    """What a proposer sees of a fact base (cards 0024, 0026, 0028): the texts of its records, in order, and the scope.
    Every query parses the texts again, so nothing a proposer does to what it gets changes a later query, and nothing
    in the view leads to the fact base, its store or a kind: a write to the view itself is lost with it, since the
    harness makes a new view for every call."""
    __slots__ = ("_scope", "_texts")

    def __init__(self, scope, texts):
        self._scope, self._texts = scope, tuple(texts)

    @property
    def scope(self):
        return self._scope

    def records(self):
        return [core.parse(t) for t in self._texts]

    def readings(self):
        return core.Readings((r["id"], r["stmt"]) for r in self.records())

    def status(self, atom):
        return self.readings().status(atom)

    def excluded(self):
        """The atoms the records exclude one by one, in the order of their first exclusion."""
        recs = self.records()
        r = core.Readings((x["id"], x["stmt"]) for x in recs)
        where = {x["id"]: k for k, x in enumerate(recs)}
        return sorted(r.excluded, key=lambda a: where[r.excluded[a]])

    def best_tour(self):
        """(h, tour) of the first TOUR record with the least h, or None."""
        best = None
        for r in self.records():
            if r["rule"] == TOUR and (best is None or r["stmt"]["pred"]["hi"] < best[0]):
                best = (r["stmt"]["pred"]["hi"], list(r["cert"]["tour"]))
        return best


def read_history(public, history):
    """What a controller may compute from the history alone: {"status": {atom: reading}, "upper", "lower" (integers
    or None), "closed", "tried": the set of (test, target) pairs already run}. The records of an observation are
    pairs {"id", "stmt"}; a contradiction raises core.Inconsistent, as it did in the run."""
    pairs, tried = [], set()
    for obs in history:
        tried.add((obs["test"], obs["target"]))
        pairs += [(x["id"], core.parse(canonical_json(x["stmt"])))        # plain values: the history is read-only
                  for x in list(obs["records"]) + list(obs["derived"])]
    r = core.Readings(pairs)
    status = {a: r.status(a) for a in public["atoms"]}
    return {"status": status, "upper": None if r.upper is None else r.upper[0],
            "lower": None if r.lower is None else r.lower[0], "closed": r.closed, "tried": tried}
