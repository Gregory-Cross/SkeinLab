"""Tests for card S1-R3 (Codex F's recheck of S1-R2, 2026-12-16-CODEX-F-SKEINLAB-S1-R2-RECHECK). The threat
model is accidental drift: a file saved while a run is going, a second run on the same output folder, a stale
cache, a module shadowed on the search path; not a hostile author, who could edit the checkers themselves.

- R2-F1: the bytes a code version and a source binding hash are the bytes that ran (the package's snapshot loader);
- R2-F3: a source binding binds each name to the body it denotes (a helper swap changes it);
- R2-I1: a standard module name counts only for the interpreter's own library, not installed packages;
- R2-I2: publishing says where each tree is when a rename or the cleanup fails;
- R2-N1: a start file is checked like an imported one;
- Codex F's open-data and argument-method cases: `open` is refused outside util.py, and a probe hands checked
  functions only values of standard sorts.
The run-level controls (the lock, the paused publisher, inputs on reuse) are in test_s1.SplitRun, which holds a
small run. Both editions of every pair are written at the same paths."""
import contextlib
import importlib
import importlib.machinery
import importlib.util
import io
import linecache
import os
import py_compile
import shutil
import sys
import sysconfig
import tempfile
import types
import unittest
from fractions import Fraction

import run_all
import skeinlab
from skeinlab.graphs import BGraph
from skeinlab.stagekit import StageRefused, probe_call, source_digest, standard_module
from skeinlab.tspinst import Instance
from skeinlab.util import DynamicImportRefused, module_closure

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PKG = os.path.join(ROOT, "skeinlab")


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)


def write_tree(root, files):
    for rel, text in files.items():
        write(os.path.join(root, *rel.split("/")), text)


def read(path):
    with open(path, "rb") as fh:
        return fh.read()


class TempDir(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="skeinlab-s1r3-")
        self.addCleanup(shutil.rmtree, self.dir, True)


class Snapshot(unittest.TestCase):
    """Finding R2-F1 in this process: every package module ran from the package's snapshot."""

    def test_every_package_module_runs_from_the_snapshot(self):
        self.assertTrue(skeinlab.SELF_CHECKED)
        self.assertIsNone(run_all.loaded_origins_refusal(ROOT))
        names = sorted(n for n in sys.modules if n.startswith("skeinlab."))
        self.assertGreater(len(names), 20)
        for n in names:
            mod = sys.modules[n]
            self.assertEqual(getattr(mod.__spec__.loader, "skeinlab_snapshot_folder", None), os.path.normcase(PKG), n)
            self.assertEqual(skeinlab.source_bytes(mod.__file__), read(mod.__file__), n)   # nothing saved since

    def test_a_package_module_run_by_another_loader_is_refused(self):
        path = os.path.join(PKG, "graphs.py")
        spec = importlib.util.spec_from_file_location("skeinlab.graphs", path)    # Python's own source loader
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        saved = sys.modules["skeinlab.graphs"]
        sys.modules["skeinlab.graphs"] = mod
        try:
            self.assertIn("snapshot", run_all.loaded_origins_refusal(ROOT))
        finally:
            sys.modules["skeinlab.graphs"] = saved
        self.assertIsNone(run_all.loaded_origins_refusal(ROOT))


