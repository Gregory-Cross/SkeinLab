"""The problem-independent core: claims, their levels (rule T), the combination rules, the fact base, the meter
and the problem interface. Nothing here knows a problem kind. The words are defined in the package docstring.

Rule T (REVIEW.md section 1.2 of the triage; proved there). Fix the family F of solutions on which every
premise of an inference speaks: all solutions when every premise is numeric with a numeric context, the optimal
solutions as soon as one premise is a label claim or rests on one. An inference that is valid for an arbitrary
set of solutions may be applied to the premises as statements about F, and its conclusion is a statement about
F. So a conclusion is numeric only if every premise is, and its context is the list of its premises.

The combination rules (RULES), each with its precondition and its proof:

- label_from_bound (C1 and the staircase C7, repaired). Premises through(B, l), of any level, and upper(u) with
  u < l. Conclusion excluded(B). Proof: an optimal s respects every true label, so if B is in atoms(s) then
  v(s) >= l > u >= OPT, which no optimal s satisfies. The number l is never turned into "Excl(B, u)" for a
  claim of level label: that is the literal rule C7, which is false (tests/test_ctl_core.py holds the
  triage's counterexample).
- optimal. Premises lower(b), of any level, and upper(u) with b = u. Conclusion opt(u). Proof: a bound on the
  solutions that respect true labels bounds every optimal solution, so b <= OPT <= u.
- witnessed. Premises opt(u) and upper(u) whose solution contains the atom a. Conclusion witnessed(a).
- partition (C2, repaired). Premises cover(B; B_1..B_m) (every solution containing B contains some B_i) and, for
  each i, a claim about a subset of B_i: all of form through, or all of form excluded. Conclusion through(B,
  min l_i), whose level is the meet of the premises' levels, or excluded(B). Proof: a solution of the family
  containing B contains some B_i, hence the subset the i-th premise is about.
- decomposition (C6, repaired). Premises product(I; I_1..I_k) (I is the independent product: its solutions are
  the tuples, its value the sum, its atoms the disjoint union, with the atom names of the parts), a claim of
  part i, and for the numeric case one lower claim of each other part. Conclusion, about I: through(B, l +
  the sum of the other parts' bounds) from through_i(B, l), or excluded(B) from excluded_i(B). Proof: a tuple
  containing B has v >= l + sum of b_j; and the optimal tuples are the tuples of optimal part solutions. The
  literal rule ("a part's exclusion at the part incumbent carries over at the global incumbent") is false; the
  two-part counterexample is in tests/test_ctl_core.py.

No rule here uses a relation between tests (JV implies MAX3, MAX3 implies X3, ...): the core knows no test.
"""
import copy
from fractions import Fraction

from skeinlab.util import sha256_of_obj

NUMERIC_FORMS = ("upper", "lower", "through", "cover", "product")
LABEL_FORMS = ("excluded", "required", "witnessed", "opt")
FORMS = NUMERIC_FORMS + LABEL_FORMS
# The forms a checked claim's context may hold: the label claims every optimal solution respects (the package
# docstring defines "respects"). witnessed(a) does not say that every optimal solution contains a (card 0023, N2).
CONTEXT_FORMS = ("excluded", "required")
OUTCOMES = ("yes", "no", "unknown")


class Refused:
    """A refusal: a checker or a rule never raises on a claim it cannot accept, it refuses it with a reason."""
    __slots__ = ("reason",)

    def __init__(self, reason):
        self.reason = reason

    def __repr__(self):
        return "Refused(" + repr(self.reason) + ")"


def refused(x):
    return isinstance(x, Refused)


class Inconsistent(RuntimeError):
    """Two checked claims contradict each other (a bound above the incumbent; an atom both excluded and
    witnessed). True claims never do, so a checker or a rule is faulty: the run must stop."""


class BudgetHit(Exception):
    def __init__(self, unit):
        Exception.__init__(self, unit)
        self.unit = unit


def qstr(x):
    """A rational as the string "p" or "p/q" (the form certificates and claims carry)."""
    return str(Fraction(x))


