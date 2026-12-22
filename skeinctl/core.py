"""The record core (card 0003 of Claude SkeinB2; SPEC: Claude Mathematician card 0027, SPEC.md R1, the part [T] of
its section 8.1). Problem independent: it knows no kind, no test and no proposer. Section numbers below are SPEC's.

Words, in mathematical terms:

- value (3.1): null, an integer, a string of printable ASCII characters (codes 32 to 126), a list of values, or an
  object (a finite partial map from such strings to values). canon(v) is its canonical text: JSON with the keys of
  every object in increasing order, no space, only `"` and `\\` escaped; it equals skeinlab.util.canonical_json on
  values (tests/test_ctl_core.py checks it) and is injective on them (Lemma B). Equality of values is always equality
  of canonical texts.
- kind (4.1): a family of finite problems. An instance I has a finite set S(I) of solutions, each with an integer
  value v(s); OPT = min v over S(I). An atom kind (4.2) also has a finite set of atoms, each solution being a set of
  atoms. The record kind of a problem (skeinctl.tsp_check.KIND for TSP) supplies decode, scope, atoms and its tests.
- scope: a string that determines the instance (the hash of its value).
- context Gamma = {"in": [..], "out": [..]}: the solutions s with every "in" atom in s and no "out" atom in s.
  close sorts and dedupes both lists, or returns TOP (None) when they share an atom: then no solution qualifies.
- predicate phi: an object whose clauses are hi = h (v(s) <= h) and opt = d (v(s) <= OPT + d, d >= 0).
- statement sigma = (kind, scope, ctx, pred, op, N), op "<=" or ">=": "Cnt[Gamma ; phi] op N", where Cnt is the
  number of solutions in the context that satisfy phi. The first move has no linear forms: every form is the count.
- record: a statement, the name of the rule or test that proves it, its parameters, the ids of its input records,
  a certificate, and its own id "uc1:" + SHA-256 of the canonical text of the record without its id.
- interval [lo, hi] (either end None for "no bound") meets sigma when every integer in it satisfies sigma (2.5).
  A rule or a test gives an interval that holds Cnt whenever its inputs are true; admission accepts iff it meets.
- store (9.1): the canonical texts of admitted records and of instance values, in the order of admission. A read
  parses the text again, so no object a caller holds is ever part of the store.
- refusal: Refused(label). The label names the condition that refused (SPEC's labels: W.*, A.*, S.*, K0, K.ctx,
  K.cp, R.*, RULE.interval, test:NAME.reason, L.bytes), so a test can pin the exact condition.

The rules (section 6, plain forms only), each proved in SPEC section 6 for all true inputs:
- WEAKEN (one input c): from Cnt[c] to Cnt[sigma] when one set holds the other (5.3, Lemma I).
- OPTSUB (inputs c and b): as WEAKEN, after tightening a predicate by the bound on OPT that b gives (5.2, 6.3).
- SUM (cover CHAIN, one input per non-null child): the children partition the context (Lemma K2), so the counts add.

Nothing here reads a clock, a file or the host's object identity. Module layout: skeinctl/__init__.py.
"""
import hashlib
import json
import re
from fractions import Fraction

PREFIX = "uc1:"
RECORD_FIELDS = frozenset(("stmt", "rule", "params", "inputs", "cert", "id"))
STMT_FIELDS = frozenset(("kind", "scope", "ctx", "pred", "op", "N"))
OPS = ("<=", ">=")
CLAUSES = frozenset(("hi", "opt"))
TOP = None                                              # close's answer for a context with no solution
MALFORMED = (TypeError, ValueError, KeyError, IndexError, AttributeError, ZeroDivisionError, OverflowError,
             RecursionError)


class Refused:
    """A refusal: admission never raises on a record it cannot accept; it returns Refused(label)."""
    __slots__ = ("reason",)

    def __init__(self, reason):
        self.reason = reason

    def __repr__(self):
        return "Refused(" + repr(self.reason) + ")"


def refused(x):
    return isinstance(x, Refused)


class Refusal(Exception):
    """Raised inside the core by the condition that refuses; admission turns it into Refused(label)."""

    def __init__(self, label):
        Exception.__init__(self, label)
        self.label = label


class Inconsistent(RuntimeError):
    """Two records contradict each other (excluded(a) and witnessed(a), or lower > upper). By Theorem S true records
    never do, so a test or a kind's obligation is faulty: the reading raises and never chooses a side (9.5)."""


