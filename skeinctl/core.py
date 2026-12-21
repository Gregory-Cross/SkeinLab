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
from types import MappingProxyType

from skeinlab.util import check_no_floats, sha256_of_obj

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


# ---------------------------------------------------------------------------------------------------------
# Read-only records (card 0024). A record here is a JSON value: a dict with string keys, a list, a tuple, a
# string, an integer, a boolean or None. A read-only record turns a plain write into a TypeError at once. It is not
# a boundary (card 0026, SkeinRev card 0037 F1): code written in C writes a dict or a list directly, without calling
# its methods, and nothing raises. heapq's functions do so to a list, eval(text, record) to a dict, and any base-class
# call such as list.append(record, x) to either. So trusted code never hands out an object it will read again: a
# controller or a proposer gets its own copy (read_only with anew=True), and what comes back is copied when received.

def _refuse_change(self, *args, **kwargs):
    raise TypeError("a stored record is read-only (card 0024): copy it to change it")


def _held(v):
    """True iff a read-only record may hold v: a read-only record, a string, an integer (a boolean is one), None,
    or a tuple of such values."""
    if v is None or isinstance(v, (ReadOnlyDict, ReadOnlyList, str, int)):
        return True
    return type(v) is tuple and all(_held(w) for w in v)


class ReadOnlyDict(dict):
    """A dict whose every changing method refuses, and each of whose values is read-only too: a value that is not
    (a plain list or dict, say) is refused when the record is made (TypeError), so a record made directly, not by
    read_only, cannot share a changeable value (SkeinRev card 0035, T1), and a second __init__ call changes nothing.
    It is equal to the plain dict with the same items and has the same canonical JSON; copy.copy and copy.deepcopy
    give back a plain dict (deepcopy: of plain values), which the caller may change."""
    __slots__ = ()
    __setitem__ = __delitem__ = __ior__ = clear = pop = popitem = setdefault = update = _refuse_change

    def __new__(cls, items=()):
        self = dict.__new__(cls)
        dict.update(self, items)
        if not all(_held(v) for v in dict.values(self)):
            raise TypeError("a read-only record holds only read-only values (card 0024): make it with read_only")
        return self

    def __init__(self, *args, **kwargs):                # dict.__init__ would add the items again, in place
        pass

    def __copy__(self):
        return dict(self)

    def __deepcopy__(self, memo):
        return {k: copy.deepcopy(v, memo) for k, v in self.items()}

    def __reduce__(self):
        return dict, (dict(self),)


class ReadOnlyList(list):
    """A list whose every changing method refuses; otherwise as ReadOnlyDict."""
    __slots__ = ()
    __setitem__ = __delitem__ = __iadd__ = __imul__ = _refuse_change
    append = extend = insert = pop = remove = clear = sort = reverse = _refuse_change

    def __new__(cls, items=()):
        self = list.__new__(cls)
        list.extend(self, items)
        if not all(_held(v) for v in self):
            raise TypeError("a read-only record holds only read-only values (card 0024): make it with read_only")
        return self

    def __init__(self, *args, **kwargs):                # list.__init__ would empty the list and refill it from the
        pass                                            # items, which __new__ has used up: it must not run

    def __copy__(self):
        return list(self)

    def __deepcopy__(self, memo):
        return [copy.deepcopy(v, memo) for v in self]

    def __reduce__(self):
        return list, (list(self),)