class PackageCopy(TempDir):
    """A copy of the whole package under self.dir, imported as skeinlab in place of the real one and put back after,
    as Codex F's ceiling experiment does."""

    def setUp(self):
        super().setUp()
        shutil.copytree(PKG, os.path.join(self.dir, "skeinlab"), ignore=shutil.ignore_patterns("__pycache__"))
        self.saved = {n: m for n, m in sys.modules.items() if n == "skeinlab" or n.startswith("skeinlab.")}
        self.meta, self.prefix = list(sys.meta_path), sys.pycache_prefix
        self.drop()
        sys.path.insert(0, self.dir)
        self.addCleanup(self.restore)

    def drop(self):
        for n in [n for n in sys.modules if n == "skeinlab" or n.startswith("skeinlab.")]:
            del sys.modules[n]
        importlib.invalidate_caches()
        linecache.clearcache()

    def restore(self):
        self.drop()
        sys.modules.update(self.saved)
        sys.meta_path[:] = self.meta
        sys.pycache_prefix = self.prefix
        sys.path.remove(self.dir)

    def fresh(self):
        """A fresh import of the copy: a new snapshot."""
        self.drop()
        return [importlib.import_module("skeinlab." + m) for m in ("stagekit", "util", "unit")]

    def test_a_save_after_import_reaches_neither_binding(self):
        """Codex F's R2-F1: a module is imported, then saved with other code of the same size and modification time
        before its code version and its source binding are computed. Both bind the bytes that ran; a fresh import
        binds the new bytes."""
        unit = os.path.join(self.dir, "skeinlab", "unit.py")
        write(unit, "def root():\n    return 1\n")
        st = os.stat(unit)
        k, u, m = self.fresh()
        first = (u.stage_code_version(self.dir, ["skeinlab/unit.py"]), k.source_digest([m.root])[0], m.root())
        k, u, m = self.fresh()                                   # import edition 1 again ...
        write(unit, "def root():\n    return 2\n")              # ... then save edition 2 at the same size
        os.utime(unit, ns=(st.st_atime_ns, st.st_mtime_ns))     # and modification time
        self.assertEqual((u.stage_code_version(self.dir, ["skeinlab/unit.py"]), k.source_digest([m.root])[0],
                          m.root()), first)
        self.assertIsNone(run_all.loaded_origins_refusal(self.dir))
        k, u, m = self.fresh()
        second = (u.stage_code_version(self.dir, ["skeinlab/unit.py"]), k.source_digest([m.root])[0], m.root())
        self.assertEqual(second[2], 2)
        self.assertNotEqual(second[0], first[0])
        self.assertNotEqual(second[1], first[1])

    def test_init_checks_the_code_python_ran_against_its_bytes(self):
        """__init__.py is the one file Python loads itself: a stale cache file of the same second and size makes
        Python run old code, which SELF_CHECKED sees, and the origin check refuses."""
        init = os.path.join(self.dir, "skeinlab", "__init__.py")
        st = os.stat(init)
        sys.pycache_prefix = None
        py_compile.compile(init, cfile=importlib.util.cache_from_source(init),
                           invalidation_mode=py_compile.PycInvalidationMode.TIMESTAMP)
        data = read(init)
        self.assertEqual(data.count(b'"utf-8-sig"'), 1)
        with open(init, "wb") as fh:
            fh.write(data.replace(b'"utf-8-sig"', b'"utf-8-SIG"'))          # other code, the same size
        os.utime(init, ns=(st.st_atime_ns, st.st_mtime_ns))
        self.drop()
        importlib.import_module("skeinlab.graphs")
        self.assertFalse(sys.modules["skeinlab"].SELF_CHECKED)
        self.assertIn("__init__", run_all.loaded_origins_refusal(self.dir))


class ModuleWalk(TempDir):
    def tree(self, files):
        d = tempfile.mkdtemp(dir=self.dir)
        write_tree(d, dict({"skeinlab/__init__.py": ""}, **files))
        return d

    def test_a_start_is_checked_like_an_import(self):                    # nit R2-N1
        d = self.tree({"skeinlab/unit.py": "def root():\n    return 1\n"})
        self.assertEqual(module_closure(d, ["skeinlab/unit.py"]), ["skeinlab/__init__.py", "skeinlab/unit.py"])
        write(os.path.join(d, "skeinlab", "unit", "__init__.py"), "def root():\n    return 2\n")
        with self.assertRaises(DynamicImportRefused):
            module_closure(d, ["skeinlab/unit.py"])
        for start in ("run_all.py", "skeinlab/missing.py", "skeinlab/sub/unit.py"):
            with self.assertRaises(DynamicImportRefused, msg=start):
                module_closure(self.tree({}), [start])

    def test_open_is_refused_outside_util(self):                         # Codex F's open-data case
        d = self.tree({"skeinlab/unit.py": "def root():\n    with open(__file__ + '.data') as f:\n"
                                           "        return int(f.read())\n"})
        with self.assertRaises(DynamicImportRefused):
            module_closure(d, ["skeinlab/unit.py"])

    def test_names_the_package_defines_are_read_from_init(self):
        # card S1-R6: the name is a neutral one; a refused name (source_bytes) read from __init__ is now refused
        # whatever it is bound to (tests/test_s1r6.py PackageAliases)
        d = self.tree({"skeinlab/__init__.py": "def helper(path):\n    return b''\n",
                       "skeinlab/unit.py": "from . import helper\n"})
        self.assertEqual(module_closure(d, ["skeinlab/unit.py"]), ["skeinlab/__init__.py", "skeinlab/unit.py"])
        write(os.path.join(d, "skeinlab", "helper.py"), "")                      # now both: ambiguous
        with self.assertRaises(DynamicImportRefused):
            module_closure(d, ["skeinlab/unit.py"])
        d = self.tree({"skeinlab/__init__.py": "def source_bytes(path):\n    return b''\n",
                       "skeinlab/unit.py": "from . import source_bytes\n"})
        with self.assertRaises(DynamicImportRefused):
            module_closure(d, ["skeinlab/unit.py"])


