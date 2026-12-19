"""Known ranks, independent uncompressed rows, and KR-Q refusal controls."""

import ast
import inspect
from itertools import permutations, product
import json
from pathlib import Path
import unittest
from unittest.mock import patch

from skeinlab import krylov_orbit_check as checker
from skeinlab.krylov_orbit import propose_krylov_orbit


MESSAGES = {
    "T_TYPE": "t must be an exact int",
    "T_RANGE": "t must be even and in 2..20",
    "A_TYPE": "matrix must be an exact tuple",
    "A_ROWS": "matrix row count disagrees with type count",
    "ROW_TYPE": "matrix rows must be exact tuples",
    "ROW_SIZE": "matrix rows must match type count",
    "ENTRY_TYPE": "matrix entries must be exact ints",
    "ENTRY_SIGN": "matrix entries must be nonnegative",
    "O_TYPE": "orbit counts must be an exact tuple",
    "O_SIZE": "orbit count tuple must match type count",
    "COUNT_TYPE": "orbit counts must be exact ints",
    "COUNT_SIGN": "orbit counts must be positive",
    "Q_TYPE": "polynomial must be an exact tuple",
    "Q_SIZE": "polynomial coefficient count must be in 1..p+1",
    "COEFF_TYPE": "polynomial coefficients must be exact ints",
    "Q_LEAD": "polynomial must have no trailing zero",
    "Q0": "zero constant",
    "D": "independent quotient constructions disagree",
    "A": "incorrect offered matrix",
    "O": "incorrect offered orbit counts",
    "K": "nonzero quotient Krylov residual",
    "DIV": "trace numerator is not divisible by q0",
    "RANGE": "kernel dimension is outside 0..N",
    "MASS": "orbit populations do not sum to N",
    "DEGREE": "quotient row total differs from D",
    "BALANCE": "quotient violates weighted reciprocity",
}


def _message(code):
    return code + ": " + MESSAGES[code]


def _product(xs):
    out = 1
    for x in xs:
        out *= x
    return out


class DerivedTuple(tuple):
    pass


class DerivedInt(int):
    pass


def raw_row(parts, labels):
    """List the oriented R cycles and measure B-union types on original vertices."""
    pairs = []
    a = 0
    for k in parts:
        pairs.extend((a + 2 * i + 1, a + 2 * ((i + 1) % k))
                     for i in range(k))
        a += 2 * k
    counts = {}
    partner = [0] * a
    for order in permutations(pairs[1:]):
        for directions in product((0, 1), repeat=len(order)):
            prev = pairs[0][1]
            for edge, direction in zip(order, directions):
                endpoint = edge[direction]
                partner[prev] = endpoint
                partner[endpoint] = prev
                prev = edge[1 - direction]
            partner[prev] = pairs[0][0]
            partner[pairs[0][0]] = prev
            seen = set()
            p = []
            for x in range(a):
                if x in seen:
                    continue
                y, k = x, 0
                while True:
                    b = y ^ 1
                    seen.update((y, b))
                    y = partner[b]
                    k += 1
                    if y == x:
                        break
                p.append(k)
            key = tuple(sorted(p))
            counts[key] = counts.get(key, 0) + 1
    return tuple(counts.get(q, 0) for q in labels)


def _published_rank(t):
    return {
        2: 1, 4: 3, 6: 15, 8: 105, 10: 945, 12: 9933,
        14: 114114, 16: 1383525, 18: 17393805,
    }[t]


