"""Shared stage machinery (card S1): the code every stage writes its claims with, moved verbatim out of run_all.py
so that a Track B stage's code version (util.stage_code_version) covers the code that writes its claims and not
the dispatcher. run_all.py re-exports every name defined here; run_all.Ctx adds Track A's parameter index.

Words, in mathematical terms: a stage is one step of the pipeline that appends claims to the store; a claim's
code version is a SHA-256 naming the source files that produced it.
"""
import ast
import dis
import gzip
import inspect
import os
import sys
import sysconfig
import time
import types
from fractions import Fraction

from . import snapshot_files
from .claims import is_sha256, make_claim
from .util import reflective                       # card S1-R13
from .util import (ABSENT, PRESENT, REFUSED_ATTRS, REFUSED_NAMES, canonical_json, exists, file_sha256, import_reads,
                   loads_strict, opens_mark, read_bytes, read_mark, reads_since, sha256_hex, sha256_of_obj,
                   write_bytes, write_text)
from .util import gate_exists, gate_mark, gate_read_bytes, gate_reads_since      # card S1-R6: the gate reader's log
from .util import folder_digest                                                 # card D8-2: the standard library

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MISSING_FILE_SHA256 = "0" * 64     # recorded as the bound SHA-256 of a proof file that does not exist
# Card S1-R4 (Claude A's decision on findings R3-F1 to R3-F3): besides its own bound objects, a proof binds the code
# version of the stage that writes it and the files read so far (gate_bound), and reads yes only while both match what
# its review read; source_digest stays as a finer, advisory binding that a review also reads.
CODE_KEY, INPUTS_KEY = "code_version", "inputs"
# What a review read of those two lives in a data file, not in code: a code version cannot name itself, so a review's
# code version written into a file of the closure would change the version it names. The file is read by the gate
# reader (gate_index, gate_entry; card S1-R6: through util.gate_read_bytes and util.gate_exists, recorded apart), so it
# is an input of the stage (checked again on reuse), but it is left out of INPUTS_KEY for the same reason, as are the
# review files it names. Its form: {"reviews": {review file: SHA-256}, "proofs": {proof id:
# {CODE_KEY: SHA-256, INPUTS_KEY: SHA-256, "review": review file}}}, review files being paths relative to ROOT; an entry
# counts only while its review file holds those bytes (gate_entry, Claude A). A proof id is the stage's name, a colon
# and the proof's name (B1:L3a, A6:lemma:factorisation:mis).
GATE_FILE = "reviews/gate.json"
# Card S1-R5: the folder of review records. GATE_FILE lies in it, and every review file it names must. Card S1-R6
# (Codex Q's S1-R5 finding 2, review_data): a read is a read of the gate (kept in a proof's read record as "gate", never
# part of INPUTS_KEY, since a record cannot name itself) when the gate reader makes it, wherever the file lies; any
# other read, of a file in this folder too, is data, an input bound by INPUTS_KEY.
REVIEWS_DIR = "reviews/"
DIAGNOSTIC_CHARS = 200          # card S1-R5: a damaged gate file is quoted by at most this many characters


class StageRefused(RuntimeError):
    pass