class SourceWalk(TempDir):
    """stagekit.source_digest on a toy package imported from self.dir (finding R2-F3)."""
    PKG = "skeinlabtoys1r3"
    OTHER = "toyothers1r3"

    def setUp(self):
        super().setUp()
        sys.path.insert(0, self.dir)
        self.addCleanup(self.purge)
        self.addCleanup(sys.path.remove, self.dir)

    def purge(self):
        for k in list(sys.modules):
            if k.split(".")[0] in (self.PKG, self.OTHER):
                del sys.modules[k]
        importlib.invalidate_caches()
        linecache.clearcache()

    def digest(self, files):
        write_tree(self.dir, dict({self.PKG + "/__init__.py": ""}, **files))
        self.purge()
        mod = importlib.import_module(self.PKG + ".case")
        try:
            return source_digest([mod.root])
        except StageRefused as exc:
            return "refused: " + str(exc)

    def pair(self, files, one, two):
        """The digests of the two editions (each @E@ replaced by one, then by two), both at the same paths."""
        return [self.digest({rel: text.replace("@E@", e) for rel, text in files.items()}) for e in (one, two)]

    def assertCaught(self, files, one="1", two="2"):
        a, b = self.pair(files, one, two)
        self.assertIsInstance(a, tuple, a)
        self.assertIsInstance(b, tuple, b)
        self.assertNotEqual(a[0], b[0])
        return a[1]

    def assertRefused(self, files):
        got = self.digest({rel: text.replace("@E@", "1") for rel, text in files.items()})
        self.assertIsInstance(got, str, got)
        self.assertTrue(got.startswith("refused: "), got)

    HELPERS = "def x():\n    return 1\n\n\ndef y():\n    return 2\n"
    SWAP = "left, right = @E@\n\n\ndef root(n):\n    return left() - right() if n > 4 else 0\n"

    def test_a_helper_swap_changes_the_binding(self):                    # Codex F's local-rebind (helper-swap)
        parts = self.assertCaught({self.PKG + "/h.py": self.HELPERS,
                                   self.PKG + "/case.py": "from .h import x, y\n" + self.SWAP}, "x, y", "y, x")
        self.assertIn("name:" + self.PKG + ".case.left", parts)

    def test_a_helper_swap_outside_the_package_changes_the_binding(self):     # outside-rebind
        self.assertCaught({self.OTHER + ".py": self.HELPERS,
                           self.PKG + "/case.py": "from " + self.OTHER + " import x, y\n" + self.SWAP}, "x, y", "y, x")

    def test_two_objects_with_one_name_are_refused(self):               # lambda-key
        self.assertRefused({self.PKG + "/case.py": "a = lambda: @E@\nb = lambda: 3\n\n\n"
                                                   "def root(n):\n    return a() + b() if n > 4 else 0\n"})

    def test_a_method_default_is_bound(self):                           # method-default
        self.assertCaught({self.PKG + "/case.py": "v = @E@\n\n\nclass C:\n    def f(self, x=v):\n        return x\n\n\n"
                                                  "def root(n):\n    return C().f() if n > 4 else 0\n"})

    def test_one_name_in_two_modules_is_bound_where_it_is_read(self):
        """The same function name f in modules a and b, each read by its own name from another module: swapping
        which module imports which keeps the set of bodies, so the association is recorded."""
        files = {self.PKG + "/a.py": "def f():\n    return 1\n", self.PKG + "/b.py": "def f():\n    return 2\n",
                 self.PKG + "/c.py": "from .@C@ import f\n\n\ndef other():\n    return f()\n",
                 self.PKG + "/case.py": "from .@U@ import f\nfrom .c import other\n\n\n"
                                        "def root():\n    return f() - other()\n"}
        one = self.digest({rel: t.replace("@U@", "a").replace("@C@", "b") for rel, t in files.items()})
        two = self.digest({rel: t.replace("@U@", "b").replace("@C@", "a") for rel, t in files.items()})
        self.assertNotEqual(one[0], two[0])
        alone = self.digest({self.PKG + "/a.py": "def f():\n    return 1\n",
                             self.PKG + "/case.py": "from .a import f\n\n\ndef root():\n    return f()\n"})
        self.assertFalse([p for p in alone[1] if p.startswith("name:")])     # unique: the part names fix it

    # The same pattern for values (AGENTS.md: where else does a fixed pattern appear): a value's repr need not show
    # its class, so the class of every value read, and of every value inside one, is followed and recorded.
    REPR = "    def __repr__(self):\n        return '1'\n"

    def test_a_class_inside_a_container_is_bound(self):
        self.assertCaught({self.PKG + "/case.py": "class A:\n    def f(self):\n        return @E@\n\n" + self.REPR +
                                                  "\n\ncs = (A(),)\n\n\ndef root():\n    return cs[0].f()\n"})

    def test_a_class_inside_a_default_is_bound(self):
        self.assertCaught({self.PKG + "/case.py": "class A:\n    def f(self):\n        return @E@\n\n" + self.REPR +
                                                  "\n\ndef root(x=(A(),)):\n    return x[0].f()\n"})

    def test_a_value_whose_class_is_swapped_is_caught(self):
        parts = self.assertCaught({self.PKG + "/case.py":
                                   "class A:\n    def f(self):\n        return 1\n\n" + self.REPR +
                                   "\n\nclass B:\n    def f(self):\n        return 2\n\n" + self.REPR +
                                   "\n\nv = @E@()\n\n\ndef root():\n    return v.f() if A and B else 0\n"}, "A", "B")
        self.assertIn("classes:value:" + self.PKG + ".case.v", parts)

    def test_one_builtin_name_for_two_builtins_is_refused(self):
        self.assertRefused({self.PKG + "/c.py": "from operator import sub as add\n\n\ndef other():\n    return add(2, 1)\n",
                            self.PKG + "/case.py": "from operator import add\nfrom .c import other\n\n\n"
                                                   "def root():\n    return add(1, 2) + other()\n"})

    def test_a_standard_name_from_elsewhere_is_refused(self):
        path = os.path.join(self.dir, "fractions.py")
        write(path, "def Fraction(x):\n    return x\n")
        spec = importlib.util.spec_from_file_location("fractions", path)
        planted = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(planted)
        saved = sys.modules["fractions"]
        sys.modules["fractions"] = planted
        try:
            self.assertRefused({self.PKG + "/case.py": "from fractions import Fraction\n\n\n"
                                                       "def root():\n    return Fraction(1)\n"})
        finally:
            sys.modules["fractions"] = saved
            os.remove(path)
        self.assertIsInstance(self.digest({self.PKG + "/case.py": "from fractions import Fraction\n\n\n"
                                                                  "def root():\n    return Fraction(1)\n"}), tuple)

    def test_open_is_refused(self):                                     # Codex F's open-tail
        self.assertRefused({self.PKG + "/case.py": "def root(n):\n    if n <= 4:\n        return 0\n"
                                                   "    with open(__file__ + '.data') as f:\n        return int(f.read())\n"})


