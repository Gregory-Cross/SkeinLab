"""Support for the controller tests (card 0021): the package skeinctl, a brute-force oracle for TSP on small n
written from the definitions alone, and the table kind of SPEC 4.4 (solutions listed outright; card 0003 of
Claude SkeinB2) with a problem kind over it.

Loading (card 0023). The controller core is the top-level package skeinctl beside skeinlab/, imported by its own
name. The suite runs pipeline stages in this same process, and stagekit.loaded_origins_refusal refuses only
modules named skeinlab.<m> that skeinlab's snapshot loader did not run, so importing skeinctl leaves the stage
runner content; tests/test_ctl_core.py checks it.
"""
import importlib
import itertools
import os
from fractions import Fraction

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PACKAGE = "skeinctl"
FOLDER = os.path.join(ROOT, PACKAGE)


def module(name):
    return importlib.import_module(PACKAGE + "." + name)


core = module("core")


# ---------------------------------------------------------------------------------------------------------
# A brute-force oracle for TSP: tours of K_n as edge bitmasks, everything by enumeration from the definitions

class Brute:
    def __init__(self, n):
        self.n = n
        self.E = list(itertools.combinations(range(n), 2))
        self.ix = {e: i for i, e in enumerate(self.E)}
        self.tv = [(0,) + p for p in itertools.permutations(range(1, n)) if p[0] < p[-1]]
        self.te = [tuple(self.eid(t[i], t[(i + 1) % n]) for i in range(n)) for t in self.tv]
        self.tm = [sum(1 << k for k in es) for es in self.te]
        self.by = [[j for j, mk in enumerate(self.tm) if mk >> k & 1] for k in range(len(self.E))]
        self.star = [sum(1 << k for k, e in enumerate(self.E) if v in e) for v in range(n)]
        self._nb = None

    def eid(self, u, v):
        return self.ix[(u, v) if u < v else (v, u)]

    def vec(self, c):
        """The matrix c as a list over the edges."""
        return [c[u][v] for u, v in self.E]

    def costs(self, cv):
        return [sum(cv[k] for k in es) for es in self.te]

    def labels(self, cost):
        """(OPT, label per edge: E in no optimal tour, R in all, O otherwise, number of optimal tours)."""
        opt = min(cost)
        om = [self.tm[i] for i, w in enumerate(cost) if w == opt]
        lab = []
        for k in range(len(self.E)):
            cnt = sum(1 for mk in om if mk >> k & 1)
            lab.append("E" if cnt == 0 else ("R" if cnt == len(om) else "O"))
        return opt, lab, len(om)

    def through(self, cost):
        """Per edge, the least cost of a tour through it."""
        return [min(cost[j] for j in self.by[k]) for k in range(len(self.E))]

    def jv(self, cv, a, b):
        e = self.eid
        return [(r, min(cv[e(a, b)] + cv[e(r, x)] - max(cv[e(a, r)] + cv[e(b, x)], cv[e(a, x)] + cv[e(b, r)])
                        for x in range(self.n) if x not in (a, b, r)))
                for r in range(self.n) if r not in (a, b)]

    def max3(self, cv, a, b):
        """MAX3 by its definition: per witness r, the least over hidden parts h of marked tours of m1(h) - m0(h),
        m1 and m0 the least visible cost over marked and unmarked tours with hidden part h."""
        k = self.eid(a, b)
        out = []
        for r in range(self.n):
            if r in (a, b):
                continue
            vis = self.star[a] | self.star[b] | self.star[r]
            m0, m1 = {}, {}
            for mk, es in zip(self.tm, self.te):
                h = mk & ~vis
                v = sum(cv[q] for q in es if vis >> q & 1)
                d = m1 if mk >> k & 1 else m0
                if h not in d or v < d[h]:
                    d[h] = v
            if any(h not in m0 for h in m1):
                raise AssertionError("a hidden part of a marked tour is the hidden part of no unmarked tour")
            out.append((r, min(m1[h] - m0[h] for h in m1)))
        return out

    def nb(self):
        """nb[i] = [(j, d)]: the tours j with d = |T_i minus T_j| in {2, 3}."""
        if self._nb is None:
            out = [[] for _ in self.tm]
            for i in range(len(self.tm)):
                for j in range(i):
                    d = (self.tm[i] ^ self.tm[j]).bit_count() >> 1
                    if d <= 3:
                        out[i].append((j, d))
                        out[j].append((i, d))
            self._nb = out
        return self._nb

    def xk(self, cost, k):
        """X_k per edge: True iff every tour through the edge has a strictly cheaper tour within k removed edges."""
        nb = self.nb()
        bad = 0
        for i in range(len(cost)):
            if not any(d <= k and cost[j] < cost[i] for j, d in nb[i]):
                bad |= self.tm[i]
        return [not (bad >> q & 1) for q in range(len(self.E))]


