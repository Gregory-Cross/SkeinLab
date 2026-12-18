"""Tests for card S1-R9 (Codex Q's scoped recheck of S1-R8, 2026-12-17-CODEX-Q-SKEINLAB-S1-R8-RECHECK). As before,
every refusal has a permanent negative test beside a passing control. The threat model is unchanged: accidental drift,
not a hostile author.

Words, in mathematical terms: an *inner* variable is one bound in a scope nested inside the expression under test (a
comprehension, a lambda or a function); it is *unrelated* to a read when the read lies outside that scope. A check is
*rename-invariant* when consistently renaming an unrelated inner variable (its binding and every use inside its scope)
leaves its decision unchanged, as it leaves the program's meaning unchanged.

- The finding (an inner comprehension's binding hid an outer read): Q's three measured pairs end to end (NestedRuns:
  target_nested_peek and target_renamed_peek refused both ways; target_nested_tracked, the control, binds the data
  file), and the general check Q proposed (RenameInvariance): for each of several forms in which an inner variable sits
  beside a read of the import, the decision with the inner variable named `enabled` (the import's own name), `item` and
  `other` is the same, refused with the peek alias and passing with the tracked one.
"""
import unittest

import run_all
import tests.test_s1r7 as r7

P = "os.path.join(ROOT, 'choice')"


def nested(inner):
    """Q's fixture, with the inner comprehension's variable named inner."""
    return ("flags = [False, False]\n    class Options:\n"
            "        marked = [None for flags[[" + inner + " for " + inner + " in (False, True)][enabled(" + P + ")]] "
            "in (True,)]\n        short = flags[1]\n    ST.configure(Options.short)\n")


class NestedRuns(r7.LemmaFixture):
    """Q's measured pairs (probes.py target_nested_peek, target_renamed_peek, target_nested_tracked)."""
    CALLS = dict(r7.CALLS, nested=nested("enabled"), renamed=nested("item"))
    DENOTES = "stage code uses the name enabled, which denotes skeinlab.util.peek_exists"

    def test_target_nested_peek_is_refused_both_ways(self):
        self.refused_both_ways("nested", self.DENOTES)

    def test_target_renamed_peek_is_refused_both_ways(self):
        self.refused_both_ways("renamed", self.DENOTES)

    def test_target_nested_tracked_the_control_binds_the_data_file(self):
        self.tracked_pair("nested")


class RenameInvariance(unittest.TestCase):
    """Q's proposal as a general scope test, with tests/test_s1r7.py's insertion into run_all.py."""
    refusal = r7.ClassBodyScope.refusal
    TOP, WHERE = r7.ClassBodyScope.TOP, r7.ClassBodyScope.WHERE
    PEEK, TRACKED = r7.ClassBodyScope.PEEK, r7.ClassBodyScope.TRACKED
    NAMES = ("enabled", "item", "other")
    FORMS = [   # (name, stage lines with V for the inner variable)
        ("Q's: a comprehension inside the index of a target, in a class body",
         "flags = [False, False]\n    class Options:\n"
         "        marked = [None for flags[[V for V in (False, True)][enabled(" + P + ")]] in (True,)]"),
        ("the same in a function", "flags = [False, False]\n    "
         "marked = [None for flags[[V for V in (False, True)][enabled(" + P + ")]] in (True,)]"),
        ("a tuple target inside the index", "flags = [False, False]\n    "
         "marked = [None for flags[[a for a, V in ((0, 1), (1, 0))][enabled(" + P + ")]] in (True,)]"),
        ("a lambda inside the index", "flags = [False, False]\n    "
         "marked = [None for flags[(lambda V: V)(enabled(" + P + "))] in (True,)]"),
        ("a comprehension in the iterable, the read in the element",
         "marked = [enabled(" + P + ") for x in [V for V in (1,)]]"),
        ("a function beside the read", "def inner(V):\n        return V\n    marked = inner(enabled(" + P + "))"),
        ("a nested comprehension in a class body's element",
         "class Options:\n        marked = [[V for V in (x,)] for x in (enabled(" + P + "),)]"),
    ]
    DENOTES = "which denotes skeinlab.util.peek_exists"

    @classmethod
    def setUpClass(cls):
        with open(run_all.__file__, encoding="utf-8") as fh:
            cls.source = fh.read()

    def test_each_form_decides_alike_under_a_rename_of_its_inner_variable(self):
        for name, form in self.FORMS:
            for v in self.NAMES:
                lines = form.replace("V", v)
                got = self.refusal(self.PEEK, lines)
                self.assertIsNotNone(got, name + " with " + v)
                self.assertIn(self.DENOTES, got, name + " with " + v)
                self.assertIsNone(self.refusal(self.TRACKED, lines), name + " with " + v + " (control)")

    def test_a_target_still_binds_by_the_grammar(self):
        """The controls of S1-R8 stay: unpacking, a list target and a starred target bind enabled."""
        for lines in ("marked = [enabled for enabled, other in ((1, 2),)]",
                      "marked = [enabled for [enabled, other] in ((1, 2),)]",
                      "marked = [enabled for first, *enabled in ((1, 2),)]",
                      "marked = [enabled for (first, (enabled, other)) in ((0, (1, 2)),)]"):
            self.assertIsNone(self.refusal(self.PEEK, lines), lines)


if __name__ == "__main__":
    unittest.main()
