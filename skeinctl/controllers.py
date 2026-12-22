"""Two trivial controllers, to prove the harness. Neither is a decision policy: one follows a fixed order, the
other draws uniformly by a hash rule from a recorded seed. A controller is a function from (public description,
history) to the next action (test, target) or None; it also carries ident, the JSON record of what it is, which
the harness logs and the held-out protocol freezes.

Both run a pair (test, target) at most once, leave alone every atom whose reading is no longer unknown, and stop
when nothing is left.
"""
from skeinlab.util import canonical_json, sha256_hex

from .facts import read_history

# The lab ladder's order (0073: JV, MAX3, 1-tree, SEC, COMB, X2, X3), after a tour and the root bound, without
# the two enumerations that decide what is left (LADDER) and with them (COMPLETE)
LADDER = {"prelude": ["NN", "TWOOPT", "ROOT"], "per_atom": ["JV", "MAX3", "TREE0", "SEC", "COMB", "X2", "X3"]}
COMPLETE = {"prelude": LADDER["prelude"], "per_atom": LADDER["per_atom"] + ["THRU"], "finale": ["REST"]}


def _targets(public):
    return {t["name"]: t["target"] for t in public["tests"]}


class FixedOrder:
    """The instance tests of `prelude` once each, in order; then, atom by atom in the kind's order, the tests of
    `per_atom` in order until the atom's reading is no longer unknown; then the instance tests of `finale` once
    each, while some atom is still unknown."""

    def __init__(self, prelude, per_atom, finale=(), label="fixed-order"):
        self.prelude, self.per_atom, self.finale = list(prelude), list(per_atom), list(finale)
        self.ident = {"name": label, "prelude": self.prelude, "per_atom": self.per_atom, "finale": self.finale,
                      "version": 1}

    def __call__(self, public, history):
        kinds = _targets(public)
        if (any(kinds.get(t) != "instance" for t in self.prelude + self.finale)
                or any(kinds.get(t) != "atom" for t in self.per_atom)):
            raise ValueError("a fixed order names instance tests in its prelude and finale and atom tests per atom")
        seen = read_history(public, history)
        for test in self.prelude:
            if (test, None) not in seen["tried"]:
                return test, None
        for atom in public["atoms"]:
            if seen["status"][atom] != "unknown":
                continue
            for test in self.per_atom:
                if (test, atom) not in seen["tried"]:
                    return test, atom
        if any(r == "unknown" for r in seen["status"].values()):
            for test in self.finale:
                if (test, None) not in seen["tried"]:
                    return test, None
        return None


class SeededRandom:
    """One of the pairs not yet run (instance tests; atom tests on atoms still unknown), by the hash rule: the
    pair at index SHA-256(canonical JSON of [seed, instance id, step]) mod the number of pairs (uniform up to the
    bias of a 256-bit number taken mod that count). Stops when no atom is unknown or no pair is left."""

    def __init__(self, seed, tests=None):
        self.seed, self.tests = seed, None if tests is None else list(tests)
        self.ident = {"name": "seeded-random", "seed": seed, "tests": self.tests, "version": 1}

    def __call__(self, public, history):
        seen = read_history(public, history)
        if all(r != "unknown" for r in seen["status"].values()):
            return None
        pairs = []
        for t in public["tests"]:
            if self.tests is not None and t["name"] not in self.tests:
                continue
            if t["target"] == "instance":
                pairs.append((t["name"], None))
            else:
                pairs += [(t["name"], a) for a in public["atoms"] if seen["status"][a] == "unknown"]
        pairs = [p for p in pairs if p not in seen["tried"]]
        if not pairs:
            return None
        draw = int(sha256_hex(canonical_json([self.seed, public["id"], len(history)])), 16)
        return pairs[draw % len(pairs)]
