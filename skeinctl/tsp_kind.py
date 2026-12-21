"""The TSP problem kind: the five operations of core.ProblemKind for symmetric integer instances on n >= 4
cities (skeinlab.tspinst.Instance). Solutions are tours, the value is the tour's cost, atoms are edges ("u-v",
u < v) and atoms(tour) is its edge set.

Reused from skeinlab, unchanged: tspinst (the instance, its id, its JSON form), tspcheck.check_tour (the
trusted tour checker), and, through tsp_check and tsp_tests, tspcheck.check_subtour_cert and ceil_q, lp.solve,
lp.stoer_wagner, tspbounds.subtour_lp and tspbounds.nearest_neighbour.

IMPLICATIONS lists relations between tests as data for a later policy, each with its status. Nothing in this
package uses them: every test is run and checked alone.
"""
from itertools import combinations

from skeinlab import tspcheck as TC
from skeinlab import tspinst as TI

from . import tsp_check as K
from . import tsp_tests as T
from .core import BudgetHit, ProblemKind, Refused

_ALL = "symmetric integer instance, n >= 4"

# name: (procedure, target, claim form, precondition, units, no possible, certificate, reads the fact base)
TESTS = {
    "NN": (T.test_nn, "instance", "upper", _ALL, ("cmp",), False, "T0", False),
    "TWOOPT": (T.test_twoopt, "instance", "upper", _ALL + "; an upper claim is in the fact base", ("move",), False,
               "T0", True),
    "ROOT": (T.test_root, "instance", "lower", _ALL, ("pivot", "round", "mincut"), False, "T0", False),
    "JV": (T.test_jv, "atom", "excluded", _ALL, ("cmp",), True, "T0", False),
    "MAX3": (T.test_max3, "atom", "excluded", _ALL, ("cmp",), True, "T0", False),
    "TREE0": (T.test_tree0, "atom", "through", _ALL, ("edge",), False, "T0", False),
    "SEC": (T.test_sec, "atom", "through", _ALL, ("pivot", "round", "mincut"), False, "T0", False),
    "SECF": (T.test_secf, "atom", "through", _ALL, ("pivot", "round", "mincut"), False, "T0", True),
    "COMB": (T.test_comb, "atom", "through", _ALL + "; n <= " + str(T.COMB_MAX_N),
             ("pivot", "round", "mincut", "row"), False, "T0 given comb validity (standard)", False),
    "X2": (T.test_x2, "atom", "excluded", _ALL, ("tour",), True, "T1 (the check enumerates (n-2)! tours)", False),
    "X3": (T.test_x3, "atom", "excluded", _ALL, ("tour",), True, "T1 (the check enumerates (n-2)! tours)", False),
    "THRU": (T.test_thru, "atom", "upper and through", _ALL, ("tour",), False,
             "T1 (the check enumerates (n-2)! tours)", False),
    "REST": (T.test_rest, "instance", "upper and lower", _ALL, ("tour",), False,
             "T1 (the check enumerates the tours among the edges not excluded)", True),
}
UNITS = ("cmp", "tour", "edge", "pivot", "round", "mincut", "row", "move")
CHECK_UNITS = ("check",)

# (if this test says yes for an edge, so does that one), with the status of the proof. Data only.
IMPLICATIONS = (
    {"from": "JV", "to": "MAX3", "same_witness": True, "status": "proved (lab 0068; triage REVIEW 1.1)"},
    {"from": "JV", "to": "X2", "status": "proved (triage REVIEW 1.1)"},
    {"from": "X2", "to": "X3", "status": "proved (N_2 is inside N_3)"},
    {"from": "MAX3", "to": "X3", "status": "author evidence only (triage Theorem X, unreviewed): not to be relied on"},
)


def applicable(inst):
    return bool(inst.symmetric) and inst.n >= 4


class TSPKind(ProblemKind):
    name = "tsp-symmetric"

    def describe(self, inst):
        return {"kind": self.name, "id": TI.instance_id(inst),
                "atoms": [K.edge_name(u, v) for u, v in combinations(range(inst.n), 2)],
                "tests": [{"name": name, "target": spec[1], "form": spec[2], "precondition": spec[3],
                           "units": list(spec[4]), "no": spec[5], "certificate": spec[6], "reads_facts": spec[7]}
                          for name, spec in TESTS.items()],
                "data": TI.instance_body(inst)}

    def check_solution(self, inst, sol):
        cost = TC.check_tour(inst, sol)
        if TC.refused(cost):
            return Refused(cost.reason)
        return cost, sorted(K.edge_name(u, v) for u, v in K.tour_edges(sol))

    def run(self, inst, test, target, facts, meter):
        if test not in TESTS:
            raise ValueError("unknown test " + repr(test))
        spec = TESTS[test]
        if not applicable(inst):
            return T.unknown("precondition: " + _ALL)
        if spec[1] == "atom":
            edge = K.parse_edge(target, inst.n)
            if edge is None:
                raise ValueError("the test " + test + " takes an edge name")
        else:
            if target is not None:
                raise ValueError("the test " + test + " takes no target")
            edge = None
        try:
            return spec[0](inst, facts.scope, edge, facts, meter)
        except BudgetHit as hit:
            return T.unknown("budget: " + hit.unit)

    def check(self, inst, claim, certificate, context, meter):
        return K.check(inst, claim, certificate, context, meter)

    def encode(self, inst):
        return [inst.n, inst.symmetric, [list(r) for r in inst.c]]