def read_only(x, anew=False):
    """x as a read-only record: dicts and lists become ReadOnlyDict and ReadOnlyList, recursively; a tuple keeps its
    type with read-only items; strings, integers, booleans and None are kept. A part of x that is already a read-only
    record is returned as it is, so it stays shared with x; with anew=True every dict and list is made again, at every
    depth, and a string or integer of a subclass (which may answer == as it likes) becomes the plain one its JSON text
    shows, so the result shares with x nothing that any code can write (card 0026). Anything else is refused as
    canonical JSON refuses it (skeinlab.util.check_no_floats: FloatRefused for a float, TypeError for any other type)."""
    if not anew and isinstance(x, (ReadOnlyDict, ReadOnlyList)):
        return x
    if isinstance(x, dict):
        return ReadOnlyDict((k if type(k) is str else read_only(k, anew), read_only(v, anew)) for k, v in x.items())
    if isinstance(x, list):
        return ReadOnlyList(read_only(v, anew) for v in x)
    if isinstance(x, tuple):
        return tuple(read_only(v, anew) for v in x)
    check_no_floats(x)
    if anew and not (x is None or type(x) in (str, int, bool)):
        return str.__str__(x) if isinstance(x, str) else int.__int__(x)
    return x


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
    nothing else a kind returns. An instance must be immutable: a proposer and the checker are given the same one, so
    a proposer that writes into a list inside it changes what the checker reads (card 0026, SkeinRev card 0037 N7).
    harness.run raises at the end if describe(inst) no longer says what it said at the start; a write undone before
    then is not seen.

    describe(inst) -> dict with "kind" (name), "id" (the instance's id, a function of its content), "atoms" (the
        list of atom names), "tests" (a list of test descriptions: name, target "atom" or "instance", claim form,
        precondition, units, whether no is possible, the certificate's trust level) and "data" (the instance as
        JSON). Relied on: the id names the content; the atom list is A.
    check_solution(inst, sol) -> (value, atoms of the solution) or a refusal. Relied on: trusted; the value is
        v(sol) recomputed from the instance.
    run(inst, test, target, facts, meter) -> {"outcome", "stop", "claims": [(claim, certificate)], "evidence"}.
        A proposer: nothing it returns is relied on. It reads the fact base and never writes it: harness.run
        passes a FactView, which has the queries and no write (card 0024), over a copy no rule reads (card 0026),
        and raises after the call if that copy differs from the fact base. It counts its work on the meter, which
        raises BudgetHit at a cap.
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

    The rules, the queries of trusted code and the harness read the four records below, and no object in them is
    ever handed to a proposer or a controller (card 0026): a claim is copied when it comes in (add), the harness
    copies the claims an observation holds, and a view reads `shown`, a second fact base with its own copy of every
    record, which _store keeps in step. The certificates in how are kept as given and shared with `shown`: no rule
    reads them, and a proposer sees one only through certificate(i), as its own copy."""
    RECORDS = ("claims", "levels", "order", "how")

    def __init__(self, kind, inst):
        self.kind, self.inst = kind, inst
        self.scope = kind.describe(inst)["id"]
        self.claims = {}
        self.how = {}
        self.levels = {}
        self.order = []
        self.shown = None                               # the copy the views read, made by the first view()

    def _level(self, claim, lookup):
        if claim["form"] in LABEL_FORMS:
            return "label"
        return "label" if any(lookup(i)[1] == "label" for i in claim["context"]) else "numeric"

    def _store(self, claim, how, level):
        """claim: a read-only record that only this fact base holds (add and derive make it)."""
        self.claims[claim["id"]] = claim
        self.how[claim["id"]] = how
        self.levels[claim["id"]] = level
        self.order.append(claim["id"])
        if self.shown is not None:
            self._show(claim["id"])

    def _show(self, i):
        how = {k: v if k == "certificate" else read_only(v, anew=True) for k, v in self.how[i].items()}
        self.shown._store(read_only(self.claims[i], anew=True), how, self.levels[i])

    def add(self, claim, certificate, meter=None):
        """A claim with the kind's certificate. Returns its id or a refusal. The claim is copied first and only the
        copy is tested, checked and stored (card 0026, SkeinRev card 0037 N6): a claim object that answers
        differently from one reading to the next cannot be checked as one claim and stored as another. The
        certificate is not copied here: harness.run hands add a copy (card 0029), so that one that answers so cannot
        mislead the checker in a run."""
        try:
            claim = read_only(claim, anew=True)
            why = well_formed(claim)
        except (TypeError, ValueError, RecursionError):     # a float, a set, a claim inside itself, ...
            why = "a claim is a record of JSON values"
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
        self._store(claim, {"by": "check", "certificate": certificate},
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
            self._store(read_only(out, anew=True),
                        {"by": "rule", "rule": rule, "premises": list(premise_ids), "params": params},
                        self._level(out, lookup))
        return out["id"]

    def view(self):
        """The FactView of this fact base: what a proposer is given. It reads `shown`, never this object."""
        if self.shown is None:
            self.shown = FactBase(self.kind, self.inst)
            self.shown.kind = None
            for i in self.order:
                self._show(i)
        return FactView(self.shown)

    def differs(self):
        """The records (of RECORDS) in which `shown` differs from this fact base: [] unless one of the two was
        written other than by _store."""
        if self.shown is None:
            return []
        return [r for r in self.RECORDS if getattr(self, r) != getattr(self.shown, r)]

    # ---- queries

    def certificate(self, i):
        """A read-only copy of the certificate the checker accepted for claim i (None for a derived claim)."""
        return read_only(self.how[i].get("certificate"), anew=True)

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


class FactView:
    """What a proposer sees of a fact base (card 0024): its queries, and no write. claims and levels are read-only
    mappings (types.MappingProxyType) whose claims are read-only records; order is a tuple; certificate(i) is a
    read-only copy; how and every write are absent. So a plain write raises at once.

    What the view reads, and keeps under _fb, is the fact base's second copy, `shown` (card 0026). A write that gets
    past the read-only records (heapq on a claim's atoms) or behind the view (_fb) lands in that copy. No rule, no
    checker and no reading uses it, so such a write can mislead later proposers but makes no label; harness.run raises
    if one of its four records still differs, as == sees it, after the call (a write to _fb itself, to another attribute
    of the copy or inside a certificate is not seen). The copy holds no kind: through it a proposer could replace the
    checker (cards 0028 and 0041). Code that changes the lab's own classes or modules, or reaches the fact base itself
    through the interpreter's frames or its garbage collector, is not stopped: no check inside one Python process can
    stop it."""
    __slots__ = ("_fb",)

    def __init__(self, fb):
        self._fb = fb

    @property
    def scope(self):
        return self._fb.scope

    @property
    def claims(self):
        return MappingProxyType(self._fb.claims)

    @property
    def levels(self):
        return MappingProxyType(self._fb.levels)

    @property
    def order(self):
        return tuple(self._fb.order)

    def certificate(self, i):
        return self._fb.certificate(i)

    def of_form(self, form):
        return self._fb.of_form(form)

    def best_upper(self):
        return self._fb.best_upper()

    def best_lower(self):
        return self._fb.best_lower()

    def opt(self):
        return self._fb.opt()

    def label_claim(self, form, atoms):
        return self._fb.label_claim(form, atoms)

    def status(self, atom):
        return self._fb.status(atom)

    def numeric_bound(self, atoms):
        return self._fb.numeric_bound(atoms)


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
