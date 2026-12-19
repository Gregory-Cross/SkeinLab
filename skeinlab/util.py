"""Canonical JSON, hashing and float-free loading.

canonical JSON: json.dumps with sorted keys, separators (",", ":") and ensure_ascii=False,
applied only to values built from dict, list, str, int, bool and None. Floats are refused on
the way out (check_no_floats) and on the way in (loads_strict raises on any float literal,
NaN or Infinity).
"""
import ast
import gzip
import hashlib
import io
import json
import os
import sys

from . import importing, source_bytes


class FloatRefused(ValueError):
    pass


def check_no_floats(obj, path="$"):
    """Raise FloatRefused if obj contains a float anywhere; TypeError on other unknown types.

    Only dict (str keys), list, tuple, str, int, bool and None are allowed.
    """
    if type(obj).__name__ == "float":
        raise FloatRefused("float at " + path)
    if isinstance(obj, bool) or obj is None or isinstance(obj, (int, str)):
        return
    if isinstance(obj, dict):
        for key, val in obj.items():
            if not isinstance(key, str):
                raise TypeError("non-string key at " + path)
            check_no_floats(val, path + "." + key)
        return
    if isinstance(obj, (list, tuple)):
        for i, val in enumerate(obj):
            check_no_floats(val, path + "[" + str(i) + "]")
        return
    raise TypeError("unsupported type " + type(obj).__name__ + " at " + path)


def canonical_json(obj):
    check_no_floats(obj)
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def sha256_hex(data):
    if isinstance(data, str):
        data = data.encode("utf-8")
    return hashlib.sha256(data).hexdigest()


def sha256_of_obj(obj):
    return sha256_hex(canonical_json(obj))


def _refuse_float(text):
    raise FloatRefused("float literal in JSON: " + text)


def _refuse_constant(text):
    raise FloatRefused("non-finite constant in JSON: " + text)


def loads_strict(text):
    """json.loads with a parse_float hook that raises (and NaN/Infinity refused)."""
    return json.loads(text, parse_float=_refuse_float, parse_constant=_refuse_constant)


# Card S1-R3 (Codex F's open-data case): this file is the package's only user of `open` (both code walkers refuse the
# name elsewhere), so every file a stage reads passes through read_bytes. Card S1-R4 (finding R3-F4): every read is
# recorded, from the moment this module is imported (before any package module that can call read_bytes runs), in
# one log for the process: (absolute path, the SHA-256 of the bytes read). A read made while the package's loader
# runs a module body (at import time, where it may set the module's constants) is also kept in a second log, and
# every stage counts it as an input (stagekit.stage_reads). Whether a file exists is asked through exists, which
# records the answer (ABSENT, or PRESENT when the file is not read), so a branch on a missing file is an input too.
# There is no earlier read path: the walkers refuse `open`, os.path.exists, os.path.isdir, os.listdir and the snapshot
# readers outside the files that hold them (WALKER_EXCEPTIONS).
ABSENT, PRESENT = "absent", "present"
_log = []
_import_log = []
# Card S1-R5 (Codex Q's S1-R4 finding 3: a file opened some other way, Path.read_bytes for one, leaves no record): a
# PEP 578 audit hook keeps, from the moment this module is imported, the absolute path of every file under the
# repository root that is opened other than by this module (_QUIET counts this module's own opens). run_all and the
# stage interpreter refuse a stage that opened such a file outside the output folder and the code the process kept
# (stagekit.foreign_opens). The hook only records; it never raises, so it cannot change what an open does. Asking
# whether a file exists has no audit event: the code walkers refuse those calls outside this file (and run_all's
# housekeeping, stagekit.dispatcher_refusal).
_REPO = os.path.normcase(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))) + os.sep
_opens = []
_QUIET = [0]


def _audit(event, args):
    if event != "open" or _QUIET[0]:
        return
    try:
        path = args[0]
        if isinstance(path, int):
            return
        key = os.path.normcase(os.path.abspath(os.fsdecode(os.fspath(path))))
        if key.startswith(_REPO):
            _opens.append(key)
    except Exception:           # a path the hook cannot name is not a repository file
        return


sys.addaudithook(_audit)


def opens_mark():
    """Card S1-R5: the position in the process's log of repository files opened other than through this module."""
    return len(_opens)


def opens_since(mark):
    """Card S1-R5: the normalised absolute paths of repository files opened other than through this module since
    opens_mark() returned `mark`."""
    return list(_opens[mark:])


def _record(path, mark, gate=False):
    entry = (os.path.abspath(path), mark)
    if gate:                    # card S1-R6: the gate reader's own reads, kept apart (gate_read_bytes, gate_exists)
        _gate_log.append(entry)
        return
    _log.append(entry)
    if importing():
        _import_log.append(entry)


