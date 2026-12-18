"""Tests for card S1-R8 (Codex Q's scoped recheck of S1-R7, 2026-12-17-CODEX-Q-SKEINLAB-S1-R7-RECHECK). As before,
every refusal has a permanent negative test beside a passing control. The threat model is unchanged: accidental drift,
not a hostile author.

Words, in mathematical terms: a comprehension's *target* is the pattern each item is assigned to (`x`, `a, b`,
`flags[i]`); the names it *binds* are those it stores; the expressions that locate a slot (`i` in `flags[i]`) are
read. To *charge* an entry is to count it against the walk's bound when the listing yields it.

- Finding 1 (a comprehension target read an import): Q's measured pair end to end (TargetRuns: the alias of
  util.peek_exists read in the index of a comprehension target in a class body is refused both ways; with util.exists,
  the control, the data file is an input and the key changes), and statically (TargetScope: the same index in a class
  body, in a function and inside a tuple target, each refused beside its tracked control; ordinary tuple unpacking and a
  starred target still bind the name).
- Finding 2 (a failed listing authorized a report over history): a parent of the tree that cannot be listed, a
  protected folder whose kind cannot be had, and the nested redirect beneath such a folder each refuse, beside the
  same layout read normally (Coverage).
- Finding 3 (the bound was charged after enumeration): the bound below, at and above the number of entries a walk
  reads; the listing's iterator is consumed only up to the bound; the parents' listings are charged (Coverage).
"""
import os
import shutil
import tempfile
import unittest
from unittest import mock

import run_all
import tests.test_s1r7 as r7
from tests.test_s1r6 import put_bytes, read

TARGET = ("flags = [False, False]\n    class Options:\n"
          "        marked = [None for flags[enabled(os.path.join(ROOT, 'choice'))] in (True,)]\n"
          "        short = flags[1]\n    ST.configure(Options.short)\n")


class TargetRuns(r7.LemmaFixture):
    """Finding 1, Q's measured pair (probes.py target_peek and target_tracked) as permanent tests: the extension sets
    flags[True] (that is, flags[1]) when the data file exists, through the index of a comprehension target."""
    CALLS = dict(r7.CALLS, target=TARGET)

    def test_target_peek_the_alias_in_a_target_index_is_refused_both_ways(self):
        self.refused_both_ways("target", "stage code uses the name enabled, which denotes skeinlab.util.peek_exists")

    def test_target_tracked_the_control_binds_the_data_file(self):
        self.tracked_pair("target")


class TargetScope(unittest.TestCase):
    """Finding 1 statically, with tests/test_s1r7.py's insertion into run_all.py (ClassBodyScope.refusal)."""
    refusal = r7.ClassBodyScope.refusal
    TOP, WHERE, P = r7.ClassBodyScope.TOP, r7.ClassBodyScope.WHERE, r7.ClassBodyScope.P
    PEEK, TRACKED = r7.ClassBodyScope.PEEK, r7.ClassBodyScope.TRACKED
    DENOTES = "which denotes skeinlab.util.peek_exists"
    CASES = [   # (name, stage lines, reason): each refused with PEEK, and passing with TRACKED
        ("Q's index of a target in a class body",
         "flags = [False, False]\n    class Options:\n        marked = [None for flags[enabled(" + P + ")] in (True,)]"),
        ("the index of a target in a function", "flags = [False, False]\n    "
         "marked = [None for flags[enabled(" + P + ")] in (True,)]"),
        ("an index inside a tuple target", "flags = [False, False]\n    "
         "marked = [None for (first, flags[enabled(" + P + ")]) in ((1, True),)]"),
    ]

    @classmethod
    def setUpClass(cls):
        with open(run_all.__file__, encoding="utf-8") as fh:
            cls.source = fh.read()

    def test_each_refusal_fires_for_its_own_reason_beside_a_control(self):
        for name, lines in self.CASES:
            got = self.refusal(self.PEEK, lines)
            self.assertIsNotNone(got, name)
            self.assertIn(self.DENOTES, got, name)
            self.assertIsNone(self.refusal(self.TRACKED, lines), name + " (control)")

    def test_a_name_a_target_stores_is_still_bound(self):
        """Ordinary unpacking and a starred target bind enabled in the comprehension, so it is the local there."""
        for lines in ("marked = [enabled for enabled, other in ((1, 2),)]",
                      "marked = [enabled for first, *enabled in ((1, 2),)]",
                      "class Options:\n        marked = [enabled for enabled, other in ((1, 2),)]"):
            self.assertIsNone(self.refusal(self.PEEK, lines), lines)
        self.assertIn(self.DENOTES, self.refusal(self.PEEK, "marked = [enabled for other in ((1, 2),)]"))


class Counting:
    """os.scandir that counts what its iterator yields and whether it was read to its end."""
    made = []

    def __init__(self, path):
        self.it, self.path, self.yielded, self.exhausted = Counting.real(path), path, 0, False
        Counting.made.append(self)

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.it.close()

    def __iter__(self):
        return self

    def __next__(self):
        try:
            e = next(self.it)
        except StopIteration:
            self.exhausted = True
            raise
        self.yielded += 1
        return e