def seconds(t0):
    ms = (time.perf_counter_ns() - t0) // 1000000
    return str(ms // 1000) + "." + str(ms % 1000 // 100) + "s"


def write_json(out, rel, obj):
    """Write obj as canonical JSON to out/rel (gzip when rel ends in .gz) and return the SHA-256 that names the file
    (util.content_sha256; card D8-2: of the decompressed bytes of a .gz)."""
    path = os.path.join(out, *rel.split("/"))
    if rel.endswith(".gz"):
        write_bytes(path, gzip.compress((canonical_json(obj) + "\n").encode("utf-8"), compresslevel=9, mtime=0))
    else:
        write_text(path, canonical_json(obj) + "\n")
    return file_sha256(path)


class Ctx:
    """What every stage needs: configuration, output folder, the store and the look log."""

    def __init__(self, config, out, store, log_path, version, command, t_start):
        self.config, self.out, self.store, self.log_path = config, out, store, log_path
        self.version, self.command, self.t_start = version, command, t_start
        self.failures = []
        self.read_mark = read_mark()        # card S1-R4: where this stage's reads begin; the dispatcher resets it
        # card S1-R5 (Codex Q's S1-R4 finding 3): the reads the process made before any stage began (the dispatcher's
        # import and its main before the first stage; in a stage's own interpreter, everything before the stage),
        # which every stage depends on; and where this stage's log of files opened other than through util begins
        self.startup_reads = []
        self.opens_mark = opens_mark()
        self.gate_mark = gate_mark()        # card S1-R6: where this stage's reads by the gate reader begin

    def evidence(self, inputs, outputs, checker, result, **extra):
        ev = {"code_version": self.version, "command": self.command, "inputs": inputs, "outputs": outputs,
              "checker": checker, "checker_result": result}
        ev.update(extra)
        return ev

    def add(self, formal, text, scope, kind, ev, gives, rests_on=(), assumptions=()):
        """Card D8-2 (outside review, M7): gives is stated by every caller, never a default."""
        return self.store.append(make_claim(formal, text, scope, kind, ev, gives=gives, rests_on=rests_on,
                                            assumptions=assumptions))


def _code_names(code):
    names = set(code.co_names)
    for c in code.co_consts:
        if isinstance(c, types.CodeType):
            names |= _code_names(c)
    return names


def _attribute_names(code):
    """Card S1-R13 (Codex Q's S1-R12 finding): the attribute names `code` (and the code nested in it) reads, writes or
    deletes: the names of its attribute instructions and the keywords of its class patterns (MATCH_CLASS, whose
    keywords are the tuple constant loaded just before it, not among co_names). A class pattern with positional
    subpatterns, or one whose keywords are not laid out so, gives "__match_args__": it reads the attributes the
    class's __match_args__ names, a value."""
    names, prev = set(), None
    for ins in dis.get_instructions(code):
        if ins.opname in ("LOAD_ATTR", "STORE_ATTR", "DELETE_ATTR", "LOAD_SUPER_ATTR", "INSTRUMENTED_LOAD_SUPER_ATTR"):
            names.add(ins.argval)
        elif ins.opname == "MATCH_CLASS":
            if ins.arg or prev is None or prev.opname != "LOAD_CONST" or not isinstance(prev.argval, tuple):
                names.add("__match_args__")
            else:
                names.update(str(a) for a in prev.argval)
        prev = ins
    for c in code.co_consts:
        if isinstance(c, types.CodeType):
            names |= _attribute_names(c)
    return names


def source_digest(roots):
    """SHA-256 of the exact source of the functions `roots` and of everything they use (card A6-R3): starting from the
    roots, every global name a function's code (or a nested function's) reads is followed. A function or class from
    outside the standard library contributes its source text (inspect.getsource) and its default arguments; a
    namedtuple made by collections.namedtuple its fields; any other module-level value its repr; a function, class or
    builtin from the standard library its module and name. Returns (digest, sorted part names).

    Fail-closed since card S1-R1 (finding A6R3-N1; the refusal list is util's, shared with util.module_closure), and
    since card S1-R2 (finding I2). StageRefused:
    - on a followed code object whose names include one of util.REFUSED_NAMES or util.REFUSED_ATTRS (globals(),
      getattr, vars, eval, exec, __import__, __self__, ...: lookups by name that cannot be followed);
    - on a function with keyword-only defaults, a closure or `__wrapped__` (decorators, and helpers held where names
      are not read); with attributes of its own (set by a decorator or an assignment); with a default whose repr is
      not a value (a class, function, module or object: card S1-R2); with no source file (made at run time, so its
      body cannot be checked: card S1-R2);
    - on a followed def or class whose source contains an import statement or a decorator (card S1-R2: a local
      import binds a name the global walk never sees);
    - on a class with source that has a staticmethod, classmethod or property of its own (namedtuple subclasses
      included, card S1-R2), or a base outside the standard library that cannot be followed; a class without source
      that is not a plain namedtuple;
    - on a value whose repr names a class, function, module or method; a builtin that is not a module's function
      (a bound method such as {}.get, whose object is not bound); a module read by name.
    Followed since card S1-R2: a class's bases and the class of a module-level value (outside the standard library),
    and a class's own attribute values (by repr). A builtin read under another name than its own (`from operator
    import sub as op`) is recorded by its module and real name.
    Card S1-R3 (finding R2-F1): the source text of an object whose module the package's loader ran is read from the
    process's snapshot (the loader's source_lines), the bytes the module was compiled from, never from the file as it
    may be now; the text of other code (a test module's function) is read from its file now.

    Card S1-R3 (finding R2-F3): the digest binds each name to the body it denotes, not only the set of bodies. A
    global name n read by code in module M that denotes a function or class t is recorded as "name:M.n" -> t's part
    name, unless the part names already fix t: n is t's own name and t lies in M (its part is "M.n"), or n is t's own
    name and no other followed object has that name. An attribute or base of a class that is a function or class is
    recorded under its label. Refused: two different objects with one part name (two lambdas in one module, a name
    defined twice); one builtin name denoting two different builtins; a function, class or builtin whose module bears
    a standard module name but did not come from the interpreter's own library (standard_module). A class's methods'
    default values are recorded with the class's text when it has any. The same for values (the same pattern, found
    by S1-R3's author): a value's repr need not show its class, so for every value read (a module-level value, a class
    attribute, a function's or method's defaults) the classes of it and of the values inside it that could supply
    methods (_supplying_classes) are followed and recorded under "classes:" + the value's label.

    Not followed, and stated rather than refused (V8): a method reached only through an object the code is handed (an
    argument) is not bound by this digest. Card S1-R3: a proof claim's probe calls its roots only through probe_call,
    which refuses an argument of any sort that could supply such a method.
    Data files the code opens pass through util.read_bytes (card S1-R3); `open` itself is refused here.
    Card S1-R13 (Codex Q's S1-R12 finding): also refused, on a followed code object, an attribute in a reflective family
    (util.reflective) and a refused attribute named by a class pattern's keyword (_attribute_names)."""
    parts, todo, owners, qualnames, deferred = {}, list(roots), {}, {}, []

    def bind_classes(label, value):
        """Card S1-R3: follow the class of value, and of every value inside it, that could supply methods its repr
        does not show (_supplying_classes), and record which classes those are under "classes:" + label."""
        targets = []
        for cls in _supplying_classes(value):
            if _claims_standard(cls.__module__):
                if not standard_module(inspect.getmodule(cls)):
                    raise StageRefused(label + " holds a value of class " + str(cls.__module__) + "." +
                                       cls.__qualname__ + ", which bears a standard module name but did not come "
                                       "from the interpreter's library")
                continue                        # the interpreter's own class: its methods are the library's
            todo.append(cls)
            targets.append(str(cls.__module__) + "." + cls.__qualname__)
        if targets:
            parts["classes:" + label] = " ".join(sorted(targets))

    while todo:
        obj = todo.pop()
        key = str(obj.__module__) + "." + obj.__qualname__
        if key in owners:
            if owners[key] is not obj:
                raise StageRefused("two followed objects are both named " + key + " (two lambdas in one module, or a "
                                   "name defined twice), so which body a name denotes would not be bound")
            continue
        owners[key] = obj
        qualnames.setdefault(obj.__qualname__, set()).add(key)
        reads = []                      # (label, value, module) read by this object, followed below
        generated = False               # card S1-R13: a plain namedtuple's methods, which the interpreter's library made
        if isinstance(obj, type):
            fields = getattr(obj, "_fields", None)
            members = vars(obj)
            try:
                text = _source_text(obj)
            except (OSError, TypeError):
                if fields is None or obj.__bases__ != (tuple,):
                    raise StageRefused("no source for class " + key + " (only a plain namedtuple may have none)")
                parts[key] = "namedtuple " + obj.__name__ + " " + repr(fields)
                generated = True
            else:
                _check_block(key, text)
                slots = members.get("__slots__", ())
                slots = (slots,) if isinstance(slots, str) else tuple(slots)
                defaults = []
                for name, v in sorted(members.items()):
                    if name in _CLASS_BOOKKEEPING or (isinstance(v, types.MemberDescriptorType) and name in slots):
                        continue
                    if isinstance(v, (staticmethod, classmethod, property)):
                        raise StageRefused(key + " has a staticmethod, classmethod or property, which is not followed")
                    if isinstance(v, types.FunctionType):
                        _check_function(key + "." + name, v)
                        if v.__defaults__:
                            defaults.append(name + " " + repr(v.__defaults__))
                            bind_classes("defaults:" + key + "." + name, v.__defaults__)
                    else:
                        reads.append(("attribute:" + key + "." + name, v, None))
                parts[key] = text + ("\ndefaults " + "; ".join(defaults) if defaults else "")
                reads.extend(("base:" + key + ":" + str(i), b, None) for i, b in enumerate(obj.__bases__)
                             if b is not object)
            codes = [v.__code__ for name, v in members.items()
                     if isinstance(v, types.FunctionType) and name not in _CLASS_BOOKKEEPING]
            glob = vars(inspect.getmodule(obj))
        else:
            _check_function(key, obj)
            try:
                text = _source_text(obj)
            except (OSError, TypeError):
                raise StageRefused(key + " has no source file (made at run time), so its body cannot be checked")
            if obj.__name__ != "<lambda>":          # a lambda's body is one expression: no import, no decorator
                _check_block(key, text)
            parts[key] = text + "\ndefaults " + repr(obj.__defaults__)
            if obj.__defaults__:
                bind_classes("defaults:" + key, obj.__defaults__)
            codes, glob = [obj.__code__], obj.__globals__
        mod = str(obj.__module__)
        names = set().union(*[_code_names(c) for c in codes])
        bad = names & (REFUSED_NAMES | REFUSED_ATTRS)
        # card S1-R13: and every attribute in a refused family, whatever its spelling (a class pattern's keywords are
        # not among co_names)
        if not generated:
            bad = bad | {a for c in codes for a in _attribute_names(c) if a in REFUSED_ATTRS or reflective(a)}
        bad = sorted(bad)
        if bad:
            raise StageRefused(key + " looks up " + ", ".join(bad) + ", which cannot be followed")
        reads.extend((name, glob[name], mod) for name in sorted(names) if name in glob)
        for name, v, mod in reads:
            if isinstance(v, (types.FunctionType, type)):
                if _claims_standard(v.__module__):
                    if not standard_module(inspect.getmodule(v)):
                        raise StageRefused(key + " reads " + name + ", whose module bears the standard name " +
                                           str(v.__module__) + " but did not come from the interpreter's library")
                    target = "outside:" + str(v.__module__) + "." + v.__qualname__
                    parts[target] = "outside skeinlab"
                    qualnames.setdefault(v.__qualname__, set()).add(target)
                else:
                    target = str(v.__module__) + "." + v.__qualname__
                    todo.append(v)
                if mod is None:                         # an attribute or a base: the label names the reader
                    parts[name] = target
                elif name != v.__qualname__:            # another name than its own (an alias)
                    parts["name:" + mod + "." + name] = target
                elif str(v.__module__) != mod:          # its own name, from another module: recorded if not unique
                    deferred.append((mod, name, target))
            elif isinstance(v, types.ModuleType):
                raise StageRefused(key + " reads module " + name + "; its attributes cannot be followed")
            elif isinstance(v, types.BuiltinFunctionType):
                home = v.__self__
                if not isinstance(home, types.ModuleType) or not standard_module(home):
                    raise StageRefused(key + " reads " + name + ", a builtin bound to " + repr(type(home)) +
                                       ", which is not a module of the interpreter's library")
                # the form recorded since card A6-R3, kept for operator's functions read under their own names so
                # the reviewed digests stay valid; any other builtin is recorded by its module and real name
                same = name == v.__name__ and home.__name__ == "_operator"
                text = "builtin" if same else "builtin " + home.__name__ + "." + v.__name__
                if parts.get("outside:" + name, text) != text:
                    raise StageRefused("the name " + name + " denotes two different builtins in the followed code")
                parts["outside:" + name] = text
            else:
                text = repr(v)
                if _not_value(text):
                    raise StageRefused(key + " reads " + name + ", whose repr is not a value: " + text)
                label = name if mod is None else "value:" + mod + "." + name
                parts[label] = text
                cls = type(v)
                if not _claims_standard(cls.__module__):
                    todo.append(cls)
                elif not standard_module(inspect.getmodule(cls)):
                    raise StageRefused(key + " reads " + name + ", a value whose class bears the standard module name " +
                                       str(cls.__module__) + " but did not come from the interpreter's library")
                bind_classes(label, v)
    for mod, name, target in deferred:
        if len(qualnames[name]) > 1:
            parts["name:" + mod + "." + name] = target
    return sha256_of_obj(parts), sorted(parts)


def _claims_standard(modname):
    return str(modname).split(".")[0] in sys.stdlib_module_names


def _supplying_classes(value):
    """Card S1-R3: the classes of value and of the values inside it (the elements of a tuple, list, set or frozenset,
    a dict's keys and values; subclasses included) that are neither in PROBE_SORTS nor plain namedtuples: each could
    supply a method of its own, and a repr need not show which class a value has."""
    found, todo, seen = set(), [value], set()
    while todo:
        x = todo.pop()
        cls = type(x)
        if cls not in PROBE_SORTS and not _plain_namedtuple(cls):
            found.add(cls)
        if isinstance(x, (tuple, list, set, frozenset, dict)):
            if id(x) in seen:
                continue
            seen.add(id(x))
            todo.extend(list(x.items()) if isinstance(x, dict) else list(x))
    return found


def _norm(path):
    return os.path.normcase(os.path.realpath(path))


def standard_module(mod):
    """Card S1-R3 (finding R2-I1): True if the module object `mod` belongs to the interpreter's own standard library:
    its name is a standard module name (sys.stdlib_module_names), and it is built in or frozen, or was loaded from a
    file under the library folders sysconfig names (stdlib, platstdlib, and the DLLs folder beside the interpreter on
    Windows) and not under the folders where installed packages go (purelib, platlib), which on Windows lie inside
    the library folder."""
    if not isinstance(mod, types.ModuleType) or not _claims_standard(vars(mod).get("__name__", "")):
        return False
    origin = getattr(vars(mod).get("__spec__"), "origin", None)
    if origin in ("built-in", "frozen"):
        return True
    if not isinstance(origin, str):
        return False
    paths = sysconfig.get_paths()
    where = _norm(origin)
    library = (paths["stdlib"], paths["platstdlib"], os.path.join(sys.base_prefix, "DLLs"))
    installed = (paths["purelib"], paths["platlib"])
    return (any(where.startswith(_norm(d) + os.sep) for d in library)
            and not any(where.startswith(_norm(d) + os.sep) for d in installed))


def _source_text(obj):
    """The source text of a function or class, as inspect.getsource gives it, from the lines its module was compiled
    from (card S1-R3, finding R2-F1): for a module the package's loader ran, its snapshot; for other code, the file
    as it is now (inspect.getsource). The first line is the one inspect.findsource uses (a function's code object's first line, a
    class's __firstlineno__), and the block is cut by inspect.getblock, as inspect.getsource cuts it."""
    mod = inspect.getmodule(obj)
    loader = getattr(vars(mod).get("__spec__") if mod is not None else None, "loader", None)
    lines = None
    if getattr(loader, "skeinlab_snapshot_folder", None) is not None:       # run by the package's own loader
        lines = loader.source_lines(inspect.getfile(obj))
    if lines is None:
        return inspect.getsource(obj)
    first = vars(obj).get("__firstlineno__") if isinstance(obj, type) else obj.__code__.co_firstlineno
    if first is None or first - 1 >= len(lines):
        raise OSError("source code not available")
    return "".join(inspect.getblock(lines[first - 1:]))


# Card S1-R3 (V8, Codex F's argument-method case): the sorts a probe may hand a checked function, each with operations
# the interpreter or its standard library defines, so no method the probe reaches is project code the source binding
# does not cover; containers are checked element by element (keys and values of a dict). A plain namedtuple (made by
# collections.namedtuple, no class statement) is allowed too: its methods are the standard library's.
PROBE_SORTS = frozenset({type(None), bool, int, str, bytes, Fraction, tuple, list, dict, set, frozenset})


def _plain_namedtuple(cls):
    return (cls.__bases__ == (tuple,) and isinstance(vars(cls).get("_fields"), tuple)
            and vars(cls).get("__firstlineno__") is None)


def probe_call(f, *args):
    """Call f(*args) for a probe (card S1-R3): StageRefused, before the call, if any argument, or any value inside one,
    is of a sort outside PROBE_SORTS other than a plain namedtuple, since such a value could supply a method of its own
    that neither the source binding nor the finite probe binds."""
    todo, seen = list(args), set()
    while todo:
        x = todo.pop()
        cls = type(x)
        if cls not in PROBE_SORTS and not _plain_namedtuple(cls):
            raise StageRefused("a probe of " + str(f.__module__) + "." + f.__qualname__ + " hands it a value of sort " +
                               str(cls.__module__) + "." + cls.__qualname__ + ", which could supply methods of its own")
        if cls in (tuple, list, set, frozenset, dict) or _plain_namedtuple(cls):
            if id(x) in seen:
                continue
            seen.add(id(x))
            todo.extend(list(x.items()) if cls is dict else list(x))
    return f(*args)


# Card S1-R2 (finding I2): a class's own members that are bookkeeping, not behaviour: the class statement's text,
# already bound, fixes them.
_CLASS_BOOKKEEPING = frozenset({"__module__", "__qualname__", "__doc__", "__dict__", "__weakref__", "__firstlineno__",
                                "__static_attributes__", "__slots__", "__annotations__", "__annotate__",
                                "__annotate_func__", "__annotations_cache__", "__orig_bases__", "__type_params__",
                                "__parameters__"})


def _not_value(text):
    return " at 0x" in text or any(s in text for s in ("<class ", "<function ", "<module ", "<built-in ", "<bound ",
                                                       "<method "))


def _check_function(key, obj):
    """Card S1-R1 (V5, V6a, V6b) and card S1-R2 (finding I2): what name-following cannot bind in a function object."""
    if obj.__kwdefaults__ or getattr(obj, "__wrapped__", None) is not None or obj.__closure__:
        raise StageRefused(key + " has keyword-only defaults, a closure or __wrapped__, which are not followed")
    if obj.__dict__:
        raise StageRefused(key + " carries the attributes " + ", ".join(sorted(obj.__dict__)) + " (set by a "
                           "decorator or an assignment), which are not followed")
    if _not_value(repr(obj.__defaults__)):
        raise StageRefused(key + " has a default that is not a value: " + repr(obj.__defaults__))


def _check_block(key, text):
    """Card S1-R2 (finding I2): a followed def or class block (as inspect.getsource gives it, indented when nested)
    holds no import statement and no decorator."""
    try:
        tree = ast.parse("if 1:\n" + text) if text[:1] in " \t" else ast.parse(text)
    except SyntaxError:
        raise StageRefused("the source of " + key + " does not parse on its own")
    for node in ast.walk(tree):
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            raise StageRefused(key + " imports inside its body, which is not followed")
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and node.decorator_list:
            raise StageRefused(key + " has a decorator, which is not followed")


def stage_reads(ctx):
    """Card S1-R4 (finding R3-F4): the reads a stage depends on so far: every read this process made at import time,
    card S1-R5: then the reads made before any stage began (ctx.startup_reads), then the reads since the stage began
    (ctx.read_mark)."""
    return import_reads() + list(ctx.startup_reads) + reads_since(ctx.read_mark)


def stage_gate_reads(ctx):
    """Card S1-R6 (Codex Q's S1-R5 finding 2): the reads the gate reader made for this stage so far (gate_index,
    gate_entry: reviews/gate.json and the review files it names), kept apart from the stage's data reads by who made
    them. They are inputs of the stage, checked on reuse, but no proof key binds them (a review cannot name itself)."""
    return gate_reads_since(ctx.gate_mark)


def all_stage_reads(ctx):
    """Card S1-R6: every read of the stage, data and gate, as its manifest entry records them (its inputs)."""
    return stage_reads(ctx) + stage_gate_reads(ctx)


def foreign_opens(out, paths):
    """Card S1-R5 (Codex Q's S1-R4 finding 3): those of `paths` (repository files opened other than through util,
    util.opens_since) that lie outside the output folder `out` and are not code this process kept (the package files
    it ran and the dispatcher, skeinlab.snapshot_files), in order, each once. A stage that opened one read a file
    that is not among its inputs, so run_all and the stage interpreter refuse it."""
    inside = os.path.normcase(os.path.abspath(out)) + os.sep
    # Python's bytecode cache looks for files under sys.pycache_prefix, which run_all sets inside a regular file (so
    # nothing can exist there, and the look always fails); those looks are not reads
    prefix = sys.pycache_prefix
    cache = os.path.normcase(os.path.abspath(prefix)) + os.sep if prefix else None
    kept = set(snapshot_files())
    seen = []
    for p in paths:
        if not p.startswith(inside) and p not in kept and p not in seen and not (cache and p.startswith(cache)):
            seen.append(p)
    return seen


def inputs_map(out, reads):
    """Cards S1-R3 and S1-R4: {path relative to ROOT: mark} of the files outside the output folder `out` among `reads`
    (pairs of an absolute path and a mark: the SHA-256 of the bytes read, util.ABSENT or util.PRESENT). A file read and
    also found present is recorded by its SHA-256. StageRefused if a file gave two different SHA-256, or was found both
    absent and present (it changed while the stage ran), or lies outside the repository."""
    inside = os.path.normcase(os.path.abspath(out)) + os.sep
    repo = os.path.normcase(os.path.abspath(ROOT)) + os.sep
    marks = {}
    for path, mark in reads:
        where = os.path.normcase(os.path.abspath(path))
        if where.startswith(inside):
            continue
        if not where.startswith(repo):
            raise StageRefused("a stage read " + path + ", outside the repository, so it cannot be checked on reuse")
        marks.setdefault(os.path.relpath(path, ROOT).replace("\\", "/"), set()).add(mark)
    inputs = {}
    for rel, seen in sorted(marks.items()):
        shas = seen - {ABSENT, PRESENT}
        if len(shas) > 1 or (ABSENT in seen and len(seen) > 1):
            raise StageRefused(rel + " changed while a stage was reading it")
        inputs[rel] = min(shas) if shas else min(seen)
    return inputs


def gate_bound(ctx, bound):
    """Card S1-R4: a proof's bound objects with the two it is gated on added: CODE_KEY, the code version of the stage
    writing it (ctx.version), and INPUTS_KEY, the SHA-256 of the files the stage read so far (stage_reads, as
    inputs_map records them). Card S1-R6 (Codex Q's S1-R5 finding 2, review_data): every data read is bound, a file
    under REVIEWS_DIR included; only the gate reader's own reads (stage_gate_reads: reviews/gate.json and the review
    files it names), which record the review and cannot name themselves, are left out, told apart by who made them
    rather than by where the file lies. The gate file is observed first (card S1-R5), so a proof's record always
    shows it. A review that binds these reads the stage's whole code and data, so any edit to either makes the proof
    read unknown until it is reviewed again, whether or not source_digest sees the edit."""
    if CODE_KEY in bound or INPUTS_KEY in bound:
        raise StageRefused("a proof's own bound objects may not be named " + CODE_KEY + " or " + INPUTS_KEY)
    if not is_sha256(ctx.version):
        raise StageRefused("a proof is written by a stage without a code version (" + repr(ctx.version) + ")")
    gate_index()            # card S1-R5: the gate file is observed (absent, or its bytes) before the key is taken
    out = dict(bound)
    out[CODE_KEY] = ctx.version
    out[INPUTS_KEY] = sha256_of_obj(inputs_map(ctx.out, stage_reads(ctx)))
    return out


def _relative_in_root(rel):
    return (isinstance(rel, str) and rel and not rel.startswith("/") and "\\" not in rel and ":" not in rel
            and ".." not in rel.split("/"))


def _bounded(text):
    return text if len(text) <= DIAGNOSTIC_CHARS else text[:DIAGNOSTIC_CHARS] + "..."


def gate_index():
    """Card S1-R4, made total by card S1-R5 (Codex Q's S1-R4 finding 5): (data, problem). data is the contents of
    GATE_FILE, {"reviews": {review file: SHA-256}, "proofs": {proof id: {CODE_KEY: SHA-256, INPUTS_KEY: SHA-256,
    "review": review file}}}, review files being paths inside REVIEWS_DIR; empty when the file does not exist (the
    answer recorded by util.exists). If the file is damaged (not UTF-8, not JSON, or not of that form), data is empty
    and problem says so in at most DIAGNOSTIC_CHARS characters of what was wrong: every proof then reads unknown with
    that stop, and nothing raises (a partial save during a run is the usual cause). problem is None otherwise."""
    empty = {"reviews": {}, "proofs": {}}
    path = os.path.join(ROOT, *GATE_FILE.split("/"))
    if not gate_exists(path):           # card S1-R6: the gate reader's own reads (util.gate_exists, gate_read_bytes)
        return empty, None
    try:
        data = loads_strict(gate_read_bytes(path).decode("utf-8"))
    # UnicodeDecodeError, json.JSONDecodeError and util.FloatRefused are ValueErrors; an OSError is a file that could
    # not be opened (on Windows, one another program is still writing); RecursionError, nesting too deep to parse
    except (ValueError, OSError, RecursionError) as exc:
        return empty, GATE_FILE + " is damaged: " + _bounded(type(exc).__name__ + ": " + str(exc))

    def entry_ok(v):
        return (isinstance(v, dict) and sorted(v) == sorted([CODE_KEY, INPUTS_KEY, "review"])
                and is_sha256(v[CODE_KEY]) and is_sha256(v[INPUTS_KEY]) and isinstance(v["review"], str)
                and v["review"] in data["reviews"])

    ok = (isinstance(data, dict) and sorted(data) == ["proofs", "reviews"] and isinstance(data["reviews"], dict)
          and all(_relative_in_root(k) and k.startswith(REVIEWS_DIR) and k != GATE_FILE and is_sha256(v)
                  for k, v in data["reviews"].items())
          and isinstance(data["proofs"], dict) and all(entry_ok(v) for v in data["proofs"].values()))
    if not ok:
        return empty, (GATE_FILE + " is damaged: it is not of the form {\"reviews\": {review file in " + REVIEWS_DIR +
                       ": SHA-256}, \"proofs\": {proof id: {" + CODE_KEY + ": SHA-256, " + INPUTS_KEY + ": SHA-256, "
                       "\"review\": a review file named in reviews}}}")
    return data, None


def gate_line(proof_id, values):
    """Card S1-R4 (outside design review, gap G6): the line a review file must contain, verbatim, to approve proof_id
    at these gate values: "gate: <proof id> code_version <SHA-256> inputs <SHA-256>" (a list marker before it, or
    backquotes around it, are allowed)."""
    return "gate: " + proof_id + " " + CODE_KEY + " " + values[CODE_KEY] + " " + INPUTS_KEY + " " + values[INPUTS_KEY]


def gate_entry(proof_id):
    """Card S1-R4 (Claude A): (values, review, problem) for proof_id in GATE_FILE: values the code version and inputs
    its review read ({CODE_KEY: ..., INPUTS_KEY: ...}), review {review file: SHA-256}. The entry counts only if the
    review file it names exists, holds bytes with the SHA-256 GATE_FILE gives for it, and quotes the entry's key on a
    line of its own (gate_line; outside design review, gap G6), so neither an edit to GATE_FILE without a matching
    review nor a script that writes a new key beside an old review reads yes: then (None, {}, why). (None, {}, None)
    when GATE_FILE has no entry. GATE_FILE is an index; the review file is the authority. Card S1-R5: a damaged
    GATE_FILE gives (None, {}, its bounded diagnostic) for every proof id (gate_index)."""
    gate, damaged = gate_index()
    if damaged:
        return None, {}, damaged
    entry = gate["proofs"].get(proof_id)
    if entry is None:
        return None, {}, None
    rel = entry["review"]
    path = os.path.join(ROOT, *rel.split("/"))
    named = GATE_FILE + " names the review " + rel + " for " + proof_id
    if not gate_exists(path):
        return None, {}, named + ", which does not exist"
    try:
        data = gate_read_bytes(path)
    except OSError as exc:              # card S1-R6 (Codex Q's S1-R5 finding 3): unreadable evidence reads unknown
        return None, {}, named + ", which cannot be read (" + _bounded(type(exc).__name__ + ": " + str(exc)) + ")"
    if sha256_hex(data) != gate["reviews"][rel]:
        return None, {}, named + ", whose SHA-256 is not the one given"
    values = {CODE_KEY: entry[CODE_KEY], INPUTS_KEY: entry[INPUTS_KEY]}
    lines = data.decode("utf-8", "replace").replace("\r\n", "\n").split("\n")
    if gate_line(proof_id, values) not in [x.strip().lstrip("-* ").strip().strip("`") for x in lines]:
        return None, {}, named + ", which does not quote that key (" + gate_line(proof_id, values) + ")"
    return values, {rel: gate["reviews"][rel]}, None


def proof_evidence(ctx, method, review, bound, reviewed, reviews, extra, proof_id, files=()):
    """Evidence of a kind-proof claim: (evidence, same). A bound object that differs from what the review
    read gives unknown with a stop naming it. Card S1-R4: `bound` must come from gate_bound; the code version and the
    inputs a review read come from GATE_FILE under proof_id when its review file matches (gate_entry; the review file
    is then added to review_sha256), or else are recorded as MISSING_FILE_SHA256, which matches nothing (every review
    written before card S1-R4 read neither); when only the code version or the inputs differ, the stop asks for a new
    review.

    Card S1-R5 (Codex Q's S1-R4 findings 2 and 5): those two values come from GATE_FILE only (a caller that passes
    them in `reviewed` is refused); `files` names the bound objects that are proof files (paths relative to ROOT). The
    evidence keeps the proof's read record, "reads": {"inputs": the stage's data reads so far, "gate": the gate
    reader's reads so far} (card S1-R6: told apart by who read, not by where; a data read under REVIEWS_DIR is an
    input), with its proof id, its proof files and the review its gate entry named ("gate_review"), and the
    record must show positive evidence (proof_record_refusal): the gate file observed, the review file read with the
    SHA-256 the gate gives, each proof file read with the SHA-256 bound for it (or found absent), and exactly the
    inputs INPUTS_KEY was taken over. So a manifest that lost one of these reads, or a proof written some other way,
    is refused on reuse and reads unknown when read live (run_all)."""
    if CODE_KEY not in bound or INPUTS_KEY not in bound:
        raise StageRefused("a proof's bound objects must include " + CODE_KEY + " and " + INPUTS_KEY +
                           " (stagekit.gate_bound, card S1-R4)")
    if CODE_KEY in reviewed or INPUTS_KEY in reviewed:
        raise StageRefused("what a review read of " + CODE_KEY + " and " + INPUTS_KEY + " comes from " + GATE_FILE +
                           " only, never from the caller (card S1-R5)")
    values, gate_review, problem = gate_entry(proof_id)
    inputs, gate = inputs_map(ctx.out, stage_reads(ctx)), inputs_map(ctx.out, stage_gate_reads(ctx))
    reviewed, reviews = dict(reviewed), dict(reviews)
    for key in (CODE_KEY, INPUTS_KEY):
        reviewed[key] = values[key] if values else MISSING_FILE_SHA256
    reviews.update(gate_review)
    record = {"reads": {"inputs": inputs, "gate": gate}, "proof_id": proof_id, "proof_files": sorted(files),
              "gate_review": dict(gate_review), "bound": bound}
    bad = proof_record_refusal({"evidence": record, "gives": "unknown"})
    if bad:
        raise StageRefused("proof " + proof_id + ": " + bad)
    same = bound == reviewed
    differ = [x for x in sorted(bound) if bound[x] != reviewed.get(x)]
    if same:
        stop = {}
    elif problem:
        stop = {"stop": "re-review: " + problem + " (card S1-R4)"}
    elif set(differ) <= {CODE_KEY, INPUTS_KEY}:
        stop = {"stop": "re-review: the stage's " + " and ".join(differ) + " differ from what the review read, "
                "though the proof's own bound objects match (card S1-R4)"}
    else:
        stop = {"stop": "bound objects differ from what the review read: " + ", ".join(differ)}
    for key in ("reads", "proof_id", "proof_files", "gate_review"):
        extra = dict(extra, **{key: record[key]})
    ev = ctx.evidence({}, {}, method, "every bound object matches the reviewed SHA-256" if same else
                      "differs from the reviewed SHA-256: " + ", ".join(differ),
                      review=review, review_sha256=dict(reviews), bound=bound, reviewed=reviewed, **extra, **stop)
    return ev, same


def _text_map(m):
    return isinstance(m, dict) and all(isinstance(k, str) and isinstance(v, str) for k, v in m.items())


def proof_record_refusal(rec):
    """Card S1-R5 (Codex Q's S1-R4 finding 2): None if the evidence of the proof claim `rec` carries a complete read
    record (proof_evidence) with positive evidence: the gate file observed, every review file its gate entry named read
    with that SHA-256 (and, if it gives yes, such a review), every proof file read with the SHA-256 bound for it (or
    found absent when bound as MISSING_FILE_SHA256), and inputs whose SHA-256 is the INPUTS_KEY it was gated on;
    otherwise what is missing."""
    ev = rec.get("evidence") if isinstance(rec, dict) else None
    ev = ev if isinstance(ev, dict) else {}
    reads, bound, files, review = ev.get("reads"), ev.get("bound"), ev.get("proof_files"), ev.get("gate_review")
    if not (isinstance(reads, dict) and sorted(reads) == ["gate", "inputs"] and _text_map(reads["inputs"])
            and _text_map(reads["gate"]) and isinstance(ev.get("proof_id"), str)):
        return "its evidence holds no read record (card S1-R5)"
    if not (isinstance(bound, dict) and is_sha256(bound.get(CODE_KEY)) and is_sha256(bound.get(INPUTS_KEY))):
        return "its evidence holds no gate key"
    if any(not k.startswith(REVIEWS_DIR) for k in reads["gate"]):       # card S1-R6: the gate reader reads only there
        return "its record holds a gate read outside " + REVIEWS_DIR
    if GATE_FILE not in reads["gate"]:
        return "its read record does not show " + GATE_FILE + " observed"
    if sha256_of_obj(reads["inputs"]) != bound[INPUTS_KEY]:
        return "its read record is not the set of inputs it was gated on"
    if not (_text_map(review) and all(reads["gate"].get(k) == v for k, v in review.items())
            and (review or rec.get("gives") != "yes")):
        return "its read record lacks the review file its gate entry named"
    if not (isinstance(files, list) and files and all(
            isinstance(f, str) and isinstance(bound.get(f), str)
            and reads["inputs"].get(f) == (ABSENT if bound[f] == MISSING_FILE_SHA256 else bound[f]) for f in files)):
        return "its read record lacks a proof file, or holds one other than the one bound"
    return None


def proof_staleness(rec, version_now, differs, difference=None):
    """Card S1-R5 (Claude A's lean on what a yes certifies; S1-R4 section 6 (c)): None if the stored proof claim `rec`
    would be written the same way now, else why not. Checked now: its read record (proof_record_refusal); its stage's
    code version against version_now; every file of its record against the disk (card S1-R6: differs(rel, mark) is
    None if the file at rel, relative to ROOT, is as recorded, else why not, an unreadable file included, so that
    evidence that cannot be read gives an explained unknown, never an exception); and its gate entry (gate_entry)
    against what it read. The stored claim is history, as of the run that wrote it; this is its live reading. Card D8-2:
    difference says which part of the code version differs (version_difference), when the caller knows."""
    bad = proof_record_refusal(rec)
    if bad:
        return bad
    ev = rec["evidence"]
    if ev["bound"][CODE_KEY] != version_now:
        return ("its stage's code version is now " + version_now + ", not the " + ev["bound"][CODE_KEY] + " it bound" +
                ("; what differs: " + difference if difference else ""))
    for rel, mark in sorted(ev["reads"]["inputs"].items()) + sorted(ev["reads"]["gate"].items()):
        why = differs(rel, mark)
        if why:
            return rel + " " + why
    values, review, problem = gate_entry(ev["proof_id"])
    if problem:
        return problem
    was = {CODE_KEY: ev.get("reviewed", {}).get(CODE_KEY), INPUTS_KEY: ev.get("reviewed", {}).get(INPUTS_KEY)}
    if values != was or review != ev["gate_review"]:
        return GATE_FILE + " no longer holds the entry the run read for " + ev["proof_id"]
    return None


PINNED_SEED = "0"       # card S1-R5: the hash seed every run of the pipeline uses
# Card D8-2 (outside review, M3): UTF-8 mode is pinned too. It was named in every code version but not pinned, so a
# parent with another mode than the stage's interpreter computed another version and refused its own stage with a false
# cause. 1 (on) is what POSIX already gives under the C locale and what Python 3.15 makes the default (PEP 686).
PINNED_UTF8 = 1
PINNED_FLAGS = ["-B", "-X", "utf8=" + str(PINNED_UTF8)]


def hash_seed():
    """Card S1-R5 (Codex Q's S1-R4 finding 4): the hash seed of this interpreter as far as it can be known: "0" when
    string hashing is not randomised, the value of PYTHONHASHSEED when the environment gives one and is read, else
    "random". Two different known seeds are named differently, so they never share a code version."""
    if sys.flags.hash_randomization == 0:
        return PINNED_SEED
    seed = "" if sys.flags.ignore_environment else os.environ.get("PYTHONHASHSEED", "")
    return seed if seed not in ("", "random") else "random"


# Card D8-2 (outside review, G4 and P10, option (c)): the folders of the standard library folder that are not the standard
# library: packages installed later, and caches.
STDLIB_SKIP = ("site-packages", "dist-packages", "__pycache__")
_STDLIB = {}            # {standard library folder: its digest}, computed once in a process


def stdlib_sha256():
    """Card D8-2 (P10): the SHA-256 of the running interpreter's standard library, every .py file under its folder but
    STDLIB_SKIP (util.folder_digest), computed once in a process (about half a second, 38 MB). StageRefused if a file
    cannot be read or the folder holds none (a library in a zip file, say): an interpreter whose library cannot be named
    gives no code version. Its extension modules are not hashed; the build string in sys.version names their build."""
    folder = sysconfig.get_paths()["stdlib"]
    if folder not in _STDLIB:
        try:
            digest, count = folder_digest(folder, STDLIB_SKIP)
        except OSError as exc:
            raise StageRefused("the standard library " + folder + " cannot be hashed (" +
                               _bounded(type(exc).__name__ + ": " + str(exc)) + ")")
        if not count:
            raise StageRefused("the standard library folder " + folder + " holds no .py file, so it cannot be named in a "
                               "code version")
        _STDLIB[folder] = digest
    return _STDLIB[folder]


def interpreter():
    """Card S1-R4 (Claude A): the interpreter a stage runs on: its version string (with its build), its executable, its
    standard library folder, its platform, and the settings that can change an answer from the same code and data
    (outside design review, gap G5 and check 4): whether string hashing is randomised (the order of a set of strings)
    and whether text defaults to UTF-8; card S1-R5 (Codex Q's S1-R4 finding 4): the hash seed itself (hash_seed) and
    the optimisation level (python -O drops assert statements and sets __debug__ false); card D8-2 (P10): the bytecode
    tag of its implementation (cache_tag) and the SHA-256 of its standard library (stdlib_sha256). Every code version
    holds interpreter_identity of it, so a proof reviewed under one interpreter reads unknown under another."""
    return {"python": sys.version, "executable": _norm(sys.executable),
            "stdlib": _norm(sysconfig.get_paths()["stdlib"]), "platform": sys.platform,
            "hash_randomization": sys.flags.hash_randomization, "utf8_mode": sys.flags.utf8_mode,
            "hash_seed": hash_seed(), "optimize": sys.flags.optimize,
            "cache_tag": sys.implementation.cache_tag, "stdlib_sha256": stdlib_sha256()}


# Card D8-2 (P10, option (c)): where the interpreter lies is recorded (interpreter) and not matched: the same build with
# the same standard library bytes in another folder (a reinstall, a copied virtual environment) is the same interpreter.
PATH_FIELDS = ("executable", "stdlib")


def interpreter_identity(it):
    """Card D8-2 (P10): the part of interpreter() that a code version holds: every field but PATH_FIELDS."""
    return {k: v for k, v in it.items() if k not in PATH_FIELDS}


def pinned_env():
    """Card S1-R5: the environment a pinned interpreter is started with: this process's, less every variable whose
    name begins with PYTHON, plus PYTHONHASHSEED=PINNED_SEED."""
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("PYTHON")}
    env["PYTHONHASHSEED"] = PINNED_SEED
    return env