# Card S1-R6 (Codex Q's S1-R5 finding 2, review_data): the reads of the gate reader (stagekit.gate_index and
# stagekit.gate_entry, which read reviews/gate.json and the review files it names) are told from every other read by
# who makes them, not by where the file lies: they go to this log only, through gate_read_bytes and gate_exists, which
# both code walkers refuse outside stagekit. Every other read, a file under reviews/ included, is data: it is in the
# read log, so it is an input of its stage and is bound by every proof key taken after it.
_gate_log = []


def gate_mark():
    """Card S1-R6: the position in the gate reader's log now."""
    return len(_gate_log)


def gate_reads_since(mark):
    """Card S1-R6: the gate reader's reads since gate_mark() returned `mark`, as reads_since gives reads."""
    return list(_gate_log[mark:])


def gate_read_bytes(path):
    """Card S1-R6: read_bytes for the gate reader only (stagekit); recorded in the gate reader's log."""
    data = _raw_bytes(path)
    _record(path, content_sha256(path, data), gate=True)
    return data


def gate_exists(path):
    """Card S1-R6: exists for the gate reader only (stagekit); recorded in the gate reader's log."""
    found = os.path.exists(path)
    _record(path, PRESENT if found else ABSENT, gate=True)
    return found


def read_mark():
    """The position in the process's read log now (reads_since(read_mark()) is what is read from now on)."""
    return len(_log)


def reads_since(mark):
    """The reads recorded since read_mark() returned `mark`: a list of (absolute path, mark), the mark being the
    file's SHA-256 (content_sha256), ABSENT or PRESENT."""
    return list(_log[mark:])


def import_reads():
    """Every read this process made at import time, in order."""
    return list(_import_log)


def _raw_bytes(path):
    _QUIET[0] += 1
    try:
        with open(path, "rb") as fh:
            return fh.read()
    finally:
        _QUIET[0] -= 1


def content_sha256(path, data):
    """Card D8-2 (outside review, G8 and P11): the SHA-256 by which every record names the file at `path` holding the
    bytes `data`: of the decompressed bytes when the name ends in .gz, of the bytes themselves otherwise. Two builds of
    zlib may compress the same content to different bytes, so a .gz file is bound by its content, and a reader on
    another platform can compare a published file with a rerun's. What this does not bind is the gzip wrapping (the
    compression level, the header), which no reader of these files looks at. Bytes named .gz that are not one whole gzip
    file have no content; they get a SHA-256 of their own, prefixed so that it equals no content's."""
    if path.endswith(".gz"):
        try:
            data = gzip.decompress(data)
        except Exception:       # BadGzipFile, EOFError or zlib.error: damaged, cut short, or not gzip
            data = b"not a gzip file\0" + data
    return hashlib.sha256(data).hexdigest()


def read_bytes(path):
    data = _raw_bytes(path)
    _record(path, content_sha256(path, data))
    return data


def exists(path):
    """os.path.exists, with the answer recorded (card S1-R4)."""
    found = os.path.exists(path)
    _record(path, PRESENT if found else ABSENT)
    return found


def peek_exists(path):
    """Card S1-R5: os.path.exists, not recorded. Only for checks that compare a file with what a stage recorded (the
    reuse, publication and live checks of run_all), which are not reads a computation depends on; the dispatcher's
    walker refuses it in stage code (stagekit.dispatcher_refusal)."""
    return os.path.exists(path)


def peek_sha256(path):
    """Card S1-R5: a file's SHA-256 (content_sha256), not recorded (as peek_exists)."""
    return content_sha256(path, _raw_bytes(path))


def peek_bytes(path):
    """Card S1-R5: a file's bytes, not recorded (as peek_exists): the lock file, which is not an input."""
    return _raw_bytes(path)


def folder_digest(folder, skip):
    """Card D8-2 (P10): (SHA-256, count) of the .py files under `folder`, subfolders whose name is in `skip` left out:
    the SHA-256 over their relative paths in order, each followed by the SHA-256 of its bytes. Not recorded: only
    stagekit.stdlib_sha256 calls it, for the interpreter's standard library, which lies outside the repository and is
    named in every code version rather than among a stage's inputs; the code walkers refuse it elsewhere."""
    files, todo = [], [""]
    while todo:
        sub = todo.pop()
        for name in os.listdir(os.path.join(folder, sub)):
            rel = sub + "/" + name if sub else name
            if name.endswith(".py"):
                files.append(rel)
            elif name not in skip and os.path.isdir(os.path.join(folder, rel)):
                todo.append(rel)
    h = hashlib.sha256()
    for rel in sorted(files):
        h.update(rel.encode("utf-8") + b"\0" + hashlib.sha256(_raw_bytes(os.path.join(folder, rel))).digest())
    return h.hexdigest(), len(files)


def read_lines(path):
    """The lines of a UTF-8 text file as a file opened with newline="" gives them (ends kept, none translated)."""
    return text_lines(read_bytes(path))


def text_lines(data):
    """Card S1-R6: the lines of UTF-8 bytes as read_lines gives a file's (for bytes already read and verified)."""
    return io.StringIO(data.decode("utf-8"), newline="").readlines()