def qval(s):
    if type(s) is int:
        return Fraction(s)
    if not isinstance(s, str):
        raise ValueError("a rational is written as a string")
    return Fraction(s)


class Meter:
    """Counts charge by unit against explicit caps. add raises BudgetHit when a unit would pass its cap, and the
    unit then reads as used up (spent = cap: the work past the cap was not done); a unit with no cap is refused
    (every search states its bound)."""

    def __init__(self, caps):
        self.caps = dict(caps)
        self.spent = {}

    def add(self, unit, k=1):
        if unit not in self.caps:
            raise ValueError("no explicit bound for the unit " + unit)
        s = self.spent.get(unit, 0) + k
        if s > self.caps[unit]:
            self.spent[unit] = self.caps[unit]
            raise BudgetHit(unit)
        self.spent[unit] = s

    def left(self, unit):
        if unit not in self.caps:
            raise ValueError("no explicit bound for the unit " + unit)
        return max(0, self.caps[unit] - self.spent.get(unit, 0))


def make_claim(scope, form, atoms=(), value=None, context=(), parts=None):
    """A claim about the instance named scope. atoms: the atom names the claim is about (B above; the solution's
    atoms for upper). value: a rational for upper, lower, through and opt. parts: for cover the list of atom lists
    B_1..B_m, for product the list of the parts' scopes. context: ids of the claims the derivation used."""
    if form not in FORMS:
        raise ValueError("unknown claim form " + repr(form))
    body = {"scope": scope, "form": form, "atoms": sorted(set(atoms)),
            "value": None if value is None else qstr(value), "context": sorted(set(context)),
            "parts": None if parts is None else [sorted(set(p)) if form == "cover" else p for p in parts]}
    body["id"] = claim_id(body)
    return body


def claim_id(claim):
    return "claim:" + sha256_of_obj({k: claim[k] for k in ("scope", "form", "atoms", "value", "context", "parts")})


def well_formed(claim):
    """None, or the reason a record is not a claim."""
    if not isinstance(claim, dict) or set(claim) != {"scope", "form", "atoms", "value", "context", "parts", "id"}:
        return "a claim has exactly the fields scope, form, atoms, value, context, parts, id"
    if claim["form"] not in FORMS or not isinstance(claim["scope"], str):
        return "unknown form or scope"
    for key in ("atoms", "context"):
        v = claim[key]
        if not isinstance(v, list) or any(not isinstance(a, str) for a in v) or v != sorted(set(v)):
            return key + " must be a sorted list of distinct names"
    needs_value = claim["form"] in ("upper", "lower", "through", "opt")
    if needs_value != (claim["value"] is not None):
        return "value is given exactly for upper, lower, through and opt"
    if needs_value:
        try:
            if qstr(qval(claim["value"])) != claim["value"]:
                return "value is not in lowest terms"
        except (ValueError, ZeroDivisionError):
            return "value is not a rational"
    if (claim["parts"] is not None) != (claim["form"] in ("cover", "product")):
        return "parts is given exactly for cover and product"
    if claim["id"] != claim_id(claim):
        return "id does not match content"
    return None


# ---------------------------------------------------------------------------------------------------------
# The combination rules. Each takes the scope of the conclusion, the premises (claims) and parameters, and
# returns the conclusion or a refusal. Applying a rule is also how a derived claim is checked.

def _ids(premises):
    return [p["id"] for p in premises]


def rule_label_from_bound(scope, premises, params):
    if len(premises) != 2:
        return Refused("label_from_bound takes a through claim and an upper claim")
    t, u = premises
    if t["form"] != "through" or u["form"] != "upper" or t["scope"] != scope or u["scope"] != scope:
        return Refused("label_from_bound takes a through claim and an upper claim of this instance")
    if not qval(u["value"]) < qval(t["value"]):
        return Refused("the bound does not exceed the incumbent")
    return make_claim(scope, "excluded", t["atoms"], context=_ids(premises))