class OrbitChecks(unittest.TestCase):
    def test_controls_and_orbit_totals(self):
        for t in range(2, 19, 2):
            with self.subTest(t=t):
                a, counts, q = propose_krylov_orbit(t)
                out = checker.check_krylov_orbit(t, a, counts, q)
                population = _product(range(1, t, 2))
                want = _published_rank(t)
                self.assertEqual(out["rank"], want)
                self.assertEqual(out["kernel_dimension"], population - want)
                self.assertEqual(sum(counts), out["N"])
                self.assertEqual(set(map(sum, a)), {out["D"]})
                for i, row in enumerate(a):
                    for j, count in enumerate(row):
                        self.assertEqual(counts[i] * count, counts[j] * a[j][i])

    def test_pinned_twelve(self):
        path = Path(__file__).resolve().parents[1].joinpath(
            "results", "a6a", "matchings-rank-t12.json")
        stored = json.loads(path.read_text(encoding="utf-8"))
        args = propose_krylov_orbit(12)
        out = checker.check_krylov_orbit(12, *args)
        for key in ("N", "D", "q0", "u0", "rank", "kernel_dimension"):
            self.assertEqual(out[key], int(stored["check"][key]), key)
        self.assertEqual(args[2], tuple(map(int, stored["q"])))
        self.assertEqual(out["degree"], stored["degree"])  # degree of xq
        self.assertEqual(out["types"], stored["types"])
        # Counts the represented full-matrix support; not a claim it was walked.
        self.assertEqual(out["D"] * out["N"], stored["check"]["entries_checked"])

    def test_raw_uncompressed_cycle_rows(self):
        for n in range(1, 8):
            labels, a, counts = checker.contraction_rows(n)
            self.assertEqual(tuple(raw_row(p, labels) for p in labels), a, n)
            self.assertEqual(sum(counts), _product(range(1, 2 * n, 2)), n)
            self.assertEqual(set(map(sum, a)),
                             {2 ** (n - 1) * _product(range(1, n))}, n)


def mutation_cases():
    # Each row gives the exact accepted rank or the exact new first refusal
    # when that guard, and only that guard, is removed. No crash counts.
    a, counts, q = propose_krylov_orbit(4)
    kinds = ((1, 1), (2,))
    two_i = ((2, 0), (0, 2))
    bad_a = ((a[0][0] + 1, a[0][1]), a[1])
    pop2 = (1, 2)
    pop3 = (1, 6, 8)
    kinds3 = ((1, 1, 1), (1, 2), (3,))
    # Both constructors produce this matrix in the injection. Its balanced
    # rows sum to 8 and populations sum to 15. Exact kernel ratio is 90/7.
    balanced_div = ((0, 0, 8), (0, 0, 8), (1, 6, 1))
    # Rows sum to 8 and the trace ratio is the integer -15, but reciprocity fails.
    range_a = ((0, 0, 8), (3, 3, 2), (2, 2, 4))
    degree_a = ((1, 0), (0, 1))
    balance_a = ((0, 2), (2, 0))
    negative_a = ((-2, 4), (2, 0))
    return {
        "T_TYPE": ((DerivedInt(4), a, counts, q), {}, ("rank", 3)),
        "T_RANGE": ((3,) + propose_krylov_orbit(2), {}, ("rank", 1)),
        "A_TYPE": ((4, DerivedTuple(a), counts, q), {}, ("rank", 3)),
        "A_ROWS": ((4, a[:1], counts, q), {}, ("refusal", "A")),
        "ROW_TYPE": ((4, (DerivedTuple(a[0]), a[1]), counts, q), {}, ("rank", 3)),
        "ROW_SIZE": ((4, (a[0][:1], a[1]), counts, q), {}, ("refusal", "A")),
        "ENTRY_TYPE": ((4, ((False, a[0][1]), a[1]), counts, q), {}, ("rank", 3)),
        "ENTRY_SIGN": ((4, negative_a, pop2, (-8, 2, 1)),
                       _both(kinds, negative_a, pop2), ("rank", 3)),
        "O_TYPE": ((4, a, DerivedTuple(counts), q), {}, ("rank", 3)),
        "O_SIZE": ((4, a, counts[:1], q), {}, ("refusal", "O")),
        "COUNT_TYPE": ((4, a, (True, counts[1]), q), {}, ("rank", 3)),
        "COUNT_SIGN": ((4, two_i, (0, 3), (-2, 1)),
                       _both(kinds, two_i, (0, 3)), ("rank", 3)),
        "Q_TYPE": ((4, a, counts, DerivedTuple(q)), {}, ("rank", 3)),
        "Q_SIZE": ((4, a, counts, (q[0], q[1], q[2] + q[0], q[1], q[2])),
                   {}, ("rank", 3)),
        "COEFF_TYPE": ((4, a, counts, q[:-1] + (DerivedInt(q[-1]),)), {}, ("rank", 3)),
        "Q_LEAD": ((4, two_i, pop2, (-2, 1, 0)),
                   _both(kinds, two_i, pop2), ("rank", 3)),
        "Q0": ((4, a, counts, (0, 1)), {}, ("refusal", "K")),
        "D": ((4, a, counts, q), {"contraction_rows": (kinds, bad_a, counts)}, ("rank", 3)),
        "A": ((4, two_i, counts, q), {}, ("rank", 3)),
        "O": ((4, two_i, (2, 1), (-2, 1)), _both(kinds, two_i, pop2), ("rank", 3)),
        "K": ((4, a, counts, (1,)), {}, ("rank", 0)),
        "DIV": ((6, balanced_div, pop3, (-56, -1, 1)),
                _both(kinds3, balanced_div, pop3), ("rank", 3)),
        "RANGE": ((6, range_a, pop3, (-8, -7, 1)),
                  _both(kinds3, range_a, pop3), ("refusal", "BALANCE")),
        "MASS": ((4, a, (2, 4), q), _both(kinds, a, (2, 4)), ("rank", 3)),
        "DEGREE": ((4, degree_a, pop2, (-1, 1)),
                   _both(kinds, degree_a, pop2), ("rank", 3)),
        "BALANCE": ((4, balance_a, pop2, (-4, 0, 1)),
                    _both(kinds, balance_a, pop2), ("rank", 3)),
    }