def _parent(path):
    parent = os.path.dirname(path)
    if parent:
        os.makedirs(parent, exist_ok=True)


def _write(path, mode, data, **text):
    _parent(path)
    _QUIET[0] += 1
    try:
        with open(path, mode, **text) as fh:
            fh.write(data)
    finally:
        _QUIET[0] -= 1


def write_text(path, text):
    """Write UTF-8 text with LF line endings."""
    _write(path, "w", text, encoding="utf-8", newline="\n")


def append_text(path, text):
    """Append UTF-8 text with LF line endings."""
    _write(path, "a", text, encoding="utf-8", newline="\n")


def write_bytes(path, data):
    _write(path, "wb", data)


def file_sha256(path):
    """The SHA-256 that names a file in every record (content_sha256); the read is recorded."""
    return content_sha256(path, read_bytes(path))


def qdiv(a, b):
    """Exact quotient of two Fractions/ints as a Fraction, without the '/' operator."""
    from fractions import Fraction
    b = Fraction(b)
    if b == 0:
        raise ZeroDivisionError("qdiv by zero")
    return Fraction(a) * Fraction(b.denominator, b.numerator)


def code_version(root):
    """SHA-256 over the sorted source files of the package and run_all.py (path + bytes)."""
    files = [os.path.join(root, "run_all.py")]
    pkg = os.path.join(root, "skeinlab")
    for name in sorted(os.listdir(pkg)):
        if name.endswith(".py"):
            files.append(os.path.join(pkg, name))
    return _files_digest(root, files)


class DynamicImportRefused(ValueError):
    """The closure walker met code it cannot resolve statically (card S1-R1: it fails closed)."""


# Card S1-R1 (findings S1-I1 and A6R3-N1), tightened by card S1-R2 (findings F1, I1, I2): the fail-closed lists both
# code walkers use, module_closure here (a Track B stage's code version) and stagekit.source_digest (a lemma's source
# binding). Each entry is a way for code to reach other code by name, by text or through the interpreter, which a
# static walk cannot follow; meeting one is a refusal, never a silent pass.
# Names, as a bare name (module_closure) or anywhere in a followed code object's names (source_digest):
REFUSED_NAMES = frozenset({"__import__", "exec", "eval", "compile", "globals", "locals", "vars", "getattr", "setattr",
                           "delattr", "__builtins__", "breakpoint", "help", "__loader__", "__spec__", "open",
                           "source_bytes", "source_lines", "keep_source",     # card S1-R4: the snapshot readers
                           "peek_exists", "peek_sha256", "peek_bytes",        # card S1-R5: the unrecorded checks
                           "folder_digest",                                   # card D8-2: the standard library's digest
                           "gate_read_bytes", "gate_exists",                  # card S1-R6: the gate reader, which
                           "gate_index", "gate_entry"})                       # only stagekit's proof code calls
# Attributes, on any object (__self__ of a builtin function is its module; __getattribute__ and __getattr__ read an
# attribute named by a string; __reduce__ hands out constructors):
REFUSED_ATTRS = frozenset({"__import__", "__builtins__", "__dict__", "__globals__", "__code__", "__closure__",
                           "__wrapped__", "__subclasses__", "__loader__", "__spec__", "modules", "_getframe",
                           "f_globals", "f_locals", "f_back", "f_builtins", "tb_frame", "gi_frame", "cr_frame",
                           "ag_frame", "__self__", "__getattribute__", "__getattr__", "__reduce__", "__reduce_ex__"})
# Card S1-R13 (Codex Q's S1-R12 finding; Claude A's rule): attributes are refused by family as well as by name, in
# every spelling (a dotted read, write or deletion, and a class pattern's keyword): every dunder but PLAIN_DUNDERS (the
# three the package and the dispatcher use: a class's or exception's name, a constructor, an equality), and every
# attribute of tracebacks, frames, generators, coroutines, async generators and code objects (REFLECTIVE_PREFIXES).
REFLECTIVE_PREFIXES = ("tb_", "f_", "gi_", "cr_", "ag_", "co_")
PLAIN_DUNDERS = frozenset({"__init__", "__eq__", "__name__"})


def reflective(name):
    """Card S1-R13: True if the attribute `name` is in a refused family: a dunder outside PLAIN_DUNDERS, or a name
    with one of REFLECTIVE_PREFIXES."""
    dunder = len(name) > 4 and name.startswith("__") and name.endswith("__")
    return (dunder and name not in PLAIN_DUNDERS) or name.startswith(REFLECTIVE_PREFIXES)


# The standard modules a closure may import, by `import m` or `from m import x` with m exactly one of these (never a
# dotted name such as os.path or json.decoder): those the package uses now. Any other import (run_all, builtins,
# importlib, runpy, subprocess, ctypes, gc, marshal, ...) is refused; adding a module here is a reviewed change.
STDLIB_ALLOWED = frozenset({"array", "ast", "collections", "fractions", "gzip", "hashlib", "io", "itertools",
                            "json", "operator", "os", "re", "sys", "time", "types"})