def rule_optimal(scope, premises, params):
    if len(premises) != 2:
        return Refused("optimal takes a lower claim and an upper claim")
    lo, u = premises
    if lo["form"] != "lower" or u["form"] != "upper" or lo["scope"] != scope or u["scope"] != scope:
        return Refused("optimal takes a lower claim and an upper claim of this instance")
    if qval(lo["value"]) > qval(u["value"]):
        raise Inconsistent("the lower bound " + lo["value"] + " exceeds the incumbent " + u["value"])
    if qval(lo["value"]) != qval(u["value"]):
        return Refused("the bound is below the incumbent")
    return make_claim(scope, "opt", value=u["value"], context=_ids(premises))


def rule_witnessed(scope, premises, params):
    if len(premises) != 2:
        return Refused("witnessed takes an opt claim and an upper claim")
    o, u = premises
    atom = (params or {}).get("atom")
    if o["form"] != "opt" or u["form"] != "upper" or o["scope"] != scope or u["scope"] != scope:
        return Refused("witnessed takes an opt claim and an upper claim of this instance")
    if qval(o["value"]) != qval(u["value"]) or atom not in u["atoms"]:
        return Refused("the solution is not optimal or does not contain the atom")
    return make_claim(scope, "witnessed", [atom], context=_ids(premises))


def rule_partition(scope, premises, params):
    if not premises or premises[0]["form"] != "cover" or any(p["scope"] != scope for p in premises):
        return Refused("partition takes a cover claim, then one claim per part, all of this instance")
    cover, rest = premises[0], premises[1:]
    if len(rest) != len(cover["parts"]):
        return Refused("partition needs exactly one claim per part")
    for part, p in zip(cover["parts"], rest):
        if not p["atoms"] or not set(p["atoms"]) <= set(part):
            return Refused("a premise is not about a nonempty subset of its part")
    forms = {p["form"] for p in rest}
    if not rest:
        return Refused("a cover with no part is not handled here")
    if forms == {"through"}:
        return make_claim(scope, "through", cover["atoms"], value=min(qval(p["value"]) for p in rest),
                          context=_ids(premises))
    if forms == {"excluded"}:
        return make_claim(scope, "excluded", cover["atoms"], context=_ids(premises))
    return Refused("the part claims must be all through or all excluded (turn bounds into labels first)")


def rule_decomposition(scope, premises, params):
    if len(premises) < 2 or premises[0]["form"] != "product" or premises[0]["scope"] != scope:
        return Refused("decomposition takes a product claim of this instance, a part's claim, then lower claims")
    prod, p, lows = premises[0], premises[1], premises[2:]
    parts = prod["parts"]
    if p["scope"] not in parts or len(set(parts)) != len(parts):
        return Refused("the claim is not about a part of the product")
    if p["form"] == "excluded":
        if lows:
            return Refused("a label carries over without bounds")
        return make_claim(scope, "excluded", p["atoms"], context=_ids(premises))
    if p["form"] != "through":
        return Refused("only through and excluded claims carry over")
    others = [s for s in parts if s != p["scope"]]
    if [q["scope"] for q in lows] != others or any(q["form"] != "lower" for q in lows):
        return Refused("the numeric case needs one lower claim of each other part, in the product's order")
    total = qval(p["value"]) + sum((qval(q["value"]) for q in lows), Fraction(0))
    return make_claim(scope, "through", p["atoms"], value=total, context=_ids(premises))


RULES = {"label_from_bound": rule_label_from_bound, "optimal": rule_optimal, "witnessed": rule_witnessed,
         "partition": rule_partition, "decomposition": rule_decomposition}


# ---------------------------------------------------------------------------------------------------------
# The problem interface