def _both(kinds, a, counts):
    return {"path_rows": (kinds, a, counts), "contraction_rows": (kinds, a, counts)}


def _constant(value):
    def build(_n):
        return value
    return build


def _call(check, args, injections):
    if not injections:
        return check(*args)
    overrides = {name: _constant(value) for name, value in injections.items()}
    with patch.dict(check.__globals__, overrides):
        return check(*args)


def _current_check_source():
    return inspect.getsource(checker.check_krylov_orbit)


def _refusal_nodes(tree):
    nodes = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.Raise):
            if (not isinstance(node.exc, ast.Call) or
                    not isinstance(node.exc.func, ast.Name) or
                    node.exc.func.id != "OrbitRefused" or len(node.exc.args) != 1 or
                    not isinstance(node.exc.args[0], ast.Constant) or
                    type(node.exc.args[0].value) is not str):
                raise AssertionError("an untracked syntactic refusal")
            message = node.exc.args[0].value
            code = message.split(": ", 1)[0]
            if code in nodes or code not in MESSAGES or message != _message(code):
                raise AssertionError("duplicate, unknown or changed guard " + message)
            nodes[code] = node
    return nodes


def _delete_one(source, target):
    tree = ast.parse(source)
    nodes = _refusal_nodes(tree)
    original = nodes[target]
    tree = _Remove(original).visit(tree)
    if set(_refusal_nodes(tree)) != set(nodes) - {target}:
        raise AssertionError("mutation removed more than one guard")
    namespace = dict(checker.__dict__)
    exec(compile(tree, "<KRQ refusal deletion>", "exec"), namespace)
    return namespace["check_krylov_orbit"]


class _Remove(ast.NodeTransformer):
    def __init__(self, target):
        self.target = target

    def visit_Raise(self, node):
        if node is self.target:
            return ast.copy_location(ast.Pass(), node)
        return node


