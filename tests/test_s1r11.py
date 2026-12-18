"""Tests for card S1-R11 (Codex Q's scoped recheck of S1-R10, 2026-12-17-CODEX-Q-SKEINLAB-S1-R10-RECHECK). As before,
every refusal has a permanent negative test beside a passing control. The threat model is unchanged: accidental drift,
not a hostile author.

Words, in mathematical terms: the *entry* is the statement that starts the command line when run_all.py is run as a
program (dispatchwalk.ENTRY); a function's *header* is what Python evaluates when it defines the function (its
decorators, defaults and annotations), as opposed to its *body*, evaluated when it is called; a *pair instruction*
names two frame variables and carries the span of the first only.

- The finding (the inverse of the entry's guard was exempt): Q's measured pairs end to end (EntryRuns: target_entry_peek
  and the guard compared with "unused" refused both ways; target_entry_tracked, the control, binds the data file), and
  the guard's forms statically (MainGuard: the inverse, equality with an else, a helper under the guard, a near copy of
  the entry; the shipped entry is exempt).
- The same pattern in housekeeping functions (Header): a header runs on import and is checked; the body stays exempt.
- Note 2 (Instructions): the instructions are an allow-list, equal to this interpreter's own lists; an unclassified
  instruction, or one with an argument laid out otherwise, is refused.
- Note 1 (Pairs): a name carried by a pair instruction is a frame name, decided by the compiler, exactly as Python runs
  it; and both arms of `if __debug__` are compiled (Levels).
"""
import dis
import textwrap
import unittest
from unittest import mock

import run_all
import tests.test_s1r7 as r7
from skeinlab import dispatchwalk
import tests.test_s1r10 as r10      # the module, so its test classes are not collected again here

P = "os.path.join(ROOT, 'choice')"
GUARD = ('if __name__ {test}:\n    def option(): return enabled(' + P + ')\n'
         'else:\n    def option(): return False\n')


class EntryRuns(r7.LemmaFixture):
    """Q's measured pairs, end to end: the guard at the top level, and the lemma calling ST.configure(option())."""
    CALLS = dict(r7.CALLS, entry="ST.configure(option())\n", unused="ST.configure(option())\n")
    TOPS = {"entry": GUARD.format(test='!= "__main__"'), "unused": GUARD.format(test='!= "unused"')}
    DENOTES = "stage code uses the name enabled, which denotes skeinlab.util.peek_exists"

    def test_target_entry_peek_is_refused_both_ways(self):
        self.refused_both_ways("entry", self.DENOTES)

    def test_the_guard_compared_with_unused_is_refused_both_ways(self):
        self.refused_both_ways("unused", self.DENOTES)

    def test_target_entry_tracked_the_control_binds_the_data_file(self):
        self.tracked_pair("entry")


class Static(unittest.TestCase):
    TOP, WHERE = r7.ClassBodyScope.TOP, r7.ClassBodyScope.WHERE
    PEEK, TRACKED = r7.ClassBodyScope.PEEK, r7.ClassBodyScope.TRACKED
    DENOTES = "which denotes skeinlab.util.peek_exists"

    @classmethod
    def setUpClass(cls):
        with open(run_all.__file__, encoding="utf-8") as fh:
            cls.source = fh.read()

    def refusal(self, top, lines="", housekeeping=()):
        """run_all.py with `top` (the alias's import, then top-level lines) before `import copy` and `lines` at the
        start of a6_lemma, checked with the housekeeping functions plus `housekeeping`."""
        self.assertEqual((self.source.count(self.TOP), self.source.count(self.WHERE)), (1, 1))
        text = self.source.replace(self.TOP, top + "\n" + self.TOP, 1)
        if lines:
            text = text.replace(self.WHERE, self.WHERE + "    " + lines + "\n", 1)
        return dispatchwalk.dispatcher_refusal(text, run_all.HOUSEKEEPING + tuple(housekeeping), r7.ROOT)