class StandardModule(unittest.TestCase):                                # finding R2-I1
    def fake(self, name, origin):
        mod = types.ModuleType(name)
        mod.__spec__ = importlib.machinery.ModuleSpec(name, None, origin=origin)
        return mod

    def test_installed_packages_are_not_the_standard_library(self):
        paths = sysconfig.get_paths()
        self.assertTrue(standard_module(sys.modules["fractions"]))
        self.assertTrue(standard_module(sys.modules["sys"]))
        self.assertTrue(standard_module(self.fake("fractions", os.path.join(paths["stdlib"], "fractions.py"))))
        self.assertFalse(standard_module(self.fake("fractions", os.path.join(paths["purelib"], "fractions.py"))))
        self.assertFalse(standard_module(self.fake("fractions", os.path.join(paths["platlib"], "x", "fractions.py"))))
        self.assertFalse(standard_module(self.fake("notstandard", os.path.join(paths["stdlib"], "notstandard.py"))))
        self.assertTrue(standard_module(self.fake("itertools", "built-in")))
        self.assertFalse(standard_module(self.fake("fractions", None)))


class Probe(unittest.TestCase):                                         # Codex F's argument-method case
    class Supplied:
        def f(self):
            return 1

    class Int(int):
        pass

    def test_standard_sorts_pass(self):
        args = (None, True, 3, "s", b"b", Fraction(1, 2), (1, [2, {3: (4,)}]), {5}, frozenset({6}),
                BGraph(1, 2, ((0, 1),)), Instance(2, [[0, 1], [1, 0]], True))
        self.assertEqual(probe_call(lambda *a: a, *args), args)

    def test_a_sort_that_could_supply_methods_is_refused(self):
        for bad in (self.Supplied(), [1, self.Supplied()], {"k": (self.Supplied(),)}, self.Int(3), object()):
            with self.assertRaises(StageRefused, msg=repr(bad)):
                probe_call(lambda *a: a, bad)