def pinned_refusal():
    """Card S1-R5 (Codex Q's S1-R4 finding 4): None if this interpreter runs pinned, as run_all starts the pipeline and
    each stage's own interpreter: string hashing not randomised (seed PINNED_SEED), no optimisation, the environment
    read, card D8-2: UTF-8 mode PINNED_UTF8, and no variable beginning with PYTHON but PYTHONHASHSEED; otherwise what
    differs."""
    f = sys.flags
    if f.hash_randomization != 0 or f.optimize != 0 or f.ignore_environment or f.utf8_mode != PINNED_UTF8:
        return ("this interpreter is not pinned (hash randomisation " + str(f.hash_randomization) + ", optimisation " +
                str(f.optimize) + ", environment ignored " + str(f.ignore_environment) + ", UTF-8 mode " +
                str(f.utf8_mode) + ")")
    extra = sorted(k for k in os.environ if k.upper().startswith("PYTHON") and k.upper() != "PYTHONHASHSEED")
    if extra:
        return "this interpreter's environment sets " + ", ".join(extra)
    return None


def pinned_interpreter():
    """Card S1-R5: interpreter() as a pinned interpreter of this executable names itself (hash seed PINNED_SEED, no
    optimisation, card D8-2: UTF-8 mode PINNED_UTF8): what a stage's own interpreter, which run_all starts pinned,
    reports. In a pinned process it is interpreter()."""
    return dict(interpreter(), hash_randomization=0, hash_seed=PINNED_SEED, optimize=0, utf8_mode=PINNED_UTF8)