# Card S1-R2 (finding I1): a standard module name is used only to read one of these exact dotted names, the module
# followed by the whole chain of attributes a file writes after it (so os.path.join is allowed, and os.path alone,
# os.path.os.system or a new member are not). The names under "types" (VALUE_ONLY) appear only as the class argument
# of isinstance or issubclass: never called, assigned or passed on. Adding a name is a reviewed change.
ALLOWED_CHAINS = frozenset({
    "ast.AnnAssign", "ast.AsyncFor", "ast.AsyncFunctionDef", "ast.AsyncWith", "ast.Assign", "ast.Attribute",
    "ast.AugAssign", "ast.Call", "ast.ClassDef", "ast.Compare", "ast.Constant",       # card S1-R5: dispatchwalk.py
    "ast.For", "ast.FunctionDef", "ast.If", "ast.Import",
    "ast.Global", "ast.Nonlocal", "ast.Lambda", "ast.ListComp", "ast.SetComp",       # card S1-R6: dispatchwalk.py
    "ast.DictComp", "ast.GeneratorExp", "ast.ExceptHandler", "ast.MatchAs", "ast.MatchStar", "ast.MatchMapping",
    "ast.TypeAlias",                                                                   # card S1-R7: dispatchwalk.py
    "ast.Store",                                                                       # card S1-R8: dispatchwalk.py
    "ast.dump",                                                                        # card S1-R11: dispatchwalk.py
    "ast.MatchClass",                                                     # card S1-R13: dispatchwalk.py and util.py
    "ast.ImportFrom", "ast.List", "ast.Load", "ast.Name", "ast.Starred", "ast.Try", "ast.Tuple", "ast.While",
    "ast.With", "ast.iter_child_nodes", "ast.parse", "ast.walk",
    "gzip.compress", "gzip.decompress",                                                # card D8-2: content_sha256
    "hashlib.sha256", "io.StringIO", "json.dumps", "json.loads",
    "os.makedirs", "os.path.abspath", "os.path.dirname",
    "os.path.join", "os.path.relpath", "os.remove", "re.I", "re.compile", "sys.byteorder", "sys.stdlib_module_names",
    "time.perf_counter_ns",
    "types.BuiltinFunctionType", "types.CodeType", "types.FunctionType", "types.MemberDescriptorType",
    "types.ModuleType"})
VALUE_ONLY = frozenset(c for c in ALLOWED_CHAINS if c.startswith("types."))
# ... and these members, by `from m import x` (functions and classes, never modules):
ALLOWED_FROM = {"array": frozenset({"array"}), "collections": frozenset({"namedtuple"}),
                "fractions": frozenset({"Fraction"}),
                "itertools": frozenset({"combinations", "permutations", "product", "repeat"}),
                "operator": frozenset({"add", "mul", "sub"})}