class Publish(TempDir):                                                 # finding R2-I2
    def make(self, name, marker):
        p = os.path.join(self.dir, name)
        write(os.path.join(p, "m.txt"), marker)
        return p

    def marker(self, p):
        return read(os.path.join(p, "m.txt")).decode("utf-8")

    def flaky(self, fail):
        """run_all._rename failing on the given calls (counted from 1)."""
        calls = []

        def rename(src, dst):
            calls.append(src)
            if len(calls) in fail:
                raise PermissionError("held open (test)")
            os.rename(src, dst)
        return rename

    def publish(self, work, out, run_id, fail=()):
        saved = run_all._rename
        run_all._rename = self.flaky(fail)
        try:
            with contextlib.redirect_stdout(io.StringIO()) as printed:
                return run_all.publish(work, out, run_id), printed.getvalue()
        finally:
            run_all._rename = saved

    def test_where_each_tree_is_after_each_failure(self):
        out = self.make("out", "1")
        self.assertEqual(self.publish(self.make("out.staging-a", "2"), out, "a"), (None, ""))
        self.assertEqual((self.marker(out), os.listdir(self.dir)), ("2", ["out"]))
        failed, _ = self.publish(self.make("out.staging-b", "3"), out, "b", fail=(1,))       # out held open
        self.assertIn("unchanged", failed)
        self.assertEqual(self.marker(out), "2")
        shutil.rmtree(os.path.join(self.dir, "out.staging-b"))
        failed, _ = self.publish(self.make("out.staging-c", "3"), out, "c", fail=(2,))       # staging held open
        self.assertIn("unchanged", failed)
        self.assertEqual(sorted(os.listdir(self.dir)), ["out", "out.staging-c"])
        self.assertEqual(self.marker(out), "2")
        failed, _ = self.publish(os.path.join(self.dir, "out.staging-c"), out, "c", fail=(2, 3))   # undo fails too
        self.assertIn(os.path.join(self.dir, "out.previous-c"), failed)
        self.assertFalse(os.path.exists(out))
        self.assertEqual(run_all._siblings(out, run_all.PREVIOUS), [os.path.join(self.dir, "out.previous-c")])
        os.rename(os.path.join(self.dir, "out.previous-c"), out)
        saved = shutil.rmtree
        shutil.rmtree = lambda path, *a, **k: (_ for _ in ()).throw(PermissionError("held open (test)"))
        try:
            failed, printed = self.publish(os.path.join(self.dir, "out.staging-c"), out, "c")  # cleanup fails
        finally:
            shutil.rmtree = saved
        self.assertIsNone(failed)
        self.assertIn("holds this run", printed)
        self.assertEqual((self.marker(out), self.marker(os.path.join(self.dir, "out.previous-c"))), ("3", "2"))


if __name__ == "__main__":
    unittest.main()