def named_version(files_digest, pinned=False):
    """Card S1-R4: a stage's code version, the SHA-256 of its files' digest (util.code_version or
    util.stage_code_version) together with the interpreter that runs it; card S1-R5: pinned=True for a stage that runs
    in its own, pinned interpreter (pinned_interpreter), whatever this process is."""
    return _version_of(files_digest, pinned_interpreter() if pinned else interpreter())


def _version_of(files_digest, it):
    return sha256_of_obj({"files": files_digest, "interpreter": interpreter_identity(it)})


def version_difference(version, it, files_now, it_now):
    """Card D8-2 (outside review, G4 and M3): which part of a code version differs, as a sentence: version and it are the
    code version and the interpreter as recorded (a manifest entry's, or a stage interpreter's result's), files_now and
    it_now the files' digest and the interpreter now. The code files are the same exactly when files_now with the
    recorded interpreter gives the recorded version; the interpreter's fields are compared one by one."""
    if not isinstance(it, dict) or "stdlib_sha256" not in it:
        return ("not known: no interpreter was recorded, or it was recorded before card D8-2, which changed how a version "
                "names its interpreter")
    was, now = interpreter_identity(it), interpreter_identity(it_now)
    parts = [] if _version_of(files_now, it) == version else ["the code files"]
    fields = [k for k in sorted(set(was) | set(now)) if was.get(k) != now.get(k)]
    if fields:
        parts.append("the interpreter (" + "; ".join(k + " " + _bounded(repr(was.get(k))) + " then, " +
                                                     _bounded(repr(now.get(k))) + " now" for k in fields) + ")")
    return " and ".join(parts) if parts else "nothing this process can name (the record does not agree with itself)"