# The files allowed some of the refused names, imports ("import m") or dotted names, each for one job:
# - stagekit.py holds source_digest, the source-follower, which reads these to bind source text and never runs what it
#   reads (inspect reads source files, so card S1-R3 allows it here only), and standard_module, which tells the
#   interpreter's own library from other code (card S1-R3, R2-I1);
# - __init__.py holds the package's loader (card S1-R3, R2-F1): it reads each module file once, compiles and runs those
#   bytes, and checks its own code against its own bytes;
# - util.py is the package's only user of `open` (card S1-R3), so every file a stage reads is recorded; card S1-R4: it
#   is also the only file that asks whether a file exists or lists a folder (os.path.exists, os.path.isdir, os.listdir:
#   util.exists records the answer; the walkers list folders of code), and reads code through the snapshot
#   (source_bytes) to hash it;
# - stagekit.py also names the interpreter a stage runs on (card S1-R4: sys.version, sys.executable) and checks which
#   modules a process loaded (sys.modules, sys.flags, sys.orig_argv, os.getcwd).
WALKER_EXCEPTIONS = {
    "skeinlab/stagekit.py": frozenset({"vars", "getattr", "__globals__", "__code__", "__closure__", "__wrapped__",
                                       # card S1-R13: the source-follower's reads of reflective attributes, and the
                                       # instructions it reads attribute names from (_attribute_names)
                                       "__bases__", "__defaults__", "__kwdefaults__", "__module__", "__qualname__",
                                       "co_consts", "co_firstlineno", "co_names", "import dis",
                                       "dis.get_instructions",
                                       "__dict__", "__self__", "import inspect", "inspect.getsource",
                                       "inspect.getmodule", "inspect.getfile", "inspect.getblock",
                                       "import sysconfig", "sysconfig.get_paths", "os.path.normcase",
                                       "os.path.realpath", "os.sep", "sys.base_prefix", "sys.version",
                                       "sys.executable", "sys.modules", "sys.modules.items", "sys.flags",
                                       "sys.flags.dont_write_bytecode", "sys.flags.ignore_environment",
                                       "sys.flags.no_user_site", "sys.flags.no_site", "sys.flags.isolated",
                                       "sys.flags.inspect", "sys.flags.hash_randomization", "sys.flags.utf8_mode",
                                       "sys.platform",
                                       # card S1-R5: the pinned interpreter (hash_seed, pinned_env, pinned_refusal)
                                       "sys.flags.optimize", "os.environ", "os.environ.get", "os.environ.items",
                                       "sys.pycache_prefix",       # card S1-R5: foreign_opens
                                       "gate_read_bytes", "gate_exists",   # card S1-R6: the gate reader
                                       "gate_index", "gate_entry",
                                       "folder_digest", "sys.implementation.cache_tag",    # card D8-2: P10

                                       "sys.flags.interactive", "sys.orig_argv", "os.getcwd", "__spec__",
                                       "modules"}),
    "skeinlab/__init__.py": frozenset({"compile", "exec", "getattr", "open", "__spec__", "__dict__", "_getframe",
                                       "sys._getframe", "sys.meta_path", "sys.meta_path.insert", "os.path.normcase",
                                       "os.listdir", "source_bytes", "source_lines",
                                       "f_code"}),         # card S1-R13: the loader's check of its own code
    # card S1-R5: util also keeps the audit hook (sys.addaudithook; os.fspath, os.fsdecode and os.path.normcase name an
    # opened path) and the unrecorded checks (peek_exists, peek_sha256, peek_bytes)
    "skeinlab/util.py": frozenset({"open", "os.path.exists", "os.path.isdir", "os.listdir", "source_bytes",
                                   "sys.addaudithook", "os.fspath", "os.fsdecode", "os.path.normcase", "os.sep"}),
    # card S1-R4: the stage worker reads the one request argument its interpreter was started with
    "skeinlab/stagerun.py": frozenset({"sys.argv"}),
    # card S1-R10: the dispatcher's check compiles run_all.py's bytes (never runs them: exec and eval stay refused) and
    # reads the instructions, to learn where Python reads a name from the module (dispatchwalk._module_reads)
    "skeinlab/dispatchwalk.py": frozenset({"compile", "import dis", "dis.get_instructions",
                                           # card S1-R11: the instructions that name a variable or attribute
                                           "dis.hasname", "dis.haslocal", "dis.hasfree",
                                           "co_consts"})}      # card S1-R13: the nested code objects it compiles
# Card S1-R2 (finding F1): the endings of a file Python may import, on any platform: source, bytecode and extension
# modules (.pyd on Windows; .so elsewhere, tagged names such as m.cpython-314-x86_64-linux-gnu.so included).
IMPORT_SUFFIXES = (".py", ".pyw", ".pyc", ".pyd", ".so")


def _stem(name):
    return name.split(".")[0].lower()


def _importable(folder, name):
    return name.lower().endswith(IMPORT_SUFFIXES) or os.path.isdir(os.path.join(folder, name))


def check_root(root):
    """Card S1-R2 (finding F1): DynamicImportRefused if an entry at the top of root could be imported in place of a
    standard module (a name in sys.stdlib_module_names, compared without case) or of the package. A script run from
    root, and a test run there, find root first on the module search path, so root/fractions.py would replace the
    standard fractions for every module that imports it, the package's own included (Codex F's witness L3a).
    Allowed: the package folder root/skeinlab, and files whose ending is not an import ending (README.md)."""
    names = {n.lower() for n in sys.stdlib_module_names}
    for name in sorted(os.listdir(root)):
        if name == "skeinlab" and os.path.isdir(os.path.join(root, name)):
            continue
        if (_stem(name) in names or _stem(name) == "skeinlab") and _importable(root, name):
            raise DynamicImportRefused(name + " at the top of " + root + " could be imported in place of the module " +
                                       _stem(name) + " (card S1-R2: rename or remove it)")


def _module_file(pkgdir, listing, m, rel):
    """The one file Python loads for skeinlab.m from pkgdir, as a relative path (card S1-R2, finding F1): skeinlab/m.py,
    spelled with this exact case, and no other entry Python could load for that name (a folder m, with or without an
    __init__ file, which Python prefers to m.py; m.pyd or another extension module, which it also prefers; m.pyc;
    m.pyw; an entry differing only in case)."""
    want = m + ".py"
    if m == "*" or "." in m or want not in listing:
        raise DynamicImportRefused(rel + " imports skeinlab." + m + ", which is not a module file")
    clash = sorted(e for e in listing if e != want and _stem(e) == m.lower() and _importable(pkgdir, e))
    if clash:
        raise DynamicImportRefused("skeinlab." + m + " is ambiguous: Python may load " + ", ".join(clash) +
                                   " in place of " + want)
    return "skeinlab/" + want


