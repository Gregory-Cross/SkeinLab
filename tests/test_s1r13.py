"""Tests for card S1-R13 (Codex Q's scoped recheck of S1-R12, 2026-12-17-CODEX-Q-SKEINLAB-S1-R12-RECHECK, and Claude A's
rule). As before, every refusal has a permanent negative test beside a passing control. The threat model is unchanged:
accidental drift, not a hostile author.

Words, in mathematical terms: a *spelling* of an attribute read is a form of source text that makes Python read an
attribute by a name written in the source: a dotted name (`x.a`, read, written or deleted) or a class pattern's keyword
(`case C(a=p)`); a *family* is a set of attribute names given by a rule (every dunder outside util.PLAIN_DUNDERS, or a
prefix of util.REFLECTIVE_PREFIXES) rather than by a list.

- The finding (a class pattern's keyword read a stage function's __globals__ and handed the housekeeping
  input_unchanged to stage code): Q's measured pair end to end (PatternRuns: target_pattern_peek refused both ways; the
  same pattern with a plain field carrying the tracked alias, the control, binds the data file).
- Q's new idea, made general: every protected member in both spellings, in each of the three checks: the dispatcher's
  (Spellings), the package walker's (PackageSpellings) and the source-follower's compiled pass (DigestSpellings), with
  plain fields and plain dunders as controls; the four members Q found accepted (__wrapped__, __defaults__,
  __traceback__, tb_frame) by name; nested patterns; writes and deletions; positional class patterns.
- The compiler's view alone (CompiledView): with the walk's located refusal switched off, the compiled check refuses
  each spelling by itself, and reports every attribute instruction and pattern keyword at its node's span.
"""
import ast
import importlib
import linecache
import sys
import tempfile
import unittest
from unittest import mock

import run_all
import tests.test_s1r2 as r2        # the modules, so their test classes are not collected again here
import tests.test_s1r7 as r7
import tests.test_s1r11 as r11
import tests.test_s1r12 as r12
from skeinlab import dispatchwalk, stagekit, util

P = "os.path.join(ROOT, 'choice')"
HK = "def input_unchanged(path, mark):\n"
# the four members Codex Q found the dispatcher accepted, dotted and as a pattern keyword (routes.jsonl)
ACCEPTED = ("__wrapped__", "__defaults__", "__traceback__", "tb_frame")
# members of each family beyond the lists (a sample: the families are rules, util.reflective)
FAMILY = ("__class__", "__func__", "__self__", "__mro__", "__base__", "__get__", "__call__", "__match_args__",
          "f_code", "f_builtins", "gi_code", "gi_frame", "cr_await", "cr_frame", "ag_frame", "ag_running", "co_code",
          "co_consts", "tb_next")
PLAIN = ("real", "check", "__name__", "__init__", "__eq__")


def dotted(attr):
    return "f = a6_lemma." + attr


def pattern(attr, target="object"):
    return "match a6_lemma:\n        case " + target + "(" + attr + "=f):\n            pass"


class PatternRuns(r7.LemmaFixture):
    """Q's measured pair, end to end. target_pattern_peek: a keyword class pattern takes input_unchanged from the stage
    function's __globals__ and calls it on the data file. The control: the same pattern shape, with a plain field of a
    stage class carrying the tracked alias."""
    CALLS = dict(r7.CALLS,
                 pattern='match a6_lemma:\n        case object(__globals__={"input_unchanged": check}): '
                         'ST.configure(check(' + P + ', PRESENT))\n',
                 field="match Holder(enabled):\n        case Holder(check=check): ST.configure(check(" + P + "))\n")
    INSERTS = {"field": [(HK, "class Holder:\n    def __init__(self, check):\n        self.check = check\n\n\n")]}

    def test_target_pattern_peek_is_refused_both_ways(self):
        self.refused_both_ways("pattern", "stage code reads the attribute __globals__ by a class pattern's keyword")

    def test_a_plain_pattern_field_carrying_the_tracked_alias_binds_the_data_file(self):
        self.tracked_pair("field")