def loaded_origins_refusal(root):
    """Card S1-R2 (finding F1), card S1-R3 (findings R2-F1, R2-I1), moved here from run_all.py by card S1-R4 so that a
    stage's own interpreter can ask it: None if every module this process loaded under the package's name was run from
    the package's snapshot (skeinlab.m by the package's own loader, from root/skeinlab/m.py; skeinlab itself from
    root/skeinlab/__init__.py, whose code Python ran equals the code of its snapshot bytes, SELF_CHECKED), and every
    loaded module bearing a standard module name is the interpreter's own (standard_module: built in, frozen, or from
    its library folders and not from installed packages); otherwise a sentence naming the first module that is not.
    util.module_closure shows that the files it hashes are the ones Python would choose from root; this shows that
    Python ran them, whatever the module search path held."""
    pkg = os.path.normcase(os.path.abspath(os.path.join(root, "skeinlab")))
    for name, mod in sorted(sys.modules.items()):
        top = name.split(".")[0]
        spec = getattr(mod, "__spec__", None)
        origin = getattr(spec, "origin", None)
        if top == "skeinlab":
            rel = "__init__" if name == "skeinlab" else name[len("skeinlab."):]
            want = os.path.join(pkg, rel + ".py")
            if origin is None or os.path.normcase(os.path.abspath(origin)) != want:
                return "the module " + name + " was loaded from " + str(origin) + ", not from " + want
            if name == "skeinlab":
                if getattr(mod, "SELF_CHECKED", None) is not True:
                    return ("skeinlab/__init__.py: the code Python ran is not the code of the file's bytes (card D8-2: "
                            "the usual cause is a stale bytecode cache; delete the folder skeinlab/__pycache__)")
            elif getattr(getattr(spec, "loader", None), "skeinlab_snapshot_folder", None) != pkg:
                return "the module " + name + " was not run from the package's snapshot (" + repr(spec.loader) + ")"
        elif top in sys.stdlib_module_names and not standard_module(mod):
            return ("the standard module " + name + " was loaded from " + str(origin) + ", not from the interpreter's "
                    "own library")
    return None