def matrix(n, cv):
    d = [[0] * n for _ in range(n)]
    for w, (i, j) in zip(cv, itertools.combinations(range(n), 2)):
        d[i][j] = d[j][i] = w
    return d


def hash_matrix(n, lo, hi, *key):
    """A symmetric integer matrix with entries in [lo, hi] by the package's hash rule (no random module)."""
    from skeinlab.tspinst import hv
    return matrix(n, [lo + hv(hi - lo + 1, "ctl-tests", n, i, j, *key) for i, j in itertools.combinations(range(n), 2)])


# ---------------------------------------------------------------------------------------------------------
# Duet's recorded seven-city panel (tests/data/ctl_duet_panel_n7.jsonl; written by the card's tools/make_fixture.py)

PANEL_FILE = os.path.join(HERE, "data", "ctl_duet_panel_n7.jsonl")


def duet_panel():
    """(header, instances). Duet's numbers are decimal strings: compare with near."""
    from skeinlab.util import loads_strict, read_lines
    lines = [loads_strict(x) for x in read_lines(PANEL_FILE)]
    return lines[0], lines[1:]


def near(mine, theirs, tolerance):
    """True iff the rational `mine` is within the tolerance of the decimal string `theirs`."""
    return abs(Fraction(theirs) - mine) <= Fraction(tolerance)


# ---------------------------------------------------------------------------------------------------------
# The table kind (SPEC 4.4; card 0003 of Claude SkeinB2, in place of the explicit kind of card 0021): an instance
# lists its solutions outright, so every statement is decided by reading the list, and K0 to K8 hold by
# construction. The core's own tests use it, so that a rule fault cannot hide behind a kind fault.
#
# Instance value: {"atoms": [names], "sols": [{"atoms": [names], "v": integer}, ..]}, the atoms distinct strings, each
# solution's atoms a set of them listed in order, every v an integer (K0). scope: "table:" + SHA-256 of its canonical
# text. Tests: TRUE (no certificate) gives the exact count, so the core admits exactly the true statements; CERT is
# TRUE with one certificate key m, which it does not read; LIE (only in TableKind(lie=True)) gives [N, N], which
# meets every statement: the deliberately false test of check 13.

TABLE = "table"


def table(sols, atoms=("a", "b")):
    """An instance value: sols is a list of (atoms, v)."""
    return {"atoms": list(atoms), "sols": [{"atoms": sorted(a), "v": v} for a, v in sols]}


D = table([(["b"], 0), (["a"], 1)])
Q = table([([], 1)])
Z = table([])


class TableInstance:
    __slots__ = ("atoms", "sols")

    def __init__(self, atoms, sols):
        self.atoms, self.sols = atoms, sols


def table_decode(value):
    R = core.Refusal
    if type(value) is not dict or set(value) != {"atoms", "sols"}:
        raise R("K0")
    atoms, sols = value["atoms"], value["sols"]
    if type(atoms) is not list or any(type(a) is not str for a in atoms) or len(set(atoms)) != len(atoms):
        raise R("K0")
    if type(sols) is not list:
        raise R("K0")
    out = []
    for s in sols:
        if type(s) is not dict or set(s) != {"atoms", "v"} or type(s["v"]) is not int or type(s["atoms"]) is not list:
            raise R("K0")
        if any(a not in atoms for a in s["atoms"]) or s["atoms"] != sorted(set(s["atoms"])):
            raise R("K0")
        out.append((frozenset(s["atoms"]), s["v"]))
    return TableInstance(frozenset(atoms), tuple(out))


def table_count(inst, st):
    """The number of solutions that satisfy the statement's context and predicate."""
    opt = min((v for _, v in inst.sols), default=None)
    ins, outs, pred = set(st["ctx"]["in"]), set(st["ctx"]["out"]), st["pred"]
    n = 0
    for a, v in inst.sols:
        if not ins <= a or outs & a:
            continue
        if "hi" in pred and v > pred["hi"]:
            continue
        if "opt" in pred and v - opt > pred["opt"]:                     # opt = d: v <= OPT + d (SPEC 2.3)
            continue
        n += 1
    return n


