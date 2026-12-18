"""Tests for card S1-R10 (Codex Q's scoped recheck of S1-R9, 2026-12-17-CODEX-Q-SKEINLAB-S1-R9-RECHECK). As before,
every refusal has a permanent negative test beside a passing control. The threat model is unchanged: accidental drift,
not a hostile author.

Words, in mathematical terms: a *module read* is an instruction of the compiled code that looks a name up in the
module's namespace (dispatchwalk.MODULE_READS); a *recording stand-in* is a callable bound to the imported name at the
module's top level that records each call, so a run shows whether Python reached the module's name. A *differential*
test runs the same fragment twice, once checked by the dispatcher's check and once executed by Python with the
stand-in, and requires the two to agree: refused with the peek alias exactly when Python called the module's name.

- The finding (a binding in an expression the class evaluates hid an import read): Q's measured pairs end to end
  (DefaultRuns: target_default_peek, and the enclosing local renamed, refused both ways; target_default_tracked, the
  control, binds the data file).
- Q's 16 binding forms (bindings.py), in a function, in a class body with an enclosing local and in one without, as a
  differential test against Python (Differential); it includes Q's four class cases (a method default, a lambda
  default, a nested class base, a method decorator), each with and without the enclosing local.
- The check fails closed where it cannot place a module read (Placement): a read at a span no judged name has, and a
  read without a span, are refused. (Card S1-R11 replaced S1-R10's rule for unknown LOAD instructions by an allow-list;
  test_which_instructions_read_the_module now checks the classification.)
"""
import contextlib
import textwrap
import unittest
from unittest import mock

import run_all
import tests.test_s1r7 as r7
from skeinlab import dispatchwalk


def default_form(outer):
    """Q's fixture (probes.py target_default_*), with the enclosing function's local named outer."""
    return (outer + " = 1\n    class Options:\n        short = enabled(os.path.join(ROOT, 'choice'))\n"
            "        def f(self, x=(enabled := 0)): return x\n    ST.configure(Options.short)\n")


class DefaultRuns(r7.LemmaFixture):
    """Q's measured pairs, end to end in the single-lemma scratch repository of S1-R7 to S1-R9."""
    CALLS = dict(r7.CALLS, default=default_form("enabled"), renamed=default_form("local"))
    DENOTES = "stage code uses the name enabled, which denotes skeinlab.util.peek_exists"

    def test_target_default_peek_is_refused_both_ways(self):
        self.refused_both_ways("default", self.DENOTES)

    def test_target_renamed_peek_is_refused_both_ways(self):
        self.refused_both_ways("renamed", self.DENOTES)

    def test_target_default_tracked_the_control_binds_the_data_file(self):
        self.tracked_pair("default")


FORMS = {   # Q's bindings.py, each binding `enabled` after a read of it
    "for": "for enabled in (1,): pass",
    "for_tuple": "for x, *enabled in [(1, 2)]: pass",
    "for_index": "for flags[enabled('choice')] in (1,): pass",
    "match": "match 1:\n    case enabled: pass",
    "match_star": "match [1]:\n    case [*enabled]: pass",
    "match_rest": "match {}:\n    case {**enabled}: pass",
    "except": "try: raise ValueError()\nexcept ValueError as enabled: pass",
    "with": "with cm as enabled: pass",
    "walrus": "v = (enabled := 0)",
    "method_default": "def f(self, x=(enabled := 0)): return x",
    "lambda_default": "f = lambda x=(enabled := 0): x",
    "class_base": "class Child((enabled := object)): pass",
    "method_decorator": "@(enabled := identity)\ndef f(self): pass",
    "comprehension": "v = [enabled for enabled in (1,)]",
    "del": "enabled = 1\ndel enabled",
    "annotation": "enabled: int",
}
PLACES = {   # how the read and the form are placed in the function's body
    "function": lambda body: body,
    "class": lambda body: "class Options:\n" + textwrap.indent(body, "    "),
    "class with an enclosing local": lambda body: "enabled = lambda p: False\nclass Options:\n" +
                                                  textwrap.indent(body, "    "),
}