def _bound_names(tree):
    """(names a module binds at its top level by def, class or assignment, names bound by an import anywhere in it)."""
    defined, imported = set(), set()

    def target(t):
        if isinstance(t, ast.Name):
            defined.add(t.id)
        elif isinstance(t, (ast.Tuple, ast.List)):
            for e in t.elts:
                target(e)
        elif isinstance(t, ast.Starred):
            target(t.value)

    def block(body):
        for st in body:
            if isinstance(st, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                defined.add(st.name)
            elif isinstance(st, ast.Assign):
                for t in st.targets:
                    target(t)
            elif isinstance(st, (ast.AnnAssign, ast.AugAssign)):
                target(st.target)
            elif isinstance(st, (ast.For, ast.AsyncFor)):
                target(st.target)
                block(st.body + st.orelse)
            elif isinstance(st, (ast.If, ast.While)):
                block(st.body + st.orelse)
            elif isinstance(st, (ast.With, ast.AsyncWith)):
                for item in st.items:
                    if item.optional_vars is not None:
                        target(item.optional_vars)
                block(st.body)
            elif isinstance(st, ast.Try):
                block(st.body + st.orelse + st.finalbody)
                for h in st.handlers:
                    if h.name:
                        defined.add(h.name)
                    block(h.body)

    block(tree.body)
    for node in ast.walk(tree):
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            for a in node.names:
                imported.add(a.asname or a.name.split(".")[0])
    return defined, imported


def module_closure(root, starts):
    """Card S1, fail-closed since card S1-R1, origins and indirect reads since card S1-R2: the sorted relative paths of
    the files reachable from `starts` (paths relative to root) by static imports inside the package skeinlab, anywhere
    in a file (functions included). The package's __init__.py is always in the closure, since importing a module
    runs it.

    Followed: `from . import x`, `from .x import y`, `import skeinlab.x as y`, `from skeinlab import x` and
    `from skeinlab.x import y`. Allowed and not followed: the standard modules in STDLIB_ALLOWED, read only through the
    dotted names in ALLOWED_CHAINS and the members in ALLOWED_FROM. Refused (DynamicImportRefused), because a static
    walk cannot resolve them or Python might load another file than the one hashed:
    - origins (finding F1): an entry at the top of root that could stand in for a standard module or the package
      (check_root); a module name with more than one file Python could load for it, or none spelled exactly
      (_module_file);
    - imports: every other import (a top-level file such as run_all, any other module, a dotted standard name,
      `from ..`, `*`); a bare `import skeinlab` or an unaliased `import skeinlab.x`, whose attribute reads reach any
      loaded module; one name bound to two different imports anywhere in a file (finding I1: the walk keeps one map
      per file, so this is what makes the map exact);
    - module names (finding I1): a name bound to a module used other than to read an attribute (assigned, passed,
      put in a tuple, returned), or written through; for a standard module, a dotted name outside ALLOWED_CHAINS, or a
      VALUE_ONLY name used other than as the class argument of isinstance or issubclass; for a skeinlab module,
      reading (as `m.x` or `from .m import x`) a name m does not define at its top level by def, class or
      assignment, or binds by an import (a re-exported module such as `from .stagekit import inspect`, finding I1);
    - the names in REFUSED_NAMES and the attributes in REFUSED_ATTRS, anywhere; card S1-R13 (Codex Q's S1-R12
      finding): and the attributes in a reflective family (reflective), each in every spelling (a dotted read, write or
      deletion, a class pattern's keyword), and a class pattern with positional subpatterns (which reads the attributes
      the class's __match_args__ names, a value this walk does not see);
    - card S1-R6 (Codex Q's S1-R5 finding 2, alias): a name read from another module of the package (`from .m import
      x as y`, or `m.x` through a module name) that is in REFUSED_NAMES, whatever name it is bound to, or private to
      that module (one leading underscore, such as util._raw_bytes, which opens a file unrecorded). Card S1-R7 (Codex
      Q's S1-R6 scope note): this rule acts at the import, so it needs no scope analysis; this walker refuses no
      global or nonlocal statement and no class-body name (those refusals are the dispatcher's, skeinlab.dispatchwalk,
      which allows refused names in housekeeping and so judges each use by scope).
    WALKER_EXCEPTIONS lifts named entries for one file. Card S1-R3: the bytes walked are the bytes the process runs
    (a package file is read once, by skeinlab.source_bytes, and the package's loader compiles those same bytes; finding
    R2-F1); a start is checked as an imported module is (nit R2-N1); `from . import x` reads x from __init__.py when no
    module file x exists. What this does not see, and what binds it instead: data files a stage reads (`open` is
    refused outside this file, so they pass through read_bytes, and run_all records and rechecks their SHA-256 as the
    stage's inputs; Codex F's open-data case) and objects a caller hands a stage (the dispatcher hands Track B stages
    only stagekit objects, and the probes hand checked functions only values of standard sorts, stagekit.probe_call;
    the argument-method case). The interpreter itself, its standard library and the module search path are the
    environment: run_all checks at run time that every module it loaded came from where this walk expects, by the
    package's loader (loaded_origins_refusal)."""
    check_root(root)
    pkgdir = os.path.join(root, "skeinlab")
    listing = set(os.listdir(pkgdir))
    trees, bound = {}, {}

    def tree_of(rel):
        if rel not in trees:        # card S1-R3: a package file's bytes come from the snapshot
            trees[rel] = ast.parse(source_bytes(os.path.join(root, *rel.split("/"))), filename=rel)
        return trees[rel]

    def member(target, name, rel):
        if target not in bound:
            bound[target] = _bound_names(tree_of(target))
        defined, imported = bound[target]
        if name in imported or name not in defined:
            raise DynamicImportRefused(rel + " reads " + name + " from " + target + ", which " +
                                       ("binds it by an import" if name in imported else "does not define it") +
                                       "; only names a module defines are followed")
        # card S1-R6 (Codex Q's S1-R5 finding 2, alias): a refused name read from another module is refused whatever
        # name it is bound to (`from .util import peek_exists as pe`, or `u.peek_exists` through a module name), and so
        # is a name private to that module (one underscore: `_raw_bytes` opens a file unrecorded)
        here = WALKER_EXCEPTIONS.get(rel, frozenset())
        if name in REFUSED_NAMES and name not in here:
            raise DynamicImportRefused(rel + " reads the refused name " + name + " from " + target)
        if name.startswith("_") and not name.startswith("__") and name not in here:
            raise DynamicImportRefused(rel + " reads " + name + " from " + target + ", a name private to it")

    init = _module_file(pkgdir, listing, "__init__", "the package")
    for rel in starts:          # card S1-R3 (nit R2-N1): a start is checked like an imported module
        if rel.split("/")[0] != "skeinlab" or rel.count("/") != 1 or not rel.endswith(".py"):
            raise DynamicImportRefused("the start " + rel + " is not a module file of the package")
        _module_file(pkgdir, listing, rel[len("skeinlab/"):-len(".py")], "the start " + rel)

    def from_package(name, rel):
        """`from . import name` or `from skeinlab import name`: Python takes the package's attribute when __init__
        defines name, else the module skeinlab.name (card S1-R3: __init__ defines source_bytes and source_lines)."""
        if name + ".py" in listing:
            if name in _bound_names(tree_of(init))[0]:
                raise DynamicImportRefused(rel + " imports " + name + ", both a module file and a name __init__ defines")
            return _module_file(pkgdir, listing, name, rel), ("module",)
        member(init, name, rel)
        return init, ("member", init, name)

    seen, todo = set(), sorted(starts) + [init]
    while todo:
        rel = todo.pop()
        if rel in seen:
            continue
        seen.add(rel)
        allowed = WALKER_EXCEPTIONS.get(rel, frozenset())
        tree = tree_of(rel)
        binds, follow = {}, []

        def bind(name, what):
            if binds.setdefault(name, what) != what:
                raise DynamicImportRefused(rel + " binds the name " + name + " to two different imports")

        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for a in node.names:
                    top = a.name.split(".")
                    if top[0] == "skeinlab":
                        if len(top) != 2 or a.asname is None:
                            raise DynamicImportRefused(rel + " imports " + a.name + " without an alias; reads through "
                                                       "the name skeinlab reach any loaded module")
                        follow.append(_module_file(pkgdir, listing, top[1], rel))
                        bind(a.asname, ("module", follow[-1]))
                    elif a.name in STDLIB_ALLOWED or "import " + a.name in allowed:
                        bind(a.asname or a.name, ("standard", a.name))
                    else:
                        raise DynamicImportRefused(rel + " imports " + a.name + ", which is neither a skeinlab module "
                                                   "nor an allowed standard module")
            elif isinstance(node, ast.ImportFrom):
                mod = node.module or ""
                if any(a.name == "*" for a in node.names):
                    raise DynamicImportRefused(rel + " imports * from " + ("." * node.level) + mod)
                if node.level > 1:
                    raise DynamicImportRefused(rel + " imports from outside the package")
                if (node.level == 1 and not mod) or (node.level == 0 and mod == "skeinlab"):
                    for a in node.names:
                        target, what = from_package(a.name, rel)
                        follow.append(target)
                        bind(a.asname or a.name, what if what[0] == "member" else ("module", target))
                elif node.level == 1 or mod.startswith("skeinlab."):
                    target = _module_file(pkgdir, listing, mod if node.level == 1 else mod[len("skeinlab."):], rel)
                    follow.append(target)
                    for a in node.names:
                        member(target, a.name, rel)
                        bind(a.asname or a.name, ("member", target, a.name))
                elif node.level == 0 and mod in STDLIB_ALLOWED:
                    for a in node.names:
                        if a.name not in ALLOWED_FROM.get(mod, ()):
                            raise DynamicImportRefused(rel + " imports " + a.name + " from " + mod + ", which is not "
                                                       "in util.ALLOWED_FROM")
                        bind(a.asname or a.name, ("member", mod, a.name))
                else:
                    raise DynamicImportRefused(rel + " imports from " + (mod or ".") + ", which is neither a skeinlab "
                                               "module nor an allowed standard module")
        modules = {k: v for k, v in binds.items() if v[0] in ("module", "standard")}
        up = {}
        for node in ast.walk(tree):
            for child in ast.iter_child_nodes(node):
                up[child] = node
        for node in ast.walk(tree):
            if isinstance(node, ast.Name):
                if node.id in REFUSED_NAMES and node.id not in allowed:
                    raise DynamicImportRefused(rel + " uses the name " + node.id)
                if node.id not in modules:
                    continue
                top = up.get(node)
                if not (isinstance(top, ast.Attribute) and top.value is node):
                    raise DynamicImportRefused(rel + " uses the module name " + node.id + " other than to read an "
                                               "attribute (line " + str(node.lineno) + ")")
                chain = [top.attr]
                while isinstance(up.get(top), ast.Attribute) and up[top].value is top:
                    top = up[top]
                    chain.append(top.attr)
                if not isinstance(top.ctx, ast.Load):
                    raise DynamicImportRefused(rel + " writes through the module name " + node.id + " (line " +
                                               str(node.lineno) + ")")
                kind, target = modules[node.id][0], modules[node.id][1]
                if kind == "module":
                    member(target, chain[0], rel)
                    continue
                dotted = target + "." + ".".join(chain)
                if dotted not in ALLOWED_CHAINS and dotted not in allowed:
                    raise DynamicImportRefused(rel + " reads " + dotted + ", which is not in util.ALLOWED_CHAINS")
                if dotted in VALUE_ONLY:        # only as the class argument of isinstance or issubclass
                    held, holder = top, up.get(top)
                    if isinstance(holder, ast.Tuple):
                        held, holder = holder, up.get(holder)
                    if not (isinstance(holder, ast.Call) and isinstance(holder.func, ast.Name)
                            and holder.func.id in ("isinstance", "issubclass") and held in holder.args[1:]):
                        raise DynamicImportRefused(rel + " uses " + dotted + " other than as a class to test against "
                                                   "(line " + str(node.lineno) + ")")
            elif isinstance(node, ast.Attribute) and (node.attr in REFUSED_ATTRS or reflective(node.attr)) \
                    and node.attr not in allowed:
                raise DynamicImportRefused(rel + " reads the attribute " + node.attr)
            elif isinstance(node, ast.MatchClass):      # card S1-R13 (Codex Q's S1-R12 finding): a class pattern
                if node.patterns:
                    raise DynamicImportRefused(rel + " has a class pattern with positional subpatterns (line " +
                                               str(node.lineno) + "), which read the attributes the class's "
                                               "__match_args__ names, a value this walk does not see")
                for name in node.kwd_attrs:
                    if (name in REFUSED_ATTRS or reflective(name)) and name not in allowed:
                        raise DynamicImportRefused(rel + " reads the attribute " + name + " by a class pattern's "
                                                   "keyword (line " + str(node.lineno) + ")")
        todo.extend(follow)
    return sorted(seen)


def package_names(root, dotted):
    """Card S1-R6 (Codex Q's S1-R5 finding 2, alias), for the dispatcher's walker (skeinlab.dispatchwalk): if `dotted`
    names a module file of the package (skeinlab for its __init__.py, skeinlab.m for skeinlab/m.py, the one file
    _module_file allows), (the names it binds at its top level by def, class or assignment, the names it binds by an
    import), from the bytes the process runs (source_bytes); None if it names no such file."""
    parts = dotted.split(".")
    if parts[0] != "skeinlab" or len(parts) > 2:
        return None
    pkgdir = os.path.join(root, "skeinlab")
    try:
        rel = _module_file(pkgdir, set(os.listdir(pkgdir)), parts[1] if len(parts) == 2 else "__init__", "run_all.py")
    except DynamicImportRefused:
        return None
    return _bound_names(ast.parse(source_bytes(os.path.join(root, *rel.split("/"))), filename=rel))


def stage_code_version(root, starts):
    """Card S1: a Track B stage's code version, SHA-256 over the files of module_closure(root, starts), hashed as
    code_version hashes (relative path, then bytes with CRLF read as LF). An edit outside the closure, for
    example to run_all.py or report.py, leaves it unchanged."""
    return _files_digest(root, [os.path.join(root, *rel.split("/")) for rel in module_closure(root, starts)])


def _files_digest(root, files):
    """Card S1-R3 (finding R2-F1): a package file's bytes come from the snapshot (skeinlab.source_bytes), so the
    bytes hashed are the bytes the process ran; any other file (run_all.py, a test's toy tree) is read now."""
    h = hashlib.sha256()
    for path in files:
        rel = os.path.relpath(path, root).replace("\\", "/")
        h.update(rel.encode("utf-8") + b"\0")
        h.update(source_bytes(path).replace(b"\r\n", b"\n"))
        h.update(b"\0")
    return h.hexdigest()