class Spellings(r11.Static):
    """The dispatcher's check (dispatchwalk), statically: lines at the start of a6_lemma."""
    checked = r12.Escape.checked
    ALIASES = (r11.Static.PEEK, r11.Static.TRACKED)

    def refused(self, lines, reason, aliases=None):
        for alias in aliases or self.ALIASES:
            got = self.checked(alias, lines=lines)
            self.assertIsNotNone(got, (alias, lines))
            self.assertRegex(got, reason, (alias, lines))

    def test_the_four_accepted_members_are_refused_in_both_spellings(self):
        for attr in ACCEPTED:
            self.refused(dotted(attr), "stage code reads the attribute " + attr + "$")
            self.refused(pattern(attr), "stage code reads the attribute " + attr + " by a class pattern's keyword")

    def test_every_protected_member_is_refused_in_both_spellings(self):
        # one alias: an attribute's refusal does not depend on the import (the four above, and the nested cases, use
        # both)
        members = sorted(dispatchwalk.REFUSED_ATTRS | dispatchwalk.REFUSED_MEMBERS | set(FAMILY))
        self.assertGreater(len(members), 60)
        for attr in members:
            self.refused(dotted(attr), "stage code reads the attribute " + attr + "$", (self.TRACKED,))
            self.refused(pattern(attr), "stage code reads the attribute " + attr + " by a class pattern's keyword",
                         (self.TRACKED,))

    def test_plain_fields_and_plain_dunders_pass(self):
        for attr in PLAIN:
            for lines in (dotted(attr), pattern(attr)):
                self.assertIsNone(self.checked(self.TRACKED, lines=lines), lines)
        self.assertIsNone(run_all.DISPATCHER_CODE_REFUSAL)      # the shipped self-check reads f_code at the top level

    def test_nested_patterns_are_refused(self):
        for case in ("[object(__globals__=g)]", "{'k': object(__globals__=g)}", "object(real=object(__globals__=g))",
                     "object(real=g) | object(__globals__=g)", "(object(__globals__=g) as h)",
                     "object(real=[1, {'k': object(__globals__=g)}])"):
            self.refused("match a6_lemma:\n        case " + case + ":\n            pass",
                         "stage code reads the attribute __globals__ by a class pattern's keyword")

    def test_writes_and_deletions_are_refused(self):
        for lines in ("a6_lemma.__defaults__ = ()", "del a6_lemma.__wrapped__", "a6_lemma.__kwdefaults__ = {}"):
            self.refused(lines, "stage code reads the attribute __(defaults|wrapped|kwdefaults)__$")

    def test_positional_class_patterns_are_refused(self):
        for case in ("int(x)", "object(x)", "object(x, real=1)"):
            self.refused("match a6_lemma:\n        case " + case + ":\n            pass",
                         "stage code has a class pattern with positional subpatterns")

    def test_the_self_checks_reads_are_allowed_at_the_top_level_only(self):
        for alias in self.ALIASES:
            for top in ("F = sys._getframe(0).f_back\n", "C = sys._getframe(0).f_code.co_consts\n",
                        "N = (lambda: 0).__code__\n"):
                got = self.checked(alias, top=top)
                self.assertRegex(got or "", "stage code reads the attribute (f_back|co_consts|__code__)$", top)
        self.refused("f = sys._getframe", "stage code reads the attribute _getframe$")
        self.refused("f = a6_lemma.f_code", "stage code reads the attribute f_code$")


class CompiledView(r11.Static):
    """The compiler's view (dispatchwalk._compiled_attributes), alone: Claude A's first part."""
    checked = r12.Escape.checked

    def test_the_compiled_check_alone_refuses_each_spelling(self):
        real = dispatchwalk._attribute_node_refusal

        def judges_only(node, top, judged):         # the walk still judges what it allows, but refuses nothing
            real(node, top, judged)
            return None

        with mock.patch.object(dispatchwalk, "_attribute_node_refusal", judges_only):
            for lines in (dotted("__globals__"), pattern("__globals__"), "a6_lemma.__defaults__ = ()",
                          "del a6_lemma.__wrapped__", "match a6_lemma:\n        case [object(tb_frame=f)]:\n"
                                                      "            pass"):
                got = self.checked(self.TRACKED, lines=lines)
                self.assertRegex(got or "", "the compiled dispatcher reads the attribute "
                                            "(__globals__|__defaults__|__wrapped__|tb_frame) at column", lines)
            got = self.checked(self.TRACKED, lines="match a6_lemma:\n        case object(x):\n            pass")
            self.assertRegex(got or "", "the compiled dispatcher has a class pattern with positional subpatterns")
            # the control: the shipped dispatcher, whose refused attributes are the self-check's, judged by the walk
            self.assertIsNone(dispatchwalk.dispatcher_refusal(self.source, run_all.HOUSEKEEPING, r7.ROOT))
        # and with nothing judged, the compiled check refuses those too: it allows a refused attribute only there
        with mock.patch.object(dispatchwalk, "_attribute_node_refusal", return_value=None):
            got = dispatchwalk.dispatcher_refusal(self.source, run_all.HOUSEKEEPING, r7.ROOT)
            self.assertRegex(got or "", "the compiled dispatcher reads the attribute (_getframe|f_code)")

    def test_every_attribute_instruction_and_keyword_is_reported_at_its_nodes_span(self):
        src = ("def g(x):\n    y = x.a.b\n    x.c = 1\n    del x.d\n    match x:\n"
               "        case object(e=object(f=1), g=[object(h=2)]):\n            pass\n"
               "        case int(z):\n            pass\n"
               "class K(int):\n    def m(self):\n        return super().i\n")
        attributes, positional, bad = dispatchwalk._compiled_attributes(src)
        self.assertIsNone(bad)
        self.assertEqual({a[0] for a in attributes}, set("abcdefghi"))
        spans, patterns = set(), set()
        for node in ast.walk(ast.parse(src)):
            span = (node.lineno, node.end_lineno, node.col_offset, node.end_col_offset) if hasattr(node, "lineno") else ()
            if isinstance(node, ast.Attribute):             # a dotted name: the node's span
                spans.add((node.attr,) + span)
            elif isinstance(node, ast.MatchClass):          # a keyword: its class pattern's span
                spans.update((k,) + span for k in node.kwd_attrs)
                if node.patterns:
                    patterns.add(span)
        self.assertEqual(spans - {s for s in spans if s[0] == "i"}, attributes - {a for a in attributes if a[0] == "i"})
        self.assertEqual(positional, patterns)
        self.assertEqual(len(patterns), 1)

    def test_the_family_rule_and_the_top_level_exception_are_pinned(self):
        self.assertEqual(util.PLAIN_DUNDERS, {"__init__", "__eq__", "__name__"})
        self.assertEqual(util.REFLECTIVE_PREFIXES, ("tb_", "f_", "gi_", "cr_", "ag_", "co_"))
        self.assertEqual(dispatchwalk.TOP_ATTRS, {"f_code"})
        for name in FAMILY:
            self.assertTrue(util.reflective(name), name)
        for name in PLAIN + ("__", "____", "frame", "code", "co", "_getframe", "modules"):
            self.assertFalse(util.reflective(name), name)