def closure_refusal(root, closure):
    """Card S1-R4: None if this process has run no project code outside `closure` (paths relative to root, from
    util.module_closure): every package module it loaded is a file of the closure, and every file whose bytes it kept
    (the snapshot: the modules it ran and the files it hashed) is a file of the closure; otherwise a sentence naming the
    first that is not. In a stage's own interpreter this is what makes the closure's code version cover every line
    of project code that ran, whatever a file outside the closure would have done."""
    want = {os.path.normcase(os.path.abspath(os.path.join(root, *rel.split("/")))) for rel in closure}
    for name in sorted(n for n in sys.modules if n.split(".")[0] == "skeinlab"):
        rel = "__init__" if name == "skeinlab" else name[len("skeinlab."):]
        path = os.path.normcase(os.path.abspath(os.path.join(root, "skeinlab", rel + ".py")))
        if path not in want:
            return "the module " + name + " is loaded in this stage's interpreter but is not in its closure"
    for path in snapshot_files():
        if path not in want:
            return "this stage's interpreter kept the bytes of " + path + ", which is not in its closure"
    return None


# card S1-R4: how a stage's own interpreter is started (run_all.run_worker); card S1-R5: without -E, so that it reads
# PYTHONHASHSEED from the environment run_all gives it (pinned_env), which holds no other PYTHON variable
# Card D8-2 (outside review, M14): and with UTF-8 mode pinned (PINNED_FLAGS), and with the bytecode cache set to a path
# inside the dispatcher's own file, as run_all sets its own: nothing can exist there, so no stale cache is ever read. The
# path is relative to the repository root, the folder the worker is started in, so a root reached by a link is fine.
WORKER_FLAGS = PINNED_FLAGS + ["-s", "-S", "-X", "pycache_prefix=run_all.py/no-bytecode-cache"]