class ProblemKind:
    """What a problem kind supplies: five operations. The core relies on the stated property of each and on
    nothing else a kind returns.

    describe(inst) -> dict with "kind" (name), "id" (the instance's id, a function of its content), "atoms" (the
        list of atom names), "tests" (a list of test descriptions: name, target "atom" or "instance", claim form,
        precondition, units, whether no is possible, the certificate's trust level) and "data" (the instance as
        JSON). Relied on: the id names the content; the atom list is A.
    check_solution(inst, sol) -> (value, atoms of the solution) or a refusal. Relied on: trusted; the value is
        v(sol) recomputed from the instance.
    run(inst, test, target, facts, meter) -> {"outcome", "stop", "claims": [(claim, certificate)], "evidence"}.
        A proposer: nothing it returns is relied on. It reads the fact base and never writes it (harness.run
        raises if the fact base grew during the call; an in-place change of a stored claim is not detected); it
        counts its work on the meter, which raises BudgetHit at a cap.
    check(inst, claim, certificate, context, meter) -> None or a refusal. Relied on: trusted; it accepts only
        true claims, given that the claims of `context` (the excluded and required claims named by
        claim["context"], already in the fact base) are true. It imports no proposer.
    encode(inst) -> the instance as a JSON value (for the hold-out log and for hashing).
    """
    name = None

    def describe(self, inst):
        raise NotImplementedError

    def check_solution(self, inst, sol):
        raise NotImplementedError

    def run(self, inst, test, target, facts, meter):
        raise NotImplementedError

    def check(self, inst, claim, certificate, context, meter):
        raise NotImplementedError

    def encode(self, inst):
        raise NotImplementedError


# ---------------------------------------------------------------------------------------------------------
# The fact base