def table_true(inst, st):
    n = table_count(inst, st)
    return n <= st["N"] if st["op"] == "<=" else n >= st["N"]


class TableTest:
    __slots__ = ("cert_keys", "inputs", "_fn")

    def __init__(self, cert_keys, fn, inputs=False):
        self.cert_keys, self._fn, self.inputs = tuple(cert_keys), fn, inputs

    def check(self, inst, st, params, cert, inputs, meter):
        if meter is not None:
            meter.add("check", 1 + len(inst.sols))
        return self._fn(inst, st)


def _exact(inst, st):
    n = table_count(inst, st)
    return ["ok", n, n]


def _lie(inst, st):
    return ["ok", st["N"], st["N"]]


class TableKind:
    """The table record kind."""
    name = TABLE
    dimension = 1

    def __init__(self, lie=False):
        self.tests = {"TRUE": TableTest((), _exact), "CERT": TableTest(("m",), _exact)}
        if lie:
            self.tests["LIE"] = TableTest((), _lie)

    @staticmethod
    def decode(value):
        return table_decode(value)

    @staticmethod
    def scope(value):
        return "table:" + core.sha256(core.canon(value))

    @staticmethod
    def atoms(inst):
        return inst.atoms


TABLE_KIND = TableKind()


def table_store(*values, lie=False, cache=None):
    """A store of the table kind with these instances registered; (store, [their scopes])."""
    store = core.Store([TableKind(lie=lie)], cache=cache)
    return store, [store.register(TABLE, v) for v in values]


def stmt(scope, ins=(), outs=(), pred=None, op=">=", N=0, kind=TABLE):
    return core.statement(kind, scope, core.context(ins, outs), {} if pred is None else pred, op, N)


def record(st, rule="test:TRUE", inputs=(), params=None, cert=None):
    """A record with its id; one that is no value (a check of 3.1) gets a dummy id, since A1 refuses it first."""
    try:
        return core.make_record(st, rule, params, inputs, cert)
    except core.Refusal:
        return {"stmt": st, "rule": rule, "params": {} if params is None else params, "inputs": list(inputs),
                "cert": {} if cert is None else cert, "id": "uc1:" + "0" * 64}


class TableProblem(module("facts").ProblemKind):
    """A problem kind over table instances, for the harness's tests: BEST (instance; Cnt[s+ ; hi = v(s)] >= 1 for a
    least solution s, its atoms in and the others out), FLOOR (instance; Cnt[root ; hi = OPT - 1] <= 0) and THROUGH
    (atom; Cnt[a+ ; hi = l - 1] <= 0, l the least value of a solution holding a), all by test:TRUE. Unit: enum."""
    name = "table-problem"
    record_kind = TABLE_KIND

    def value(self, inst):
        return inst

    def describe(self, inst):
        return {"kind": self.name, "id": TABLE_KIND.scope(inst), "atoms": list(inst["atoms"]),
                "tests": [{"name": "BEST", "target": "instance"}, {"name": "FLOOR", "target": "instance"},
                          {"name": "THROUGH", "target": "atom"}],
                "data": inst}

    def encode(self, inst):
        return inst

    def check_solution(self, inst, sol):
        atoms, v = sol
        if {"atoms": sorted(atoms), "v": v} not in inst["sols"]:
            return core.Refused("not a solution")
        return v, sorted(atoms)

    def run(self, inst, test, target, view, meter):
        meter.add("enum", len(inst["sols"]))
        scope, sols = view.scope, inst["sols"]
        if not sols:
            return {"outcome": "unknown", "stop": "precondition: no solution", "records": [], "evidence": {}}
        if test == "BEST":
            s = min(sols, key=lambda s: (s["v"], s["atoms"]))
            outs = [a for a in inst["atoms"] if a not in s["atoms"]]
            st = stmt(scope, s["atoms"], outs, {"hi": s["v"]}, ">=", 1)
        elif test == "FLOOR":
            st = stmt(scope, (), (), {"hi": min(s["v"] for s in sols) - 1}, "<=", 0)
        elif test == "THROUGH":
            vals = [s["v"] for s in sols if target in s["atoms"]]
            if not vals:
                return {"outcome": "no", "stop": None, "records": [], "evidence": {}}
            st = stmt(scope, [target], (), {"hi": min(vals) - 1}, "<=", 0)
        else:
            raise ValueError("unknown test " + repr(test))
        return {"outcome": "yes", "stop": None, "records": [record(st)], "evidence": {}}