def worker_refusal(root, command, nargs):
    """Card S1-R4: None if this process was started as run_all starts a stage's own interpreter: python, WORKER_FLAGS, -c
    `command` followed by `nargs` arguments, in the folder root (so the module search path begins with root, no user
    folder adds to it, and the site module, with the .pth files of site-packages, does not run), card S1-R5: pinned
    (pinned_refusal: hash seed PINNED_SEED, no optimisation, and no PYTHON variable but PYTHONHASHSEED, so none adds to
    the module search path); otherwise a sentence saying what differs."""
    argv = list(sys.orig_argv)
    n = len(WORKER_FLAGS)
    if argv[1:n + 3] != WORKER_FLAGS + ["-c", command] or len(argv) != n + 3 + nargs:
        return ("this stage's interpreter was not started as python " + " ".join(WORKER_FLAGS) + " -c <its fixed "
                "command> (" + repr(argv) + ")")
    f = sys.flags
    if not (f.dont_write_bytecode and f.no_user_site and f.no_site) or f.inspect or f.interactive:
        return "this stage's interpreter runs with other flags than " + " ".join(WORKER_FLAGS)
    pinned = pinned_refusal()
    if pinned:
        return pinned
    if os.path.normcase(os.path.abspath(os.getcwd())) != os.path.normcase(os.path.abspath(root)):
        return "this stage's interpreter runs in " + os.getcwd() + ", not in " + root
    return None


class Helpers:
    """What a Track B stage module is handed (was run_all._B1Helpers): the repository root and the binding helpers
    of card A6-R3, so that its lemma statements are bound the way A6's are."""
    ROOT = ROOT
    MISSING_FILE_SHA256 = MISSING_FILE_SHA256
    write_json = staticmethod(write_json)
    source_digest = staticmethod(source_digest)
    proof_evidence = staticmethod(proof_evidence)
    gate_bound = staticmethod(gate_bound)           # card S1-R4
    probe_call = staticmethod(probe_call)
    seconds = staticmethod(seconds)