class PackageSpellings(r2.TempDir):
    """The package walker (util.module_closure): a module of a toy package."""

    def closure(self, case):
        d = tempfile.mkdtemp(dir=self.dir)
        r2.write_tree(d, {"skeinlab/__init__.py": "", "skeinlab/case.py": case})
        return util.module_closure(d, ["skeinlab/case.py"])

    def refused(self, case, reason):
        with self.assertRaisesRegex(util.DynamicImportRefused, reason, msg=case):
            self.closure(case)

    def test_every_protected_member_is_refused_in_both_spellings(self):
        for attr in sorted(util.REFUSED_ATTRS | set(FAMILY)):
            self.refused("def f(x):\n    return x." + attr + "\n", "reads the attribute " + attr + "$")
            self.refused("def f(x):\n    match x:\n        case object(" + attr + "=v):\n            return v\n",
                         "reads the attribute " + attr + " by a class pattern's keyword")
        for attr in ACCEPTED:
            self.refused("def f(x):\n    x." + attr + " = 1\n", "reads the attribute " + attr + "$")

    def test_nested_and_positional_patterns_are_refused(self):
        self.refused("def f(x):\n    match x:\n        case [object(real=object(__globals__=g))]:\n            return g\n",
                     "reads the attribute __globals__ by a class pattern's keyword")
        self.refused("def f(x):\n    match x:\n        case int(v):\n            return v\n",
                     "a class pattern with positional subpatterns")

    def test_plain_fields_and_plain_dunders_pass(self):
        for attr in PLAIN:
            case = ("def f(x):\n    match x:\n        case object(" + attr + "=v):\n            return v\n    return x." +
                    attr + "\n")
            self.assertEqual(self.closure(case), ["skeinlab/__init__.py", "skeinlab/case.py"], attr)


class DigestSpellings(r2.TempDir):
    """The source-follower's compiled pass (stagekit.source_digest), on a root in a toy package no walker reads (as a
    test module's function is)."""
    PKG = "skeinlabtoys1r13"

    def setUp(self):
        super().setUp()
        sys.path.insert(0, self.dir)
        self.addCleanup(self.purge)
        self.addCleanup(sys.path.remove, self.dir)

    def purge(self):
        for k in list(sys.modules):
            if k.split(".")[0] == self.PKG:
                del sys.modules[k]
        importlib.invalidate_caches()
        linecache.clearcache()

    def digest(self, case):
        r2.write_tree(self.dir, {self.PKG + "/__init__.py": "", self.PKG + "/case.py": case})
        self.purge()
        mod = importlib.import_module(self.PKG + ".case")
        try:
            return run_all.source_digest([mod.root])
        except run_all.StageRefused as exc:
            return "refused: " + str(exc)

    def test_every_protected_member_is_refused_in_both_spellings(self):
        for attr in sorted(util.REFUSED_ATTRS | set(FAMILY)):
            for case in ("def root(x=1):\n    return x." + attr + "\n",
                         "def root(x=1):\n    match x:\n        case object(" + attr + "=v):\n            return v\n"):
                got = self.digest(case)
                self.assertIsInstance(got, str, case)
                self.assertRegex(got, "^refused: .* looks up .*" + attr, case)

    def test_positional_patterns_are_refused_and_plain_fields_pass(self):
        got = self.digest("def root(x=1):\n    match x:\n        case int(v):\n            return v\n")
        self.assertRegex(got if isinstance(got, str) else "", "looks up __match_args__")
        for attr in PLAIN:
            got = self.digest("def root(x=1):\n    match x:\n        case object(" + attr + "=v):\n            return v\n"
                              "    return x." + attr + "\n")
            self.assertIsInstance(got, tuple, (attr, got))


if __name__ == "__main__":
    unittest.main()