class MainGuard(Static):
    """The finding statically: only the exact entry is exempt."""
    STAGE = "stage code (names the housekeeping function launch|reads sys.exit, which is not among)"
    CASES = [   # (name, top-level lines)
        ("the inverse guard with an else (Q's)", GUARD.format(test='!= "__main__"')),
        ("equality with an else", 'if __name__ == "__main__":\n    pass\nelse:\n    def option(): return enabled('
         + P + ')\n'),
        ("equality, the other way round", 'if "__main__" == __name__:\n    def option(): return enabled(' + P + ')\n'),
    ]

    def test_each_guard_but_the_entry_is_checked(self):
        for name, top in self.CASES:
            got = self.refusal(self.PEEK + "\n" + top)
            self.assertIsNotNone(got, name)
            self.assertIn(self.DENOTES, got, name)
            self.assertIsNone(self.refusal(self.TRACKED + "\n" + top), name + " (control)")

    def test_a_helper_under_the_entry_guard_is_checked(self):
        top = ('if __name__ == "__main__":\n    def option(): return enabled(' + P + ')\n'
               '    sys.exit(launch(sys.argv[1:]))\n')
        self.assertIsNotNone(self.refusal(self.PEEK + "\n" + top))
        # with the tracked alias the statement is still stage code, so its call of launch (or of sys.exit, which the
        # walk may meet first) is refused for that
        got = self.refusal(self.TRACKED + "\n" + top)
        self.assertIsNotNone(got)
        self.assertRegex(got, self.STAGE)

    def test_only_the_exact_entry_is_exempt(self):
        import ast
        tree = ast.parse(self.source)
        last = tree.body[-1]
        self.assertTrue(dispatchwalk._main_block(last))
        self.assertIsNone(run_all.DISPATCHER_CODE_REFUSAL)          # the shipped dispatcher, with its entry, passes
        for near in ('if __name__ == "__main__":\n    sys.exit(launch(sys.argv[2:]))\n',
                     'if __name__ != "__main__":\n    sys.exit(launch(sys.argv[1:]))\n',
                     'if __name__ == "__main__":\n    sys.exit(launch(sys.argv[1:]))\nelse:\n    pass\n',
                     'if __name__ == "__main__":\n    launch(sys.argv[1:])\n    sys.exit(launch(sys.argv[1:]))\n'):
            self.assertFalse(dispatchwalk._main_block(ast.parse(near).body[0]), near)
            got = self.refusal(self.TRACKED + "\n" + near)
            self.assertIsNotNone(got, near)
            self.assertRegex(got, self.STAGE, near)


class Header(Static):
    """A housekeeping function's header runs on import and is checked; its body stays exempt."""
    CASES = [
        ("a default", "def helper(x=enabled(" + P + ")):\n    return x\n"),
        ("a decorator", "def wrap(v):\n    return lambda f: f\n@wrap(enabled(" + P + "))\ndef helper():\n    return 0\n"),
        ("an annotation", "def helper(x: enabled(" + P + ") = 0):\n    return x\n"),
    ]

    def test_a_header_is_stage_code(self):
        for name, top in self.CASES:
            got = self.refusal(self.PEEK + "\n" + top, housekeeping=("helper",))
            self.assertIsNotNone(got, name)
            self.assertIn(self.DENOTES, got, name)
            control = self.refusal(self.TRACKED + "\n" + top, housekeeping=("helper",))
            if name == "a decorator":       # card S1-R12: a housekeeping function may have no decorator at all
                self.assertIsNotNone(control, name)
                self.assertIn("the housekeeping function helper has a decorator", control, name)
            else:
                self.assertIsNone(control, name + " (control)")

    def test_the_body_stays_exempt(self):
        top = "def helper():\n    return enabled(" + P + ")\n"
        self.assertIsNone(self.refusal(self.PEEK + "\n" + top, housekeeping=("helper",)))
        got = self.refusal(self.PEEK + "\n" + top)          # the same function, not housekeeping: checked
        self.assertIsNotNone(got)
        self.assertIn(self.DENOTES, got)


