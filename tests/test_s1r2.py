"""Tests for card S1-R2 (Codex F's review of S1-R1, 2026-12-16-CODEX-F-SKEINLAB-S1-R1-REVIEW): the code walkers
resolve imports as Python does and refuse whatever could make them hash another file than the one Python loads
(finding F1) or miss an indirect read (findings I1, I2). The run-level findings (F2: a refusal inside a stage; I3: a
malformed manifest) are tested in test_s1.SplitRun, which already holds a small run.

Each paired case writes both editions at the same paths, so that a changed path (the source walk binds __file__
when code reads it) cannot stand in for a missed change of content (Codex F's advice)."""
import importlib
import importlib.util
import linecache
import os
import py_compile
import shutil
import sys
import tempfile
import unittest

import run_all
from skeinlab import trackb as T
from skeinlab import util
from skeinlab.util import DynamicImportRefused, module_closure

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B1_FILES = ["skeinlab/__init__.py", "skeinlab/canon.py", "skeinlab/census.py", "skeinlab/claims.py",
            "skeinlab/graphs.py", "skeinlab/holdout.py", "skeinlab/identities.py", "skeinlab/linalg_check.py",
            "skeinlab/lp.py", "skeinlab/scaling.py", "skeinlab/stage_b1.py", "skeinlab/stagekit.py",
            "skeinlab/stagerun.py", "skeinlab/trackb.py", "skeinlab/tspbounds.py", "skeinlab/tspcheck.py",
            "skeinlab/tspexact.py", "skeinlab/tspinst.py", "skeinlab/util.py"]     # card S1-R4: the worker modules


def write_tree(root, files):
    for rel, text in files.items():
        path = os.path.join(root, *rel.split("/"))
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)


class TempDir(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="skeinlab-s1r2-")
        self.addCleanup(shutil.rmtree, self.dir)