class BudgetHit(Exception):
    def __init__(self, unit):
        Exception.__init__(self, unit)
        self.unit = unit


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


def qstr(x):
    """A rational as the string "p" or "p/q" (the form certificates carry)."""
    return str(Fraction(x))


_RATIONAL = re.compile(r"-?[0-9]+(/[0-9]+)?\Z")


def rational(s):
    """The rational a certificate writes as an integer or as a string "p" or "p/q" (3.1); anything else, "1.5" or
    " 1/2" say, raises ValueError, as a zero denominator does."""
    if type(s) is int:
        return Fraction(s)
    if type(s) is not str or not _RATIONAL.match(s):
        raise ValueError("a rational is an integer or a string p or p/q")
    return Fraction(s)


# ---------------------------------------------------------------------------------------------------------
# Values, canonical text, ids (3.1, 3.2)

def walk(v):
    """Return if v is a value of 3.1; raise Refusal("W.value"), ("W.key") or ("W.string") at the first part that
    is not. Types are exact: a boolean, a float, a tuple, or a subclass of dict, list, str or int is refused."""
    t = type(v)
    if v is None or t is int:
        return
    if t is str:
        if not (v.isascii() and v.isprintable()):
            raise Refusal("W.string")
        return
    if t is list:
        for x in v:
            walk(x)
        return
    if t is dict:
        for k, x in v.items():
            if type(k) is not str:
                raise Refusal("W.key")
            if not (k.isascii() and k.isprintable()):
                raise Refusal("W.string")
            walk(x)
        return
    raise Refusal("W.value")


