"""Tests for card S1-R12 (Codex Q's scoped recheck of S1-R11, 2026-12-17-CODEX-Q-SKEINLAB-S1-R11-RECHECK, and Claude A's
escape rule). As before, every refusal has a permanent negative test beside a passing control. The threat model is
unchanged: accidental drift, not a hostile author.

Words, in mathematical terms: a housekeeping function's body is *exempt* (not checked); a route by which its function
object could reach code that is checked, or run it while the dispatcher is imported, is an *escape*. Each route is
tested with the peek alias and the tracked one: a route is refused whatever the import, since the exempt body is what
it reaches.

- The finding (a decorator handed the exempt function on import): Q's measured pair end to end (EscapeRuns:
  target_decor_peek refused both ways; the same decorator on a stage function reading the tracked alias, the control,
  binds the data file).
- Each route statically (Escape): decorators (Q's calling one, and one that keeps the function); the name as a value
  in stage code and in a housekeeping body (a direct call is the control); dynamic access to the namespace (refused
  already, by the walker's lists); a second binding of a housekeeping name; a binding of __name__ (Q's second point).
"""
import unittest

import run_all
import tests.test_s1r7 as r7
import tests.test_s1r11 as r11      # the module, so its test classes are not collected again here
from skeinlab import dispatchwalk

P = "os.path.join(ROOT, 'choice')"
HK = "def input_unchanged(path, mark):\n"
REMEMBER = ("choices = []\n\n\ndef remember(fn):\n    choices.append(fn(" + P + ", PRESENT))\n    return fn\n\n\n"
            "@remember\n")
STAGE_REMEMBER = ("choices = []\n\n\ndef remember(fn):\n    choices.append(fn(" + P + "))\n    return fn\n\n\n"
                  "@remember\ndef present(path):\n    return enabled(path)\n\n\n")


class EscapeRuns(r7.LemmaFixture):
    """Q's measured pair, end to end: the lemma calls ST.configure(choices[0])."""
    CALLS = dict(r7.CALLS, decor="ST.configure(choices[0])\n", stage="ST.configure(choices[0])\n")
    INSERTS = {"decor": [(HK, REMEMBER)], "stage": [(HK, STAGE_REMEMBER)]}

    def test_target_decor_peek_is_refused_both_ways(self):
        self.refused_both_ways("decor", "the housekeeping function input_unchanged has a decorator")

    def test_the_same_decorator_on_a_stage_function_binds_the_data_file(self):
        self.tracked_pair("stage")


class Escape(r11.Static):
    """Each route statically, with both aliases."""
    ALIASES = (r11.Static.PEEK, r11.Static.TRACKED)

    def checked(self, alias, before_hk="", top="", lines="", housekeeping=()):
        text = self.source
        if before_hk:
            self.assertEqual(text.count(HK), 1)
            text = text.replace(HK, before_hk + HK, 1)
        text = text.replace(self.TOP, alias + "\n" + top + self.TOP, 1)
        if lines:
            text = text.replace(self.WHERE, self.WHERE + "    " + lines + "\n", 1)
        return dispatchwalk.dispatcher_refusal(text, run_all.HOUSEKEEPING + tuple(housekeeping), r7.ROOT)

    def refused_with_both(self, reason, **where):
        for alias in self.ALIASES:
            got = self.checked(alias, **where)
            self.assertIsNotNone(got, (alias, where))
            self.assertRegex(got, reason, (alias, where))

    def test_a_decorator_on_a_housekeeping_function_is_refused(self):
        keep = "kept = []\n\n\ndef keep(fn):\n    kept.append(fn)\n    return fn\n\n\n@keep\n"
        for before in (REMEMBER, keep):                       # Q's, which calls it; one that keeps it for later
            self.refused_with_both("the housekeeping function input_unchanged has a decorator", before_hk=before)
        # the control: the same decorator on a stage function, whose body is checked
        got = self.checked(self.PEEK, before_hk=STAGE_REMEMBER)
        self.assertIsNotNone(got)
        self.assertIn(self.DENOTES, got)
        self.assertIsNone(self.checked(self.TRACKED, before_hk=STAGE_REMEMBER))

    def test_the_name_as_a_value_is_refused(self):
        for lines in ("f = input_unchanged", "f = list(map(input_unchanged, [ROOT], [PRESENT]))",
                      "def g(h=input_unchanged): return h"):
            self.refused_with_both("stage code names the housekeeping function input_unchanged", lines=lines)
        for top in ("def helper():\n    return input_unchanged\n",
                    "def helper():\n    return [input_unchanged][0](ROOT, PRESENT)\n"):
            self.refused_with_both("reads the housekeeping function input_unchanged other than as the direct callee",
                                   top=top, housekeeping=("helper",))
        # the control: a housekeeping body calling it directly
        for alias in self.ALIASES:
            self.assertIsNone(self.checked(alias, top="def helper():\n    return input_unchanged(ROOT, PRESENT)\n",
                                           housekeeping=("helper",)), alias)

    def test_dynamic_access_is_refused_by_the_walkers_lists(self):
        for lines, reason in (("f = globals()['input_unchanged']", "uses the name globals"),
                              ("f = vars()['input_unchanged']", "uses the name vars"),
                              ("f = getattr(sys.modules[__name__], 'input_unchanged')",
                               "uses the name getattr|reads the attribute modules"),
                              ("f = sys.modules[__name__].__dict__['input_unchanged']",
                               "reads the attribute (modules|__dict__)"),
                              ("f = (lambda: 0).__globals__['input_unchanged']", "reads the attribute __globals__"),
                              ("f = sys._getframe(0).f_globals['input_unchanged']",
                               "reads the attribute (_getframe|f_globals)")):
            self.refused_with_both(reason, lines=lines)

    def test_a_second_binding_of_a_housekeeping_name_is_refused(self):
        for top in ("def input_unchanged(path, mark):\n    return enabled(path)\n",
                    "class input_unchanged:\n    pass\n"):
            self.refused_with_both("binds the housekeeping name input_unchanged other than once", top=top)

    def test_a_binding_of_dunder_name_is_refused(self):
        for top in ('__name__ = "__main__"\n', 'for __name__ in ("__main__",):\n    pass\n'):
            self.refused_with_both("binds or deletes __name__", top=top)
        self.assertIsNone(run_all.DISPATCHER_CODE_REFUSAL)      # the shipped entry reads __name__ and passes


if __name__ == "__main__":
    unittest.main()
