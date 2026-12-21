"""Support for the controller tests (card 0021): the package skeinctl, a brute-force oracle for TSP on small n
written from the definitions alone, and a second problem kind (solutions listed outright) whose checker decides
every claim by enumeration.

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
# A second problem kind: an instance lists its solutions; the checker decides every claim by enumeration

def explicit(name, solutions):
    """An instance: solutions is a list of (value, atoms)."""
    sols = [(Fraction(v), tuple(sorted(a))) for v, a in solutions]
    return {"name": name, "solutions": sols, "atoms": sorted({x for _, a in sols for x in a})}


def product(name, parts):
    """The independent product of explicit instances with disjoint atoms."""
    sols = [(Fraction(0), ())]
    for p in parts:
        sols = [(v + w, a + b) for v, a in sols for w, b in p["solutions"]]
    return explicit(name, sols)


class ExplicitKind(core.ProblemKind):
    """Tests: BEST (instance; upper), FLOOR (instance; lower = OPT), THROUGH (atom; through(a, least value through
    a)). The checker accepts a claim iff it is true, by enumeration, for claims with certificate {"kind": "enum"};
    a product claim's certificate also lists the part instances."""
    name = "explicit"

    def describe(self, inst):
        return {"kind": self.name, "id": "explicit:" + inst["name"], "atoms": list(inst["atoms"]),
                "tests": [{"name": "BEST", "target": "instance"}, {"name": "FLOOR", "target": "instance"},
                          {"name": "THROUGH", "target": "atom"}],
                "data": [[str(v), list(a)] for v, a in inst["solutions"]]}

    def encode(self, inst):
        return self.describe(inst)["data"]

    def check_solution(self, inst, sol):
        v, a = sol
        if (Fraction(v), tuple(sorted(a))) not in inst["solutions"]:
            return core.Refused("not a solution")
        return Fraction(v), sorted(a)

    def run(self, inst, test, target, facts, meter):
        meter.add("enum", len(inst["solutions"]))
        scope = facts.scope
        cert = {"kind": "enum"}
        if test == "BEST":
            v, a = min(inst["solutions"])
            claim = core.make_claim(scope, "upper", a, value=v)
        elif test == "FLOOR":
            claim = core.make_claim(scope, "lower", value=min(v for v, _ in inst["solutions"]))
        else:
            vals = [v for v, a in inst["solutions"] if target in a]
            claim = core.make_claim(scope, "through", [target], value=min(vals))
        return {"outcome": "yes", "stop": None, "claims": [(claim, cert)], "evidence": {}}

    def check(self, inst, claim, certificate, context, meter):
        return None if self.true(inst, claim, context, certificate) else core.Refused("false by enumeration")

    def true(self, inst, claim, context=(), certificate=None):
        sols = inst["solutions"]
        opt = min(v for v, _ in sols)
        best = [s for s in sols if s[0] == opt]

        def respects(s):
            for c in context:
                if c["form"] == "excluded" and set(c["atoms"]) <= set(s[1]):
                    return False
                if c["form"] == "required" and c["atoms"][0] not in s[1]:
                    return False
            return True
        family = [s for s in sols if respects(s)]
        form, atoms = claim["form"], set(claim["atoms"])
        val = None if claim["value"] is None else Fraction(claim["value"])
        if form == "upper":
            return any(v == val and set(a) == atoms for v, a in sols)
        if form == "lower":
            return all(v >= val for v, _ in family)
        if form == "through":
            return all(v >= val for v, a in family if atoms <= set(a))
        if form == "excluded":
            return not any(atoms <= set(a) for _, a in best)
        if form == "required":
            return all(atoms <= set(a) for _, a in best)
        if form == "witnessed":
            return any(atoms <= set(a) for _, a in best)
        if form == "opt":
            return val == opt
        if form == "cover":
            return all(any(set(p) <= set(a) for p in claim["parts"]) for _, a in sols if atoms <= set(a))
        if form == "product":
            parts = certificate["parts"]
            if ["explicit:" + p["name"] for p in parts] != claim["parts"]:
                return False
            return sorted(product("x", parts)["solutions"]) == sorted(sols)
        return False