def canon(v):
    """The canonical text of a value (walked first)."""
    walk(v)
    return json.dumps(v, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def _no_float(text):
    raise ValueError("a JSON number with a fraction or an exponent, or a constant: " + text)


_DECODER = json.JSONDecoder(parse_float=_no_float, parse_constant=_no_float)     # as skeinlab.util.loads_strict


def parse(text):
    """The value a JSON text denotes; a float literal, NaN or Infinity raises ValueError (tests/test_float_guard)."""
    return _DECODER.decode(text)


def sha256(text):
    return hashlib.sha256(text.encode("ascii")).hexdigest()


def record_id(body):
    """The id of a record body (the record without its id)."""
    return PREFIX + sha256(canon(body))


def same(a, b):
    """Equality of two values, as equality of canonical texts."""
    return canon(a) == canon(b)


# ---------------------------------------------------------------------------------------------------------
# Building statements and records (for proposers, the run layer and tests; admission never relies on them)

def context(ins=(), outs=()):
    return {"in": sorted(set(ins)), "out": sorted(set(outs))}


ROOT = {"in": [], "out": []}


def statement(kind, scope, ctx, pred, op, N):
    return {"kind": kind, "scope": scope, "ctx": ctx, "pred": dict(pred), "op": op, "N": N}


def make_record(stmt, rule, params=None, inputs=(), cert=None):
    body = {"stmt": stmt, "rule": rule, "params": {} if params is None else params, "inputs": list(inputs),
            "cert": {} if cert is None else cert}
    return dict(body, id=record_id(body))


def statement_text(stmt):
    """The canonical text of a statement, or None if it is no value."""
    try:
        return canon(stmt)
    except (Refusal,) + MALFORMED:
        return None


# ---------------------------------------------------------------------------------------------------------
# Contexts of atom kinds and the cover CHAIN (4.2, 4.3)

def close(ctx, atoms):
    """The canonical form of a context over the known atoms `atoms` (a set), or TOP; Refusal("K.ctx") for anything
    that is not two lists of known atom names (K3: malformed input is refused, never read as "no solution")."""
    if type(ctx) is not dict or set(ctx) != {"in", "out"}:
        raise Refusal("K.ctx")
    ins, outs = ctx["in"], ctx["out"]
    if type(ins) is not list or type(outs) is not list:
        raise Refusal("K.ctx")
    for a in ins + outs:
        if type(a) is not str or a not in atoms:
            raise Refusal("K.ctx")
    i, o = sorted(set(ins)), sorted(set(outs))
    if set(i) & set(o):
        return TOP
    return {"in": i, "out": o}


def meet(g, d):
    return {"in": g["in"] + d["in"], "out": g["out"] + d["out"]}


def refines(g, d, atoms):
    """Gamma refines Delta: close(Gamma meet Delta) = Gamma, as canonical texts (2.2)."""
    m = close(meet(g, d), atoms)
    return m is not TOP and same(m, g)


def is_root(ctx):
    return same(ctx, ROOT)


def chain(ctx, cp, atoms):
    """The children of the context under CHAIN with parameters cp = {"lits": [l_1..l_k]}, l_i = ["in", a] or
    ["out", a]: for i = 1..k, Gamma meet l_1..l_(i-1) meet (not l_i), then Gamma meet l_1..l_k; each closed, TOP
    (null) when it has no solution. A partition of the context (Lemma K2). k = 0 is refused (K.cp): SPEC is silent
    and a cover with one child proves nothing (REPORT.md)."""
    if type(cp) is not dict or set(cp) != {"lits"} or type(cp["lits"]) is not list or not cp["lits"]:
        raise Refusal("K.cp")
    lits = []
    for lit in cp["lits"]:
        if type(lit) is not list or len(lit) != 2 or lit[0] not in ("in", "out"):
            raise Refusal("K.cp")
        if type(lit[1]) is not str or lit[1] not in atoms:
            raise Refusal("K.ctx")
        lits.append((lit[0], lit[1]))
    children, prefix = [], {"in": [], "out": []}
    for side, a in lits:
        other = "out" if side == "in" else "in"
        children.append(close(meet(meet(ctx, prefix), dict({"in": [], "out": []}, **{other: [a]})), atoms))
        prefix[side] = prefix[side] + [a]
    children.append(close(meet(ctx, prefix), atoms))
    return children


COVERS = {"CHAIN": chain}                               # name: function; each returns a partition (exh and disj)


# ---------------------------------------------------------------------------------------------------------
# Predicates (5.1, 5.2) and intervals (2.5, 5.3)

def implies(p, q):
    """p implies q: every clause of q is matched by a clause of p at least as strong (Lemma P); an opt clause of q
    is never dropped (C5(a))."""
    for key, val in q.items():
        if key not in p or p[key] > val:
            return False
    return True


def tighten(p, bound):
    """p tightened by a true bound on OPT: ("<=", j) adds hi = j + d to a clause opt = d, (">=", l) adds
    opt = h - l to a clause hi = h, lowering a clause already there (Lemma T). A new object; p is not changed."""
    out = dict(p)
    side, b = bound
    if side == "<=" and "opt" in p:
        out["hi"] = min(out["hi"], b + p["opt"]) if "hi" in out else b + p["opt"]
    if side == ">=" and "hi" in p:
        out["opt"] = min(out["opt"], p["hi"] - b) if "opt" in out else p["hi"] - b
    return out


def lower(st):
    return st["N"] if st["op"] == ">=" else None


def upper(st):
    return st["N"] if st["op"] == "<=" else None


def meets(lo, hi, st):
    """Every integer in [lo, hi] satisfies st's inequality (2.5)."""
    if st["op"] == ">=":
        return lo is not None and st["N"] <= lo
    return hi is not None and st["N"] >= hi


def incl(sub, sup, lo, hi):
    """Lemma I for the count (a monotone form): a bound [lo, hi] on Cnt(B) gives [lo if B is in A, hi if A is in B]
    on Cnt(A). The one place where a bound moves from one set of solutions to another."""
    return (lo if sub else None, hi if sup else None)


# ---------------------------------------------------------------------------------------------------------
# The rules (6.2, 6.3, 6.4). Each takes the statement, the parameters, the inputs' statements and the instance's
# atoms, and returns an interval for Cnt(A(sigma)) or raises Refusal.

def _inputs(st, ins, k):
    if k is not None and len(ins) != k:
        raise Refusal("R.inputs")
    for c in ins:
        if c["kind"] != st["kind"] or c["scope"] != st["scope"]:
            raise Refusal("R.scope")


def rule_weaken(st, params, ins, atoms):
    _inputs(st, ins, 1)
    c = ins[0]
    sub = refines(c["ctx"], st["ctx"], atoms) and implies(c["pred"], st["pred"])
    sup = refines(st["ctx"], c["ctx"], atoms) and implies(st["pred"], c["pred"])
    return incl(sub, sup, lower(c), upper(c))


def rule_optsub(st, params, ins, atoms):
    _inputs(st, ins, 2)
    c, b = ins
    if "hi" not in b["pred"]:
        raise Refusal("OPTSUB.hi")
    h = b["pred"]["hi"]
    if lower(b) is not None and lower(b) >= 1:          # some solution has v <= h: OPT <= h
        bound = ("<=", h)
    else:                                               # no solution of the root has v <= h: OPT >= h + 1
        if upper(b) is None or upper(b) > 0:
            raise Refusal("OPTSUB.side")
        if not is_root(b["ctx"]):
            raise Refusal("OPTSUB.root")
        if b["pred"].get("opt", 0) < 0:                 # C5(b); a stored b has d >= 0 already (S.optneg)
            raise Refusal("OPTSUB.dneg")
        bound = (">=", h + 1)
    sub = refines(c["ctx"], st["ctx"], atoms) and implies(tighten(c["pred"], bound), st["pred"])
    sup = refines(st["ctx"], c["ctx"], atoms) and implies(tighten(st["pred"], bound), c["pred"])
    return incl(sub, sup, lower(c), upper(c))


def rule_sum(st, params, ins, atoms):
    cover = COVERS.get(params["cover"]) if type(params["cover"]) is str else None
    if cover is None:
        raise Refusal("K.cp")
    live = [ch for ch in cover(st["ctx"], params["cp"], atoms) if ch is not TOP]
    _inputs(st, ins, len(live))
    for child, c in zip(live, ins):
        if not same(c["ctx"], child):
            raise Refusal("SUM.child")
        if not same(c["pred"], st["pred"]):
            raise Refusal("SUM.pred")
    los, his = [lower(c) for c in ins], [upper(c) for c in ins]
    return (None if None in los else sum(los), None if None in his else sum(his))     # a partition: [l, u]


RULES = {"WEAKEN": ((), rule_weaken), "OPTSUB": ((), rule_optsub), "SUM": (("cover", "cp"), rule_sum)}


# ---------------------------------------------------------------------------------------------------------
# The check cache (9.4)

class _Charges:
    """What a cached computation charges: recorded, and passed on to the caller's meter (if any) as it happens."""

    def __init__(self, meter):
        self.meter, self.units = meter, {}

    def add(self, unit, k=1):
        self.units[unit] = self.units.get(unit, 0) + k
        if self.meter is not None:
            self.meter.add(unit, k)


class Cache:
    """A map from canon([name, arguments]) to (canonical text of the result, charge) for a pure function `name`
    whose arguments, all of them, are values (the instance's scope or value included). Rules: the key is canonical
    text (never an object's identity or the host's equality); a hit adds the stored charge to the meter as the
    computation would; a computation stopped by a budget stores nothing; a result is handed out as a fresh parse, so
    no caller can change a stored one; the cache lives in one process and is never logged. Proposition C: verdicts
    and charges with the cache equal those without, in a process that runs only the core, kinds and checkers."""

    def __init__(self):
        self._map = {}

    def __len__(self):
        return len(self._map)

    def call(self, name, args, fn, meter):
        """fn(meter) computes the result (a value) for these arguments, charging the meter it is given."""
        key = canon([name, args])
        hit = self._map.get(key)
        if hit is not None:
            text, charge = hit
            if meter is not None:
                for unit, k in charge:
                    meter.add(unit, k)
            return parse(text)
        rec = _Charges(meter)
        text = canon(fn(rec))                           # a budget stop raises here, and nothing is stored
        self._map[key] = (text, tuple(rec.units.items()))
        return parse(text)


# ---------------------------------------------------------------------------------------------------------
# Readings (9.5)

def _one_in(ctx):
    return ctx["in"][0] if len(ctx["in"]) == 1 and not ctx["out"] else None


class Readings:
    """The readings of a list of (id, statement) pairs of one instance, each with the id of the first record behind
    it: excluded(a) is Cnt[a+ ; opt = 0] <= 0, witnessed(a) is Cnt[a+ ; opt = 0] >= N with N >= 1, upper the least
    h of some Cnt[Gamma ; hi = h, ..] >= N with N >= 1, lower the greatest h + 1 of some Cnt[root ; hi = h] <= 0 or
    Cnt[root ; hi = h, opt = d] <= 0, closed when lower >= upper (then OPT = upper). Building it raises Inconsistent
    on excluded(a) with witnessed(a), or lower > upper."""

    def __init__(self, pairs):
        self.excluded, self.witnessed, self.upper, self.lower = {}, {}, None, None
        for i, st in pairs:
            ctx, pred, op, N = st["ctx"], st["pred"], st["op"], st["N"]
            a = _one_in(ctx)
            if a is not None and set(pred) == {"opt"} and pred["opt"] == 0:
                if op == "<=" and N == 0:
                    self.excluded.setdefault(a, i)
                elif op == ">=" and N >= 1:
                    self.witnessed.setdefault(a, i)
            if "hi" in pred and op == ">=" and N >= 1 and (self.upper is None or pred["hi"] < self.upper[0]):
                self.upper = (pred["hi"], i)
            if (op == "<=" and N == 0 and "hi" in pred and set(pred) <= CLAUSES and is_root(ctx)
                    and (self.lower is None or pred["hi"] + 1 > self.lower[0])):
                self.lower = (pred["hi"] + 1, i)
        both = sorted(set(self.excluded) & set(self.witnessed))
        if both:
            raise Inconsistent("atom " + both[0] + " is both excluded and witnessed")
        if self.upper is not None and self.lower is not None and self.lower[0] > self.upper[0]:
            raise Inconsistent("the lower bound " + str(self.lower[0]) + " exceeds the upper bound " +
                               str(self.upper[0]))

    def status(self, atom):
        return "excluded" if atom in self.excluded else ("witnessed" if atom in self.witnessed else "unknown")

    @property
    def closed(self):
        return self.upper is not None and self.lower is not None and self.lower[0] >= self.upper[0]


# ---------------------------------------------------------------------------------------------------------
# The store (9.1) and admission (3.4)

class Store:
    """Admitted records and registered instances, as canonical texts, in the order of admission. kinds: the record
    kinds it knows. cache: a Cache, or None for none. Records are only ever added. What it hands out is a fresh parse
    of a text; the statements it keeps parsed for the rules and the readings are never handed out."""

    def __init__(self, kinds, cache=None):
        self._kinds = {k.name: k for k in kinds}
        self._cache = cache
        self._inst = {}                                 # scope: (kind name, decoded instance, frozenset of atoms)
        self._inst_text = {}                            # scope: the text of its instance line
        self._texts = {}                                # id: text
        self._stmt = {}                                 # id: its statement, parsed at admission (never handed out)
        self._by_stmt = {}                              # canonical text of a statement: the first id with it
        self._order = []

    def __len__(self):
        return len(self._order)

    # ---- instances (9.2, K0)

    def register(self, kind, value):
        """Register an instance value of the named kind. Returns its scope, or a refusal (W.*, S.kind, K0)."""
        try:
            v = parse(canon(value))
            if type(kind) is not str or kind not in self._kinds:
                raise Refusal("S.kind")
            k = self._kinds[kind]
            try:
                inst = k.decode(v)
                scope, atoms = k.scope(v), frozenset(k.atoms(inst))
            except MALFORMED:
                raise Refusal("K0")
            line = canon({"instance": v, "kind": kind})
        except Refusal as r:
            return Refused(r.label)
        except MALFORMED:
            return Refused("K0")
        if scope not in self._inst:
            self._inst[scope] = (kind, inst, atoms)
            self._inst_text[scope] = line
        elif self._inst_text[scope] != line:
            return Refused("K0")
        return scope

    def instance_line(self, scope):
        return self._inst_text[scope]

    def atoms(self, scope):
        return sorted(self._inst[scope][2])

    # ---- admission

    def admit(self, record, meter=None):
        """Admit a record by 3.4: returns its id, or Refused(label) with the label of the first step that fails;
        nothing is stored then. A BudgetHit raised by a test is passed on, and nothing is stored."""
        try:
            r = parse(canon(record))                                            # A1: from here on, only r
            if type(r) is not dict or set(r) != RECORD_FIELDS:                  # A2
                raise Refusal("A.fields")
            if r["id"] != record_id({k: v for k, v in r.items() if k != "id"}):    # A3
                raise Refusal("A.id")
            inputs = r["inputs"]                                                # A4
            if type(inputs) is not list or any(type(i) is not str or i not in self._texts for i in inputs):
                raise Refusal("A.input")
            ins = [self._stmt[i] for i in inputs]
            st = r["stmt"]
            atoms = self._well_formed(st)                                       # A5
            rule, params, cert = r["rule"], r["params"], r["cert"]              # A6
            test = None
            if type(rule) is str and rule in RULES:
                keys, fn = RULES[rule]
                cert_keys = ()
            elif type(rule) is str and rule.startswith("test:") and rule[5:] in self._kinds[st["kind"]].tests:
                test = self._kinds[st["kind"]].tests[rule[5:]]
                keys, cert_keys = (), test.cert_keys
            else:
                raise Refusal("A.rule")
            if type(params) is not dict or set(params) != set(keys):
                raise Refusal("A.keys")
            if type(cert) is not dict or set(cert) != set(cert_keys):
                raise Refusal("A.keys")
            if test is None:                                                    # A7
                lo, hi = fn(st, params, ins, atoms)
            else:
                if ins and not test.inputs:
                    raise Refusal("R.inputs")
                out = self._test(st["kind"], rule, test, st, params, cert, ins, meter)
                if out[0] != "ok":
                    raise Refusal(rule + "." + out[1])
                lo, hi = out[1], out[2]
            if not meets(lo, hi, st):
                raise Refusal(rule + ".interval")
        except Refusal as x:
            return Refused(x.label)
        except MALFORMED:
            return Refused("A.malformed")
        i = r["id"]                                                             # A8
        if i not in self._texts:
            self._texts[i] = canon(r)
            self._stmt[i] = st
            self._by_stmt.setdefault(canon(st), i)
            self._order.append(i)
        return i

    def _well_formed(self, st):
        """3.3, in its order. Returns the instance's atoms."""
        if type(st) is not dict or set(st) != STMT_FIELDS:
            raise Refusal("S.fields")
        if type(st["kind"]) is not str or st["kind"] not in self._kinds:
            raise Refusal("S.kind")
        if type(st["scope"]) is not str or self._inst.get(st["scope"], (None,))[0] != st["kind"]:
            raise Refusal("S.scope")
        if st["op"] not in OPS or type(st["N"]) is not int:
            raise Refusal("S.op")
        pred = st["pred"]
        if type(pred) is not dict or not set(pred) <= CLAUSES or any(type(x) is not int for x in pred.values()):
            raise Refusal("S.pred")
        if pred.get("opt", 0) < 0:
            raise Refusal("S.optneg")
        if st["N"] < 0:
            raise Refusal("S.Nneg")
        atoms = self._inst[st["scope"]][2]
        c = close(st["ctx"], atoms)
        if c is TOP or not same(c, st["ctx"]):
            raise Refusal("S.ctx")
        return atoms

    def _test(self, kind, name, test, st, params, cert, ins, meter):
        inst = self._inst[st["scope"]][1]

        def compute(m):
            return test.check(inst, st, params, cert, ins, m)
        if self._cache is None:
            return parse(canon(compute(meter)))
        return self._cache.call(kind + ":" + name, [st["scope"], st, params, cert, ins], compute, meter)

    # ---- reads: each a fresh parse

    def ids(self):
        return list(self._order)

    def text(self, i):
        return self._texts[i]

    def record(self, i):
        return parse(self._texts[i])

    def statement(self, i):
        return parse(self._texts[i])["stmt"]

    def find(self, stmt_text):
        """The first id whose statement has this canonical text, or None."""
        return self._by_stmt.get(stmt_text)

    def readings(self, scope):
        return Readings((i, self._stmt[i]) for i in self._order if self._stmt[i]["scope"] == scope)

    def verify(self):
        """The ids whose stored text no longer hashes to them (a tripwire for trusted code; [] always)."""
        return [i for i in self._order if record_id({k: v for k, v in parse(self._texts[i]).items() if k != "id"})
                != i]


# ---------------------------------------------------------------------------------------------------------
# The log and the audit replay over its lines (9.2, 9.3, M2 of SkeinRev card 0040)

def header_line(info):
    return canon({"header": info})


def replay(lines, kinds):
    """Admit the lines of a log, in order, into an empty store with an empty cache. lines: the texts of the lines,
    without line ends. A line is a header only as line 1 ({"header": ..}), an instance line {"instance", "kind"},
    or else a record line, admitted by 3.4. Returns {"ok", "lines", "line", "label", "store"}: on failure the first
    line that fails (counted from 1) and its label. The bound: a meter of 10**18 check units, never reached."""
    store = Store(kinds, cache=Cache())
    meter = Meter({"check": 10 ** 18})

    def fail(no, label):
        return {"ok": False, "lines": len(lines), "line": no, "label": label, "store": store}
    for no, line in enumerate(lines, 1):
        try:
            v = parse(line)
        except MALFORMED:                               # not JSON, a float, too deep
            return fail(no, "L.bytes")
        try:
            text = canon(v)
        except Refusal as x:
            return fail(no, x.label)
        except MALFORMED:
            return fail(no, "L.bytes")
        if text != line:
            return fail(no, "L.bytes")
        if no == 1 and type(v) is dict and set(v) == {"header"}:
            continue
        if type(v) is dict and set(v) == {"instance", "kind"}:
            got = store.register(v["kind"], v["instance"])
        else:
            got = store.admit(v, meter)
        if refused(got):
            return fail(no, got.reason)
    return {"ok": True, "lines": len(lines), "line": None, "label": None, "store": store}