class Differential(unittest.TestCase):
    """Q's new idea as a general test: each fragment, checked and executed, must agree."""
    refusal = r7.ClassBodyScope.refusal
    TOP, WHERE = r7.ClassBodyScope.TOP, r7.ClassBodyScope.WHERE
    PEEK, TRACKED = r7.ClassBodyScope.PEEK, r7.ClassBodyScope.TRACKED
    DENOTES = "which denotes skeinlab.util.peek_exists"

    @classmethod
    def setUpClass(cls):
        with open(run_all.__file__, encoding="utf-8") as fh:
            cls.source = fh.read()

    @staticmethod
    def python_calls(body):
        """True if Python, running the body as a function's, calls the module's `enabled` (an unbound local is no
        call)."""
        seen = []
        env = {"enabled": lambda p: seen.append(p) or True, "flags": [0, 0], "cm": contextlib.nullcontext(1),
               "identity": lambda f: f}
        exec(compile("def probe():\n" + textwrap.indent(body, "    ") + "\n", "fragment", "exec"), env)
        try:
            env["probe"]()
        except UnboundLocalError:
            pass
        return bool(seen)

    def test_the_check_refuses_exactly_where_python_reads_the_import(self):
        counts = {"called": 0, "not called": 0}
        for name, form in FORMS.items():
            for place, put in PLACES.items():
                body = put("short = enabled('choice')\n" + form)
                lines = textwrap.indent(body, "    ")[4:]
                called = self.python_calls(body)
                counts["called" if called else "not called"] += 1
                got = self.refusal(self.PEEK, lines)
                label = name + " in a " + place + (" (Python calls the import)" if called else " (it does not)")
                if called:
                    self.assertIsNotNone(got, label)
                    self.assertIn(self.DENOTES, got, label)
                else:
                    self.assertIsNone(got, label)
                self.assertIsNone(self.refusal(self.TRACKED, lines), label + " (control)")
        # both outcomes occur, so neither assertion is vacuous: the 16 class cases without a local call it; with the
        # enclosing local, all but for_index and comprehension (which bind nothing in the class) do; in a function,
        # only for_index and comprehension do (the other 14 bind the name there, so the read is an unbound local)
        self.assertEqual(counts, {"called": 32, "not called": 16}, counts)

    def test_q_four_class_cases_with_and_without_the_enclosing_local(self):
        for name in ("method_default", "lambda_default", "class_base", "method_decorator"):
            for place in ("class", "class with an enclosing local"):
                body = PLACES[place]("short = enabled('choice')\n" + FORMS[name])
                lines = textwrap.indent(body, "    ")[4:]
                self.assertTrue(self.python_calls(body), name)
                got = self.refusal(self.PEEK, lines)
                self.assertIsNotNone(got, name + " in a " + place)
                self.assertIn(self.DENOTES, got, name + " in a " + place)
                self.assertIsNone(self.refusal(self.TRACKED, lines), name + " in a " + place + " (control)")


class Placement(unittest.TestCase):
    """A module read the check cannot place is refused (the compiler's reads altered, as a future compiler might)."""
    refusal = r7.ClassBodyScope.refusal
    TOP, WHERE = r7.ClassBodyScope.TOP, r7.ClassBodyScope.WHERE
    TRACKED = r7.ClassBodyScope.TRACKED
    LINES = "marked = enabled(os.path.join(ROOT, 'choice'))"
    real = staticmethod(dispatchwalk._compiled_names)

    @classmethod
    def setUpClass(cls):
        with open(run_all.__file__, encoding="utf-8") as fh:
            cls.source = fh.read()

    def altered(self, change):
        def compiled(source):
            reads, local, paired, bad = self.real(source)        # card S1-R11: four values
            return {change(r) if r[0] == "enabled" else r for r in reads}, local, paired, bad
        with mock.patch.object(dispatchwalk, "_compiled_names", compiled):
            return self.refusal(self.TRACKED, self.LINES)

    def test_the_control_passes(self):
        self.assertIsNone(self.altered(lambda r: r))

    def test_a_read_at_a_span_no_judged_name_has_is_refused(self):
        got = self.altered(lambda r: r[:3] + (r[3] + 1, r[4] + 1))
        self.assertIsNotNone(got)
        self.assertIn("reads the name enabled from the module at column", got)
        self.assertIn("where this check places no read of it", got)

    def test_a_read_without_a_span_is_refused(self):
        got = self.altered(lambda r: (r[0], None, None, None, None))
        self.assertIsNotNone(got)
        self.assertIn("at a place Python does not give", got)

    def test_which_instructions_read_the_module(self):
        # card S1-R11: S1-R10's spelling rule for unknown instructions is replaced by an allow-list (tests/test_s1r11.py
        # Instructions: an unknown instruction is refused, whatever its name)
        self.assertEqual(dispatchwalk.MODULE_READS, {"LOAD_GLOBAL", "LOAD_NAME", "LOAD_FROM_DICT_OR_GLOBALS"})
        for op in ("LOAD_FAST", "LOAD_DEREF", "LOAD_FROM_DICT_OR_DEREF", "STORE_NAME"):
            self.assertIn(op, dispatchwalk.LOCAL_OPS)
        self.assertIn("LOAD_ATTR", dispatchwalk.OTHER_NAMED)
        self.assertIn("LOAD_CONST", dispatchwalk.NAMELESS_LOADS)


if __name__ == "__main__":
    unittest.main()