class OrbitRefusals(unittest.TestCase):
    def _exact(self, check, code, args, overrides):
        with self.assertRaises(checker.OrbitRefused) as caught:
            _call(check, args, overrides)
        self.assertIs(type(caught.exception), checker.OrbitRefused)
        self.assertEqual(str(caught.exception), _message(code))

    def test_negatives_and_mutants_cover_each_refusal(self):
        source = _current_check_source()
        cases = mutation_cases()
        self.assertEqual(set(MESSAGES), set(cases))
        self.assertEqual(set(_refusal_nodes(ast.parse(source))), set(cases))
        for code, (args, overrides, expected) in cases.items():
            with self.subTest(guard=code):
                self._exact(checker.check_krylov_orbit, code, args, overrides)
                check = _delete_one(source, code)
                kind, value = expected
                if kind == "rank":
                    self.assertEqual(_call(check, args, overrides)["rank"], value)
                else:
                    self.assertNotEqual(value, code)
                    self._exact(check, value, args, overrides)
                print("mutation", code, "killed; without guard:", kind, value)

    def test_additional_exact_shape_and_type_refusals(self):
        a, c, q = propose_krylov_orbit(4)
        cases = (
            ("T_TYPE", (True, a, c, q)),
            ("T_TYPE", ("4", a, c, q)),
            ("T_RANGE", (0, a, c, q)),
            ("T_RANGE", (1, a, c, q)),
            ("T_RANGE", (5, a, c, q)),
            ("T_RANGE", (22, a, c, q)),
            ("T_RANGE", (-2, a, c, q)),
            ("A_TYPE", (4, list(a), c, q)),
            ("A_ROWS", (4, a + (a[0],), c, q)),
            ("ROW_TYPE", (4, (a[0], list(a[1])), c, q)),
            ("ROW_SIZE", (4, (a[0], a[1] + (0,)), c, q)),
            ("ENTRY_TYPE", (4, (a[0], ("1", a[1][1])), c, q)),
            ("ENTRY_TYPE", (4, (a[0], (DerivedInt(1), a[1][1])), c, q)),
            ("O_TYPE", (4, a, list(c), q)),
            ("O_SIZE", (4, a, c + (1,), q)),
            ("COUNT_TYPE", (4, a, (c[0], DerivedInt(c[1])), q)),
            ("COUNT_TYPE", (4, a, (c[0], "2"), q)),
            ("COUNT_SIGN", (4, a, (c[0], -1), q)),
            ("Q_TYPE", (4, a, c, list(q))),
            ("Q_SIZE", (4, a, c, ())),
            ("COEFF_TYPE", (4, a, c, q[:-1] + (True,))),
            ("COEFF_TYPE", (4, a, c, q[:-1] + ("1",))),
            ("Q0", (4, a, c, (0,))),
        )
        for code, args in cases:
            with self.subTest(code=code, args=args):
                self._exact(checker.check_krylov_orbit, code, args, {})

    def test_constructor_disagreement_in_labels_and_counts(self):
        a, c, q = propose_krylov_orbit(4)
        for built in ((((2,), (1, 1)), a, c), (((1, 1), (2,)), a, (2, 1))):
            self._exact(checker.check_krylov_orbit, "D", (4, a, c, q),
                        {"contraction_rows": built})

    def test_skeinrev_shared_divisibility_regression(self):
        a = ((1, 1), (1, 1))
        args = (4, a, (1, 2), (2, -1))
        overrides = _both(((1, 1), (2,)), a, (1, 2))
        self._exact(checker.check_krylov_orbit, "DIV", args, overrides)
        # This witness additionally violates independent weighted reciprocity.
        # The separate balanced t=6 DIV witness has no other refusal.
        self._exact(_delete_one(_current_check_source(), "DIV"), "BALANCE",
                    args, overrides)

    def test_range_upper_bound(self):
        a = ((0, 0, 8), (2, 4, 2), (1, 2, 5))
        c = (1, 6, 8)
        self._exact(checker.check_krylov_orbit, "RANGE", (6, a, c, (8, -9, 1)),
                    _both(((1, 1, 1), (1, 2), (3,)), a, c))

    def test_skeinrev_weaker_condition_inputs(self):
        """Card 0007, from Claude SkeinRev's review of R1 (section 3): four inputs that the refusals K, DEGREE and
        BALANCE reject, and that the same refusals weakened (K blind at the base coordinate; DEGREE on the first row
        only, or on all but the first; BALANCE on the base column only) would accept with a rank."""
        a, c, _ = propose_krylov_orbit(4)
        self._exact(checker.check_krylov_orbit, "K", (4, a, c, (-1, 1)), {})
        kinds = ((1, 1), (2,))
        for bad, q in ((((0, 2), (1, 0)), (-2, 0, 1)), (((1, 2), (1, 1)), (-1, -2, 1))):
            self._exact(checker.check_krylov_orbit, "DEGREE", (4, bad, (1, 2), q), _both(kinds, bad, (1, 2)))
        bad = ((0, 0, 8), (0, 0, 8), (1, 0, 7))
        self._exact(checker.check_krylov_orbit, "BALANCE", (6, bad, (1, 6, 8), (-8, -7, 1)),
                    _both(((1, 1, 1), (1, 2), (3,)), bad, (1, 6, 8)))


if __name__ == "__main__":
    unittest.main()