class FactBase:
    """The checked claims of one instance, in the order they were accepted. A claim enters by add (the kind's
    checker accepts its certificate) or by derive (a rule of RULES yields it from claims already accepted).

    Card 0023 (SkeinRev card 0033, F1): add stores its own copy of the claim, so the object a proposer returned,
    and may still hold, is never a stored claim; derive stores the rule's fresh object. The harness hands a
    controller copies only. A proposer that reaches into the fact base (facts.claims) and edits a stored claim in
    place is not stopped here (harness.run catches a proposer that adds claims)."""

    def __init__(self, kind, inst):
        self.kind, self.inst = kind, inst
        self.scope = kind.describe(inst)["id"]
        self.claims = {}
        self.how = {}
        self.levels = {}
        self.order = []

    def _level(self, claim, lookup):
        if claim["form"] in LABEL_FORMS:
            return "label"
        return "label" if any(lookup(i)[1] == "label" for i in claim["context"]) else "numeric"

    def _store(self, claim, how, level):
        self.claims[claim["id"]] = claim
        self.how[claim["id"]] = how
        self.levels[claim["id"]] = level
        self.order.append(claim["id"])

    def add(self, claim, certificate, meter=None):
        """A claim with the kind's certificate. Returns its id or a refusal."""
        why = well_formed(claim)
        if why is not None:
            return Refused(why)
        if claim["scope"] != self.scope:
            return Refused("the claim is about another instance")
        if claim["id"] in self.claims:
            return claim["id"]
        context = []
        for i in claim["context"]:
            if i not in self.claims or self.claims[i]["form"] not in CONTEXT_FORMS:
                return Refused("the context of a checked claim must name excluded or required claims of the fact base")
            context.append(self.claims[i])
        verdict = self.kind.check(self.inst, claim, certificate, context, meter)
        if verdict is not None:
            return verdict if refused(verdict) else Refused("the checker returned neither None nor a refusal")
        self._store(copy.deepcopy(claim), {"by": "check", "certificate": certificate},
                    self._level(claim, lambda i: (self.claims[i], self.levels[i])))
        return claim["id"]

    def derive(self, rule, premise_ids, params=None, sources=()):
        """The conclusion of RULES[rule] from claims of this fact base or of `sources` (other fact bases, for
        decomposition). Returns its id or a refusal."""
        bases = [self] + list(sources)

        def lookup(i):
            for fb in bases:
                if i in fb.claims:
                    return fb.claims[i], fb.levels[i]
            return None
        found = [lookup(i) for i in premise_ids]
        if rule not in RULES or any(f is None for f in found):
            return Refused("unknown rule, or a premise is in no fact base given")
        out = RULES[rule](self.scope, [f[0] for f in found], params)
        if refused(out):
            return out
        if out["id"] not in self.claims:
            self._store(out, {"by": "rule", "rule": rule, "premises": list(premise_ids), "params": params},
                        self._level(out, lookup))
        return out["id"]

    # ---- queries

    def of_form(self, form):
        return [self.claims[i] for i in self.order if self.claims[i]["form"] == form]

    def best_upper(self):
        ups = self.of_form("upper")
        return min(ups, key=lambda c: qval(c["value"])) if ups else None

    def best_lower(self):
        los = self.of_form("lower")
        return max(los, key=lambda c: qval(c["value"])) if los else None

    def opt(self):
        o = self.of_form("opt")
        return o[0] if o else None

    def label_claim(self, form, atoms):
        atoms = sorted(set(atoms))
        return next((c for c in self.of_form(form) if c["atoms"] == atoms), None)

    def status(self, atom):
        """The reading of one atom: "excluded", "witnessed" or "unknown"."""
        ex, wi = self.label_claim("excluded", [atom]), self.label_claim("witnessed", [atom])
        if ex is not None and wi is not None:
            raise Inconsistent("atom " + atom + " is both excluded and witnessed")
        return "excluded" if ex is not None else ("witnessed" if wi is not None else "unknown")

    def numeric_bound(self, atoms):
        """The greatest l of a through claim about exactly these atoms whose level is numeric (a bound on every
        solution containing them), or None. Bounds of level label are not numbers and are left out."""
        atoms = sorted(set(atoms))
        vals = [qval(c["value"]) for c in self.of_form("through")
                if c["atoms"] == atoms and self.levels[c["id"]] == "numeric"]
        return max(vals) if vals else None

    def close(self):
        """Apply label_from_bound, optimal and witnessed until nothing new follows (the staircase: an improved
        incumbent turns stored bounds into labels at no test's cost). Returns the new claims' ids, in order."""
        new = []
        while True:
            before = len(self.order)
            up = self.best_upper()
            if up is not None:
                for t in self.of_form("through"):
                    if qval(t["value"]) > qval(up["value"]) and self.label_claim("excluded", t["atoms"]) is None:
                        self.derive("label_from_bound", [t["id"], up["id"]])
                lo = self.best_lower()
                if lo is not None and self.opt() is None and qval(lo["value"]) >= qval(up["value"]):
                    self.derive("optimal", [lo["id"], up["id"]])
            o = self.opt()
            if o is not None:
                for u in self.of_form("upper"):
                    if qval(u["value"]) == qval(o["value"]):
                        for a in u["atoms"]:
                            if self.label_claim("witnessed", [a]) is None:
                                self.derive("witnessed", [o["id"], u["id"]], {"atom": a})
            new.extend(self.order[before:])
            if len(self.order) == before:
                break
        for c in self.of_form("witnessed"):
            self.status(c["atoms"][0])
        return new


def read_history(public, history):
    """What a controller may compute from the history alone: {"status": {atom: reading}, "upper", "lower"
    (Fractions or None), "closed" (OPT is known), "tried": the set of (test, target) pairs already run}."""
    status = {a: "unknown" for a in public["atoms"]}
    upper = lower = None
    closed = False
    tried = set()
    for obs in history:
        tried.add((obs["test"], obs["target"]))
        for c in obs["claims"] + obs["derived"]:
            if c["form"] == "upper":
                upper = qval(c["value"]) if upper is None else min(upper, qval(c["value"]))
            elif c["form"] == "lower":
                lower = qval(c["value"]) if lower is None else max(lower, qval(c["value"]))
            elif c["form"] == "opt":
                closed = True
            elif c["form"] in ("excluded", "witnessed") and len(c["atoms"]) == 1 and c["atoms"][0] in status:
                status[c["atoms"][0]] = c["form"]
    return {"status": status, "upper": upper, "lower": lower, "closed": closed, "tried": tried}