Counting.real = os.scandir


class Coverage(unittest.TestCase):
    """Findings 2 and 3 in this process: run_all.protected_roots and report_refusal. The tree's claims/ is a junction to
    D; results.previous beside it is a junction to E holding a history file (Q's parent.py layout); sub/ in the tree
    holds a junction to F (Q's walk.py nested redirect)."""

    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="skeinlab-s1r8-")
        self.addCleanup(shutil.rmtree, self.dir, True)
        self.out = os.path.join(self.dir, "results")
        for name in ("D", "E", "F", "other", os.path.join("results", "sub")):
            os.makedirs(os.path.join(self.dir, name))
        put_bytes(os.path.join(self.dir, "E", "history.md"), b"history\n")
        for i in range(10):                                         # more entries beside the tree than a small bound
            put_bytes(os.path.join(self.dir, "filler" + str(i)), b"")
        links = [("D", os.path.join("results", "claims")), ("E", "results.previous"),
                 ("F", os.path.join("results", "sub", "link"))]
        for target, link in links:
            if not r7.junction(os.path.join(self.dir, target), os.path.join(self.dir, link)):
                self.skipTest("junctions cannot be made here")
            self.addCleanup(os.rmdir, os.path.join(self.dir, link))
        self.history = os.path.join(self.dir, "E", "history.md")
        self.external = os.path.join(self.dir, "other", "live.md")

    def refused(self, dest, reason):
        got = run_all.report_refusal(dest, self.out)
        self.assertIsNotNone(got, dest)
        self.assertIn(reason, got, dest)

    def test_the_layout_read_normally(self):                       # the control of every case below
        self.refused(self.history, "beside the published tree")
        self.refused(os.path.join(self.dir, "D", "x.md"), "where the link or junction")
        self.refused(os.path.join(self.dir, "F", "x.md"), "where the link or junction")
        self.assertIsNone(run_all.report_refusal(self.external, self.out))

    def test_a_parent_that_cannot_be_listed_refuses(self):
        """Q's parent.py: listing the tree's parent fails; the report is refused, the history file untouched."""
        parent = os.path.normcase(os.path.abspath(self.dir))

        def failing(path):
            if os.path.normcase(os.path.abspath(path)) == parent:
                raise PermissionError(13, "listing refused by the test", path)
            return Counting.real(path)
        with mock.patch.object(run_all.os, "scandir", failing):
            for dest in (self.history, self.external):
                self.refused(dest, "cannot be listed")
                self.refused(dest, "which holds the published tree")
        self.assertEqual(read(self.history), b"history\n")

    def test_a_folder_whose_kind_cannot_be_had_refuses(self):
        """Q's walk.py: the kind of sub/ (which holds a junction to F) cannot be had; its redirect is not lost."""
        sub = os.path.normcase(os.path.join(self.out, "sub"))
        real = os.stat

        def failing(path, *args, **kw):
            if os.path.normcase(str(path)) == sub:
                raise PermissionError(13, "examination refused by the test", path)
            return real(path, *args, **kw)
        with mock.patch.object(run_all.os, "stat", failing):
            self.refused(os.path.join(self.dir, "F", "x.md"), "cannot be examined")
            self.refused(self.external, "cannot be examined")

    def test_the_bound_below_at_and_above(self):
        roots, why, total = run_all.protected_roots(self.out)
        self.assertIsNone(why)
        self.assertGreater(total, 10)
        saved = run_all.REPORT_WALK_BOUND
        try:
            run_all.REPORT_WALK_BOUND = total + 1                   # below: the walk reads total entries
            self.assertEqual(run_all.protected_roots(self.out)[1:], (None, total))
            self.assertIsNone(run_all.report_refusal(self.external, self.out))
            for bound in (total, total - 1):                        # at and above: refused on reaching the bound
                run_all.REPORT_WALK_BOUND = bound
                got, why, charged = run_all.protected_roots(self.out)
                self.assertIsNone(got)
                self.assertIn("reached its bound of " + str(bound) + " entries", why)
                self.assertEqual(charged, bound)
                self.refused(self.external, "cannot be shown to lie outside the evidence")
        finally:
            run_all.REPORT_WALK_BOUND = saved

    def test_a_listing_is_read_only_up_to_the_bound_and_the_parents_are_charged(self):
        saved = run_all.REPORT_WALK_BOUND
        Counting.made = []
        try:
            run_all.REPORT_WALK_BOUND = 3
            with mock.patch.object(run_all.os, "scandir", Counting):
                got, why, charged = run_all.protected_roots(self.out)
        finally:
            run_all.REPORT_WALK_BOUND = saved
        self.assertIsNone(got)
        self.assertIn("which holds the published tree", why)        # the first listing is the tree's parent
        self.assertEqual((charged, sum(c.yielded for c in Counting.made)), (3, 3))
        self.assertEqual(len(Counting.made), 1)
        self.assertFalse(Counting.made[0].exhausted)               # its iterator was not read to the end
        self.assertGreater(len(os.listdir(self.dir)), 3)


if __name__ == "__main__":
    unittest.main()