class Instructions(Static):
    """Note 2: the allow-list against this interpreter, and what happens to an instruction it does not list."""
    LINES = "marked = enabled(" + P + ")"

    def test_the_lists_equal_this_interpreters(self):
        named = {dis.opname[o] for o in dis.hasname + dis.haslocal + dis.hasfree}
        self.assertEqual(named, dispatchwalk.NAMED_OPS)
        loads = {op for op in dis.opmap if "LOAD" in op}
        self.assertEqual(loads, {op for op in dispatchwalk.NAMED_OPS | dispatchwalk.NAMELESS_LOADS if "LOAD" in op})
        parts = (dispatchwalk.MODULE_READS, dispatchwalk.LOCAL_OPS, dispatchwalk.LOCAL_PAIRS, dispatchwalk.OTHER_NAMED,
                 dispatchwalk.MODULE_WRITES, dispatchwalk.NAMELESS_LOADS)
        self.assertEqual(sum(len(s) for s in parts), len(set().union(*parts)))      # disjoint

    def altered(self, change):
        real = dis.get_instructions

        def instructions(code):
            for ins in real(code):
                yield change(ins) if (ins.opname, ins.argval) == ("LOAD_GLOBAL", "enabled") else ins
        with mock.patch.object(dispatchwalk.dis, "get_instructions", instructions):
            return self.refusal(self.TRACKED, self.LINES)

    def test_the_control_passes(self):
        self.assertIsNone(self.altered(lambda ins: ins))

    def test_an_unclassified_instruction_is_refused(self):
        for opname, opcode in (("LOAD_MODULE_VALUE", 0), ("LOAD_NAME_ADAPTIVE", 0),       # by name (Q's examples)
                               ("PUSH_GLOBAL", dis.opmap["LOAD_GLOBAL"])):               # by dis's lists
            got = self.altered(lambda ins: ins._replace(opname=opname, opcode=opcode))
            self.assertIsNotNone(got, opname)
            self.assertIn("the instruction " + opname + ", which dispatchwalk does not classify", got)

    def test_an_argument_laid_out_otherwise_is_refused(self):
        got = self.altered(lambda ins: ins._replace(argval=("enabled", "other")))
        self.assertIsNotNone(got)
        self.assertIn("the instruction LOAD_GLOBAL with an argument dispatchwalk does not expect", got)


class Pairs(Static):
    """Note 1: a name a pair instruction carries, decided by the compiler, exactly as Python runs it."""
    FORMS = [   # (name, function body, whether a pair instruction carries enabled)
        ("Q's default_local_pair: bound by := in a method default, read second in a pair",
         "def f(self, x=(enabled := 0)): return x\nx0 = 1\nv = (x0, enabled)", True),
        ("Q's two_loads: bound plainly, read second in a pair", "x0 = 1\nenabled = 2\nv = x0 + enabled", True),
        ("not bound: the import, read after a local (no pair)", "x0 = 1\nv = (x0, enabled('choice'))", False),
    ]

    def test_the_check_agrees_with_python(self):
        for name, body, pair in self.FORMS:
            code = compile("def probe():\n" + textwrap.indent(body, "    ") + "\n", "fragment", "exec")
            probe = [c for c in code.co_consts if hasattr(c, "co_code")][0]
            carried = any(ins.opname in dispatchwalk.LOCAL_PAIRS and "enabled" in ins.argval
                          for ins in dis.get_instructions(probe))
            self.assertEqual(carried, pair, name)
            called = r10.Differential.python_calls(body)
            got = self.refusal(self.PEEK, textwrap.indent(body, "    ")[4:])
            if called:
                self.assertIsNotNone(got, name)
                self.assertIn(self.DENOTES, got, name)
            else:
                self.assertIsNone(got, name)
            self.assertIsNone(self.refusal(self.TRACKED, textwrap.indent(body, "    ")[4:]), name + " (control)")


class Levels(Static):
    """Both arms of `if __debug__` are compiled: S1-R9's class case, in the arm only -O runs, is refused."""
    LINES = ("enabled = 1\n    if not __debug__:\n        class Options:\n            short = enabled(" + P + ")\n"
             "            def f(self, x=(enabled := 0)): return x")

    def test_the_arm_only_optimisation_runs_is_checked(self):
        got = self.refusal(self.PEEK, self.LINES)
        self.assertIsNotNone(got)
        self.assertIn(self.DENOTES, got)
        self.assertIsNone(self.refusal(self.TRACKED, self.LINES))


if __name__ == "__main__":
    unittest.main()