class ModuleWalk(TempDir):
    """util.module_closure on toy trees; every call gets a fresh tree."""
    BASE = {"skeinlab/__init__.py": "", "skeinlab/h.py": "v = 1\n\n\ndef f():\n    return v\n"}

    def closure(self, case, extra=None):
        d = tempfile.mkdtemp(dir=self.dir)
        files = dict(self.BASE, **{"skeinlab/case.py": case})
        files.update(extra or {})
        write_tree(d, files)
        return module_closure(d, ["skeinlab/case.py"])

    def assertRefused(self, case, extra=None):
        with self.assertRaises(DynamicImportRefused, msg=repr((case, extra))):
            self.closure(case, extra)

    # finding F1: the file hashed is the file Python loads
    def test_a_package_folder_beside_a_module_file_is_refused(self):
        case = "def root():\n    from .h import v\n    return v\n"
        self.assertIn("skeinlab/h.py", self.closure(case))
        self.assertRefused(case, {"skeinlab/h/__init__.py": "v = 2\n"})        # Python loads the package
        self.assertRefused(case, {"skeinlab/h/data.txt": "2\n"})               # a folder h, even without __init__

    def test_another_importable_file_for_the_same_name_is_refused(self):
        case = "from . import h\n"
        for name in ("h.pyc", "h.pyw", "h.pyd", "h.cp314-win_amd64.pyd", "h.cpython-314-x86_64-linux-gnu.so"):
            self.assertRefused(case, {"skeinlab/" + name: ""})
        self.assertIn("skeinlab/h.py", self.closure(case, {"skeinlab/h.py.txt": "data\n"}))   # not importable
        self.assertRefused("x = 1\n", {"skeinlab/__init__.pyd": ""})              # the package's own file

    def test_a_module_name_must_match_its_file_exactly(self):
        self.assertRefused("from . import H\n")             # h.py exists; the import system matches case exactly
        self.assertRefused("from .h.nested import x\n")
        self.assertRefused("import skeinlab.h.nested as x\n")

    def test_an_entry_at_the_top_that_could_stand_in_for_a_standard_module_is_refused(self):
        case = "from fractions import Fraction\n"
        self.closure(case, {"fractions.md": "notes\n", "notes/a.txt": "x\n", "run_all.py": "x = 1\n"})   # allowed
        for extra in ({"fractions.py": "v = 1\n"},                  # Codex F's witness L3a
                      {"fractions/__init__.py": "v = 1\n"},
                      {"numbers.py": "v = 1\n"},                     # imported by fractions itself
                      {"Fractions.py": "v = 1\n"},                   # without case
                      {"skeinlab.py": "v = 1\n"}):
            self.assertRefused(case, extra)

    # finding I1: indirect reads
    def test_indirect_reads_of_modules_and_attributes_are_refused(self):
        bodies = (
            "import operator\nf = operator.attrgetter('modules')\n",          # operator-attrgetter
            "from operator import attrgetter\n", "from operator import methodcaller\n",
            "import inspect\nf = inspect.getattr_static\n",                     # inspect-static
            "import inspect\ni = inspect\n",                                    # assigned-alias
            "import inspect\nf = (inspect,)[0].getsource\n",                    # attribute-chain
            "def a():\n    import inspect as x\n    return x.getsource\n\n\n"
            "def b():\n    import os as x\n    return x.listdir\n",              # alias-scope
            # card S1-R3 refuses `import inspect` outside stagekit.py, so the three rules above get allowed modules too
            "import os\ni = os\n", "import os\nf = (os,)[0].listdir\n",
            "def a():\n    import json as x\n    return x.dumps\n\n\ndef b():\n    import os as x\n    return x.listdir\n",
            "import os\nf = os.path.os.system\n",                               # through a module's own import
            "import os\nf = os.path\n", "import os\nos.sep = '-'\n",           # a module as a value; a write
            "import os\n\n\ndef f(x):\n    return os\n", "import os\nprint(os)\n",
            "from operator import add\nm = add.__self__\n",                    # a builtin's module
            "def f(x):\n    return x.__getattribute__('modules')\n",
            "import types\nbuild = types.FunctionType\n",                       # types-indirect
            "import types\nf = types.FunctionType(None, {})\n",
            "import json.decoder\n", "from json.decoder import JSONDecoder\n", "import json.nonexistent\n",
            "from json import nonexistent\n", "import os.path\n",                # dotted or unlisted standard names
            "import marshal\n", "from .h import *\n",
            "f = __loader__\n", "f = __spec__\n", "help('modules')\n",
            "from .h import missing\n", "from . import h\nx = h.missing\n", "from . import h\nh.v = 2\n",
        )
        for body in bodies:
            self.assertRefused(body)

    def test_a_module_reexported_by_a_package_module_is_refused(self):
        side = {"skeinlab/stagekit.py": "import inspect\n"}
        self.assertRefused("from .stagekit import inspect\n\n\ndef root(x):\n    return inspect.getsource(x)\n", side)
        self.assertRefused("from . import stagekit\n\n\ndef root(x):\n    return stagekit.inspect.getsource(x)\n", side)
        self.assertRefused("from .h import v as x\nfrom . import h as x\n")       # one name, two imports

    def test_allowed_forms_still_pass(self):
        case = ("import os\nimport types\nimport skeinlab.h as hh\nfrom . import h\nfrom .h import f, v\n"
                "from operator import add as plus\n\n\ndef root(x):\n"
                "    p = os.path.join('a', 'b')\n"
                "    if isinstance(x, (types.FunctionType, int)) or isinstance(x, types.ModuleType):\n"
                "        return plus(hh.v, h.f()) + v + f()\n    return p\n")
        self.assertEqual(self.closure(case), ["skeinlab/__init__.py", "skeinlab/case.py", "skeinlab/h.py"])

    def test_the_package_passes_and_b1_keeps_its_files(self):
        everything = ["skeinlab/" + n for n in sorted(os.listdir(os.path.join(ROOT, "skeinlab"))) if n.endswith(".py")]
        self.assertEqual(module_closure(ROOT, everything), everything)
        self.assertEqual(module_closure(ROOT, run_all.TRACK_B_CODE["B1"]), B1_FILES)

    def test_the_lists_name_only_allowed_modules(self):
        used = {c.split(".")[0] for c in util.ALLOWED_CHAINS} | set(util.ALLOWED_FROM)
        self.assertEqual(used, set(util.STDLIB_ALLOWED))
        self.assertNotIn("marshal", util.STDLIB_ALLOWED)
        self.assertTrue(all(c.startswith("types.") for c in util.VALUE_ONLY))
        # card S1-R3: the loader (__init__.py) and the one user of `open` (util.py) are exceptions too; card S1-R4:
        # and the stage worker, for its request argument; card S1-R10: and the dispatcher's check, which compiles (never
        # runs) run_all.py to read its instructions
        self.assertEqual(util.WALKER_EXCEPTIONS.keys(), {"skeinlab/stagekit.py", "skeinlab/__init__.py",
                                                         "skeinlab/util.py", "skeinlab/stagerun.py",
                                                         "skeinlab/dispatchwalk.py"})
        self.assertEqual(util.WALKER_EXCEPTIONS["skeinlab/dispatchwalk.py"],      # card S1-R11: and dis's lists
                         {"compile", "import dis", "dis.get_instructions", "dis.hasname", "dis.haslocal",
                          "dis.hasfree", "co_consts"})                # card S1-R13: and the nested code


class LoadedOrigins(TempDir):
    """run_all.loaded_origins_refusal: what this process loaded, and where from (finding F1)."""

    def test_this_process_loaded_the_package_from_root(self):
        self.assertIsNone(run_all.loaded_origins_refusal(ROOT))
        self.assertIsNotNone(run_all.loaded_origins_refusal(self.dir))        # the package is not under self.dir

    def planted(self, name, text):
        path = os.path.join(self.dir, name.split(".")[-1] + ".py")
        with open(path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
        spec = importlib.util.spec_from_file_location(name, path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod

    def test_a_package_module_from_elsewhere_is_refused(self):
        sys.modules["skeinlab.planted"] = self.planted("skeinlab.planted", "v = 1\n")
        try:
            self.assertIn("skeinlab.planted", run_all.loaded_origins_refusal(ROOT))
        finally:
            del sys.modules["skeinlab.planted"]
        self.assertIsNone(run_all.loaded_origins_refusal(ROOT))

    def test_a_standard_module_from_elsewhere_is_refused(self):
        saved = sys.modules["fractions"]
        sys.modules["fractions"] = self.planted("fractions", "v = 1\n")      # Codex F's witness, in this process
        try:
            self.assertIn("fractions", run_all.loaded_origins_refusal(ROOT))
        finally:
            sys.modules["fractions"] = saved
        self.assertIsNone(run_all.loaded_origins_refusal(ROOT))

    def test_cached_bytecode_is_never_read(self):
        """A stale cache file whose recorded second and size match the source runs the old code by default; with
        run_all's prefix the source is compiled instead."""
        self.assertTrue(os.path.isfile(run_all.__file__))
        self.assertTrue(sys.pycache_prefix.startswith(os.path.abspath(run_all.__file__) + os.sep))
        name = "skeinlabtoys1r2pyc"
        src = os.path.join(self.dir, name + ".py")
        with open(src, "w", encoding="utf-8", newline="\n") as fh:
            fh.write("v = 1\n")
        st = os.stat(src)
        saved = sys.pycache_prefix
        sys.path.insert(0, self.dir)
        try:
            sys.pycache_prefix = None
            cache = importlib.util.cache_from_source(src)
            py_compile.compile(src, cfile=cache, invalidation_mode=py_compile.PycInvalidationMode.TIMESTAMP)
            with open(src, "w", encoding="utf-8", newline="\n") as fh:
                fh.write("v = 2\n")                                  # same size
            os.utime(src, ns=(st.st_atime_ns, st.st_mtime_ns))       # same second
            values = []
            for prefix in (None, saved):
                sys.pycache_prefix = prefix
                sys.modules.pop(name, None)
                importlib.invalidate_caches()
                values.append(importlib.import_module(name).v)
            self.assertEqual(values, [1, 2])                         # the stale cache, then the source
        finally:
            sys.pycache_prefix = saved
            sys.path.remove(self.dir)
            sys.modules.pop(name, None)


class SourceWalk(TempDir):
    """stagekit.source_digest on a toy package imported from self.dir (finding I2). Both editions of a pair are
    written at the same paths; @V@ becomes 1, then 2."""
    PKG = "skeinlabtoys1r2"
    OTHER = "toyothers1r2"          # no "skeinlab" prefix: S1-R1's walker recorded such a module unread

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

    def digest(self, case, extra=None, v=1):
        files = {self.PKG + "/__init__.py": "", self.PKG + "/case.py": case}
        files.update(extra or {})
        write_tree(self.dir, {rel: text.replace("@V@", str(v)) for rel, text in files.items()})
        self.purge()
        mod = importlib.import_module(self.PKG + ".case")
        try:
            return run_all.source_digest([mod.root])
        except run_all.StageRefused as exc:
            return "refused: " + str(exc)

    def assertRefused(self, case, extra=None):
        got = self.digest(case, extra)
        self.assertIsInstance(got, str, case)
        self.assertTrue(got.startswith("refused: "), case)

    def assertCaught(self, case, extra=None):
        one, two = self.digest(case, extra, 1), self.digest(case, extra, 2)
        self.assertIsInstance(one, tuple, one)
        self.assertIsInstance(two, tuple, two)
        self.assertNotEqual(one[0], two[0], case)
        return one[1]

    def test_local_imports_are_refused(self):
        h = {self.PKG + "/h.py": "def f():\n    return @V@\n"}
        self.assertRefused("def root():\n    from .h import f\n    return f()\n", h)        # local-from
        self.assertRefused("def root():\n    from . import h\n    return h.f()\n", h)      # local-relative
        self.assertRefused("def root(k=5):\n    from .h import f\n    return f() + k\n", h)  # value-probe-limit
        self.assertRefused("def root():\n    import fractions\n    return fractions.Fraction(1)\n")

    def test_a_builtin_under_another_name_is_bound_by_what_it_is(self):
        case = "from operator import @OP@ as op\n\n\ndef root():\n    return op(2, 1)\n"
        one = self.digest(case.replace("@OP@", "add"))
        two = self.digest(case.replace("@OP@", "sub"))
        self.assertNotEqual(one[0], two[0])                                                # builtin-alias
        self.assertIn("outside:add", self.digest("from operator import add\n\n\ndef root():\n    return add(2, 1)\n")[1])

    def test_defaults_that_are_not_values_are_refused(self):
        self.assertRefused("class C:\n    v = 1\n\n\ndef root(x=C):\n    return x.v\n")          # class-default
        self.assertRefused("def helper():\n    return 1\n\n\ndef root(f=helper):\n    return f()\n")
        self.assertIsInstance(self.digest("N = 3\n\n\ndef root(x=N):\n    return x\n"), tuple)   # a value default

    def test_attributes_and_decorators_are_refused(self):
        self.assertRefused("def deco(f):\n    f.v = 1\n    return f\n\n\n@deco\ndef root():\n    return root.v\n")
        self.assertRefused("def root():\n    return root.v\n\n\nroot.v = 1\n")
        self.assertRefused("def deco(f):\n    return f\n\n\n@deco\ndef root():\n    return 1\n")
        self.assertRefused("def deco(c):\n    return c\n\n\n@deco\nclass C:\n    v = 1\n\n\ndef root():\n    return C.v\n")

    def test_a_namedtuple_subclass_with_a_staticmethod_is_refused(self):
        self.assertRefused("from collections import namedtuple\n\n\ndef f():\n    return 1\n\n\n"
                           "class C(namedtuple('P', 'x')):\n    @staticmethod\n    def g():\n        return f()\n\n\n"
                           "def root():\n    return C.g()\n")

    def test_a_builtin_bound_to_an_object_is_refused(self):
        self.assertRefused("CACHE = {1: 2}\nget = CACHE.get\n\n\ndef root():\n    return get(1)\n")

    def test_a_function_made_at_run_time_is_refused(self):
        ns = {"__name__": self.PKG + ".made"}
        exec(compile("def root():\n    return 1\n", "<made at run time>", "exec"), ns)
        with self.assertRaises(run_all.StageRefused):
            run_all.source_digest([ns["root"]])

    def test_bases_class_attributes_and_classes_of_values_are_followed(self):
        parts = self.assertCaught("class B:\n    def g(self):\n        return @V@\n\n\nclass C(B):\n    pass\n\n\n"
                                  "def root():\n    return C().g()\n")                       # an inherited method
        self.assertIn(self.PKG + ".case.B", parts)
        parts = self.assertCaught("def helper():\n    return @V@\n\n\nclass C:\n    v = helper()\n\n\n"
                                  "def root():\n    return C.v\n")                           # a computed class attribute
        self.assertIn("attribute:" + self.PKG + ".case.C.v", parts)
        parts = self.assertCaught("class Rule:\n    def apply(self):\n        return @V@\n\n    def __repr__(self):\n"
                                  "        return 'Rule()'\n\n\nRULE = Rule()\n\n\ndef root():\n    return RULE.apply()\n")
        self.assertIn(self.PKG + ".case.Rule", parts)                                       # a value's class
        parts = self.assertCaught("class C:\n    x: int = @V@\n\n\ndef root():\n    return C.x\n")
        self.assertIn("attribute:" + self.PKG + ".case.C.x", parts)        # annotations are bookkeeping, x a value

    def test_code_outside_the_standard_library_is_followed(self):
        parts = self.assertCaught("from " + self.OTHER + " import helper\n\n\ndef root():\n    return helper()\n",
                                  {self.OTHER + ".py": "def helper():\n    return @V@\n"})
        self.assertIn(self.OTHER + ".helper", parts)
        parts = self.digest("from fractions import Fraction\n\n\ndef root():\n    return Fraction(1)\n")[1]
        self.assertIn("outside:fractions.Fraction", parts)                                  # recorded, not followed

    def test_the_reviewed_sources_are_unchanged(self):
        """S1-R2's rules leave every reviewed source digest as its review bound it (B1's nine lemmas, A6's three
        definitions and its gadgets) and refuse none of them."""
        for name, (src, _probe) in sorted(T._REVIEWED_DIGESTS.items()):
            self.assertEqual(run_all.source_digest(T.lemma_roots(name))[0], src, name)
        for name, want in sorted(run_all.A6_REVIEWED_SOURCES.items()):
            self.assertEqual(run_all.definition_sources(name)[0], want, name)
        self.assertEqual(run_all.gadget_sources()[0], run_all.A6_REVIEWED_GADGET_SOURCES)


if __name__ == "__main__":
    unittest.main()
