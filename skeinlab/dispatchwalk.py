"""The check of the dispatcher's own code (card S1-R5, Codex Q's S1-R4 finding 3).

Words, in mathematical terms: stage code is the part of run_all.py that can run while a stage computes: every
statement outside the functions named as housekeeping and outside the command-line entry (`if __name__ ==
"__main__"`), that is, the module's top level (run while the dispatcher is imported) and every other function and
class. Housekeeping is the fixed set of functions that manage the output folder, the lock, the stages' interpreters
and the checks of what was recorded; they look at the file system directly, and only at the output folder, its lock
and siblings, and the recorded inputs they compare (with util's unrecorded checks).

A stage's inputs are the files it reads through util.read_bytes and util.exists (recorded). The package's code walker
(util.module_closure) refuses every other way to look at a file in the package's modules; Track A's stages also run
code of run_all.py, which that walker does not see. dispatcher_refusal gives the same guarantee for run_all.py: in
stage code, no name or attribute that opens, lists, tests or stats a file other than through util, or runs code
named by a string; no import inside a function; no use of a standard module beyond a short list of dotted names; and
no reference to a housekeeping function (so stage code cannot reach a raw check through a helper). run_all reads the
bytes Python ran (skeinlab.keep_source). It fails closed: what it cannot place is refused.

Card S1-R6 (Codex Q's S1-R5 finding 2, alias): a name is judged by what it denotes, not by how it is spelled. Every
top-level import is resolved to the object it binds (an origin): `import M` for a standard module M in STANDARD,
without an alias; `from M import n` for the few members in FROM_STANDARD, without an alias; `from skeinlab import x`,
`from skeinlab.m import x` (with or without an alias) for a module file of the package or a name the module defines
at its top level, read from the bytes the process ran (util.package_names). Any other import is refused (a dotted or
aliased standard module, `from os.path import exists as has_file`, a relative import, `*`), and so are: one name bound
to two origins, or bound by an import and again by a top-level def, class or assignment; a name private to a package
module (one leading underscore) or one it binds only by an import (a re-export); a `global` or `nonlocal` statement
anywhere in the file (the one way a function could rebind a name stage code reads); and getattr (a name read by a
string). In stage code, a name is refused when its origin is (`has_file = peek_exists`, or `from skeinlab.util import
peek_exists as pe` and then `pe(...)`), and a package module's name M is used only to read a name M defines, by an
attribute (`ST.pc_states`), never a private or refused one (`U.peek_exists`).

Card S1-R7 (Codex Q's S1-R6 finding 1): a local name that spells an import denotes the local only where Python makes
it definitely local: in a function (with global and nonlocal refused), a lambda or a comprehension that binds it. A
class body is not such a scope: a read evaluated there of a name the class binds is looked up in the class's namespace
and, until the class binds it, in the module's, so it is judged by its import as well (`class Options: enabled =
enabled(p)` with `enabled` imported as peek_exists is refused; imported as util.exists, it passes). A generic
parameter list or `type` statement (PEP 695), whose names live in a scope of their own, is refused. These rules are
the dispatcher's own: the package's walker (util.module_closure) refuses a refused or private name at its import,
whatever it is bound to, and does not look at global, nonlocal or class scopes.

Card S1-R8 (Codex Q's S1-R7 finding 1): a comprehension binds only the names its targets store (`x`, `a, b`,
`*rest`); a name in an expression that locates a slot of a target (`flags[enabled(p)]`, `obj.attr`) is a read,
evaluated in the comprehension, and judged by its import (`[None for flags[enabled(p)] in (True,)]` with `enabled`
imported as peek_exists is refused). Card S1-R9 (Codex Q's S1-R8 finding): the bound names follow the target grammar
(a name; the elements of a tuple or list; a starred value), so a name a nested comprehension binds inside an index
is that comprehension's alone, and the decision is the same whatever an unrelated inner variable is called.

Card S1-R10 (Codex Q's S1-R9 finding): the scope rules above are a model of Python's; the compiler's are the
authority. Words, in mathematical terms: compiling the source gives code objects, each a list of instructions the
interpreter runs, and each instruction carries the span of source it came from (its first and last line and column);
a *module read* is an instruction that looks a name up in the module's namespace (LOAD_GLOBAL; LOAD_NAME, after the
class's or module's own namespace; LOAD_FROM_DICT_OR_GLOBALS, after an annotation scope's), the only way a name can
denote the import. dispatcher_refusal compiles the source (never runs it; _compiled_names) and judges each name the
compiler compiled by the compiler: a module read there is the import, an instruction of a function's frame, its cells
or a class's own namespace (LOCAL_OPS) is not; only where the compiler compiled nothing for the name (code Python
leaves out, which never reads the import) does the model above decide. Every module read of an imported name in stage code must sit on a name the check judges (the same span); a read it
cannot place, or one without a span, is refused. So a binding the model misses can no longer hide an import: a class
that binds `enabled` only by `:=` in a method's default, a lambda's default, a nested class's base or a decorator
(evaluated in the class body), while the function around the class binds it too, reads the import before that, and
is refused.

Card S1-R11 (Codex Q's S1-R10 finding and notes): three narrowings. (1) Housekeeping is only what runs after the
dispatcher is imported and its command line starts: the command-line entry is exactly ENTRY (not any comparison of
__name__ with "__main__", whose else arm or inverse runs on import), and of a housekeeping function only the body is
exempt (its decorators, defaults and annotations run on import and are checked). (2) The instructions are an
allow-list: every one of this Python that names a variable or attribute is classified (MODULE_READS, LOCAL_OPS,
LOCAL_PAIRS, OTHER_NAMED, MODULE_WRITES), with the argument layout it must have; any other is refused. (3) A pair
instruction (two frame names, the first operand's span only) makes its names frame names throughout the code object
it is in, so S1-R10's claim that only code Python leaves out reaches the model is corrected: the model decides only
for a name with no instruction at its span that no pair instruction around it names. The source is compiled at
optimization levels 0 and 1, so both arms of `if __debug__` are seen whatever level the interpreter runs at.

Card S1-R12 (Codex Q's S1-R11 finding; Claude A's rule): a housekeeping body is exempt only while its function object
reaches no one but its direct callers, so the body can run only when housekeeping or the entry calls it
(_escape_refusal): no decorator on a housekeeping function; the compiled dispatcher reads a housekeeping name only as
the direct callee of a call; the module binds each housekeeping name once (its def) and never deletes it; and it never
binds __name__, so the entry runs only as a program. Dynamic access to the namespace was refused in stage code already
(REFUSED_NAMES, REFUSED_ATTRS).

Card S1-R13 (Codex Q's S1-R12 finding; Claude A's rule): a class pattern's keyword reads an attribute
(`case object(__globals__={...: f})`), and the check had read only dotted attributes; and a list of names missed others
(__wrapped__, __defaults__, __traceback__, tb_frame). Attributes are now refused by family as well as by name
(_attribute_refused: every dunder but util.PLAIN_DUNDERS, and the prefixes of tracebacks, frames, generators,
coroutines, async generators and code objects) in every spelling: the walk refuses a dotted read, write or deletion
and a class pattern's keyword, with its line (_attribute_node_refusal), and the compiler is asked again, as in card
S1-R10: every attribute the compiled dispatcher names (the attribute instructions, and each class pattern's keyword
tuple) outside housekeeping bodies and the entry must be allowed, and a refused one is allowed only where the walk
allowed it (the self-check's top-level reads: TOP_CHAINS, TOP_ATTRS) (_compiled_attributes). A class pattern with
positional subpatterns is refused: it reads the attributes the class's __match_args__ names, a value no walk sees.
"""
import ast
import dis
import types

from .util import package_names
from .util import reflective                       # card S1-R13

# names refused in stage code: other ways to open, list or test files, to run code named by a string (card S1-R6:
# getattr too), and the snapshot readers, unrecorded checks and gate reader's reads; also refused as an origin and as
# an attribute (REFUSED_MEMBERS)
REFUSED_MEMBERS = frozenset({"source_bytes", "source_lines", "keep_source", "peek_exists", "peek_sha256", "peek_bytes",
                             "changed_since_kept", "_raw_bytes", "folder_digest",               # card D8-2
                             "gate_read_bytes", "gate_exists", "gate_index", "gate_entry"})     # card S1-R6
REFUSED_NAMES = frozenset({"open", "shutil", "subprocess", "pathlib", "Path", "glob", "io", "importlib",
                           "__import__", "exec", "eval", "compile", "globals", "locals", "vars", "setattr", "delattr",
                           "getattr", "breakpoint", "__builtins__"}) | REFUSED_MEMBERS
# attributes refused on any object in stage code: what opens, lists, tests or stats a file (os.path.exists,
# Path.read_bytes, os.scandir, ...), and what reaches code or modules by name
REFUSED_ATTRS = frozenset({"read_bytes", "read_text", "exists", "is_file", "is_dir", "iterdir", "glob", "rglob",
                           "stat", "lstat", "scandir", "listdir", "walk", "open", "access", "readlink", "samefile",
                           "isfile", "isdir", "lexists", "islink", "getsize", "getmtime", "getctime", "getatime",
                           "open_code", "fdopen", "popen", "system", "startfile", "spawnv", "execv", "__dict__",
                           "__globals__", "__code__", "__closure__", "__builtins__", "__import__", "__subclasses__",
                           "__getattribute__", "__getattr__", "f_globals", "f_locals", "f_back", "modules", "_getframe"})
# the standard modules run_all imports, and the dotted names stage code may read on them
STANDARD = frozenset({"os", "sys", "copy", "gzip", "hashlib", "json", "shutil", "time", "subprocess"})
# card S1-R6: the members of standard modules run_all imports by `from M import n` (classes and functions of
# computation, which open no file)
FROM_STANDARD = {"fractions": frozenset({"Fraction"}), "itertools": frozenset({"combinations"})}
STAGE_CHAINS = frozenset({"os.path.join", "os.path.abspath", "os.path.dirname", "os.path.basename", "os.path.relpath",
                          "os.sep", "copy.deepcopy", "copy.copy", "gzip.compress", "gzip.decompress",
                          "hashlib.sha256", "json.dumps", "json.loads", "time.perf_counter_ns"})
# and, at the top level only, what sets up the dispatcher (the bytecode prefix, the search path, the self-check
# against its own bytes)
TOP_CHAINS = frozenset({"sys.pycache_prefix", "sys.path.insert", "sys._getframe"})
TOP_NAMES = frozenset({"compile", "keep_source"})
# card S1-R13: and, at the top level only, the one reflective attribute the self-check reads (its own frame's code)
TOP_ATTRS = frozenset({"f_code"})


def _attribute_refused(name):
    """Card S1-R13 (Codex Q's S1-R12 finding; Claude A's rule): an attribute refused in stage code, by name
    (REFUSED_ATTRS, REFUSED_MEMBERS) or by family (util.reflective: a dunder outside util.PLAIN_DUNDERS, or a prefix of
    tracebacks, frames, generators, coroutines, async generators and code objects)."""
    return name in REFUSED_ATTRS or name in REFUSED_MEMBERS or reflective(name)


# card S1-R11 (Codex Q's S1-R10 finding): the command-line entry, exactly (its shape, compared without positions)
ENTRY = 'if __name__ == "__main__":\n    sys.exit(launch(sys.argv[1:]))\n'


def _main_block(st):
    """True if st is the command-line entry (housekeeping). Card S1-R11 (Codex Q's S1-R10 finding): only the exact
    statement ENTRY: equality, no else arm, and the one launch call. The earlier test read only the operands, so
    `if __name__ != "__main__":` (which runs whenever the dispatcher is imported) and any else arm or helper under the
    guard were exempt; now every other statement is checked as stage code."""
    return isinstance(st, ast.If) and ast.dump(st) == ast.dump(ast.parse(ENTRY).body[0])


def _chain(node, up):
    """The dotted name read from the ast.Name node by the attribute reads above it ("os.path.exists")."""
    parts, top = [node.id], node
    while isinstance(up.get(top), ast.Attribute) and up[top].value is top:
        top = up[top]
        parts.append(top.attr)
    return ".".join(parts)


def _private(name):
    return name.startswith("_") and not name.startswith("__")


_FUNCTIONS = (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)
_COMPREHENSIONS = (ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp)


def _target_names(target):
    """Card S1-R9 (Codex Q's S1-R8 finding): the names an assignment target binds, by the target grammar: a Name binds
    itself; a Tuple or List binds what its elements bind; a Starred binds what its value binds; a Subscript or an
    Attribute binds no name (its expressions are reads, judged where they stand)."""
    if isinstance(target, ast.Name):
        return {target.id}
    if isinstance(target, (ast.Tuple, ast.List)):
        return set().union(*(_target_names(e) for e in target.elts))
    if isinstance(target, ast.Starred):
        return _target_names(target.value)
    return set()


def _scope_names(scope):
    """Card S1-R6: the names bound in the scope `scope` (a function, lambda, class body or comprehension): its
    parameters, and every name it assigns, deletes, defines or catches, not looking into the scopes nested in it. With
    no global or nonlocal statement (refused), Python takes such a name as local to the scope throughout it. Card
    S1-R10 (Codex Q's S1-R9 finding): S1-R6 claimed here that a binding this misses can only refuse more; across a
    class it can do the opposite (a class's binding missed, the function's around it found), so the compiler's module
    reads now decide too (dispatcher_refusal)."""
    names = set()
    if isinstance(scope, _COMPREHENSIONS):
        # card S1-R8 (Codex Q's S1-R7 finding 1): only the names a target binds (`x`, `a, b`, `*rest`); the names in an
        # expression that locates a slot (`flags[enabled(p)]`, `obj.attr`) are reads. Card S1-R9 (Codex Q's S1-R8
        # finding): by the target grammar (_target_names), so a name stored inside such an expression, in a scope of
        # its own (`flags[[enabled for enabled in t][enabled(p)]]`), is not taken as bound by this comprehension
        for g in scope.generators:
            names.update(_target_names(g.target))
        return names
    if isinstance(scope, _FUNCTIONS):
        a = scope.args
        names.update(x.arg for x in a.posonlyargs + a.args + a.kwonlyargs + [y for y in (a.vararg, a.kwarg) if y])
    todo = list(scope.body) if isinstance(scope.body, list) else [scope.body]
    while todo:
        n = todo.pop()
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            names.add(n.name)
            continue
        if isinstance(n, _FUNCTIONS + _COMPREHENSIONS):
            continue
        if isinstance(n, ast.Name) and not isinstance(n.ctx, ast.Load):
            names.add(n.id)
        elif isinstance(n, ast.ExceptHandler) and n.name:
            names.add(n.name)
        elif isinstance(n, (ast.MatchAs, ast.MatchStar)) and n.name:
            names.add(n.name)
        elif isinstance(n, ast.MatchMapping) and n.rest:
            names.add(n.rest)
        todo.extend(ast.iter_child_nodes(n))
    return names


def _local(node, up, cache):
    """Card S1-R6: True if the ast.Name `node` denotes a name local to a scope around it (_scope_names), so not the
    top-level import it may spell. A function's defaults, annotations and decorators, a class's bases and decorators
    and a comprehension's first iterable are evaluated in the scope outside, and a class body's names are not seen
    from the functions inside it, as in Python.

    Card S1-R7 (Codex Q's S1-R6 finding 1): a read evaluated in a class body (the body itself, or what it evaluates
    for a method, a lambda, a nested class or a comprehension: defaults, decorators, annotations, bases, the first
    iterable) of a name that class binds is not definitely local: Python looks such a name up in the class's
    namespace and, until the class has bound it, in the module's (`class Options: enabled = enabled(p)` calls the
    import). For such a read _local returns the ast.ClassDef, and the caller judges the name by its import as well."""
    grand, child, here, innermost = None, node, up.get(node), True
    while here is not None:
        outside = None
        if isinstance(here, (ast.FunctionDef, ast.AsyncFunctionDef)):
            outside = child is here.args or child in here.decorator_list or child is here.returns
        elif isinstance(here, ast.Lambda):
            outside = child is here.args
        elif isinstance(here, ast.ClassDef):
            outside = child in here.bases or child in here.keywords or child in here.decorator_list
        elif isinstance(here, _COMPREHENSIONS):
            outside = child is here.generators[0] and grand is here.generators[0].iter
        if outside is False:
            if here not in cache:
                cache[here] = _scope_names(here)
            if node.id in cache[here]:
                if not isinstance(here, ast.ClassDef):
                    return True
                if innermost:
                    return here             # card S1-R7: the class's binding, or the import before it is made
            innermost = False
        grand, child, here = child, here, up.get(here)
    return False


# Card S1-R10, made an allow-list by card S1-R11 (Codex Q's S1-R10 notes 1 and 2): every instruction of CPython 3.14
# that names a variable or attribute (dis.hasname, dis.haslocal, dis.hasfree), classified. An instruction of those
# lists, or any whose name has LOAD in it, that is not classified here is refused, and so is a classified one whose
# argument is not laid out as listed (tests/test_s1r11.py checks the running interpreter's lists against these sets,
# so a new Python fails loudly). Module reads: a name looked up in the module's namespace (LOAD_NAME and
# LOAD_FROM_DICT_OR_GLOBALS after the class's, module's or annotation scope's own), one name:
MODULE_READS = frozenset({"LOAD_GLOBAL", "LOAD_NAME", "LOAD_FROM_DICT_OR_GLOBALS"})
# a name of a function's frame, its cells or a class's own namespace, read, bound or deleted, never looked up in the
# module's (STORE_NAME and DELETE_NAME write the namespace they run in); one name:
LOCAL_OPS = frozenset({"LOAD_FAST", "LOAD_FAST_BORROW", "LOAD_FAST_CHECK", "LOAD_FAST_AND_CLEAR", "LOAD_DEREF",
                       "LOAD_FROM_DICT_OR_DEREF", "LOAD_CLOSURE", "STORE_FAST", "STORE_FAST_MAYBE_NULL",
                       "STORE_DEREF", "STORE_NAME", "DELETE_FAST", "DELETE_DEREF", "DELETE_NAME", "MAKE_CELL"})
# two frame names in one instruction, whose span is the first operand's only:
LOCAL_PAIRS = frozenset({"LOAD_FAST_LOAD_FAST", "LOAD_FAST_BORROW_LOAD_FAST_BORROW", "STORE_FAST_LOAD_FAST",
                         "STORE_FAST_STORE_FAST"})
# an attribute or a module, never a variable; one name:
OTHER_NAMED = frozenset({"LOAD_ATTR", "STORE_ATTR", "DELETE_ATTR", "LOAD_SUPER_ATTR", "INSTRUMENTED_LOAD_SUPER_ATTR",
                         "IMPORT_NAME", "IMPORT_FROM"})
# written only for a `global` statement (refused): refused on sight
MODULE_WRITES = frozenset({"STORE_GLOBAL", "DELETE_GLOBAL"})
# the other LOAD instructions, which name no variable (a constant, a small integer, a fixed builtin, a special method,
# the namespace itself)
NAMELESS_LOADS = frozenset({"LOAD_CONST", "LOAD_SMALL_INT", "LOAD_COMMON_CONSTANT", "LOAD_BUILD_CLASS", "LOAD_LOCALS",
                            "LOAD_SPECIAL"})
NAMED_OPS = MODULE_READS | LOCAL_OPS | LOCAL_PAIRS | OTHER_NAMED | MODULE_WRITES
# card S1-R13: the instructions that read, write or delete an attribute named by their argument
ATTRIBUTE_OPS = frozenset({"LOAD_ATTR", "STORE_ATTR", "DELETE_ATTR", "LOAD_SUPER_ATTR", "INSTRUMENTED_LOAD_SUPER_ATTR"})


def _compiled_attributes(source):
    """Card S1-R13 (Codex Q's S1-R12 finding; Claude A's rule): (attributes, positional, None) or (None, None,
    refusal). attributes is the set of (name, line, end line, column, end column) of every attribute the compiled
    dispatcher reads, writes or deletes by name, whatever the spelling: each instruction in ATTRIBUTE_OPS, and each
    keyword of a class pattern (MATCH_CLASS, whose keyword names are the tuple constant loaded just before it);
    positional is the set of spans of class patterns with positional subpatterns, which read the attributes the
    class's __match_args__ names (a value). Compiled at optimization levels 0 and 1, nested code included, never
    run; a class pattern whose keywords are not laid out so is refused."""
    attributes, positional = set(), set()
    todo = [compile(source, "run_all.py", "exec", dont_inherit=True, optimize=level) for level in (0, 1)]
    while todo:
        code = todo.pop()
        prev = None
        for ins in dis.get_instructions(code):
            p = ins.positions
            span = (None,) * 4 if p is None else (p.lineno, p.end_lineno, p.col_offset, p.end_col_offset)
            if ins.opname in ATTRIBUTE_OPS:
                attributes.add((ins.argval,) + span)
            elif ins.opname == "MATCH_CLASS":
                if prev is None or prev.opname != "LOAD_CONST" or not isinstance(prev.argval, tuple) or \
                        not all(isinstance(a, str) for a in prev.argval):
                    return None, None, "the compiled dispatcher has a class pattern whose keywords dispatchwalk " \
                        "cannot read (line " + str(span[0]) + ")"
                attributes.update((a,) + span for a in prev.argval)
                if ins.arg:
                    positional.add(span)
            prev = ins
        todo.extend(c for c in code.co_consts if isinstance(c, types.CodeType))
    return attributes, positional, None


def _compiled_names(source):
    """Card S1-R10: (reads, local, paired, None) or (None, None, None, refusal). reads and local are the sets of (name,
    line, end line, column, end column) of every module read and of every instruction in LOCAL_OPS, with the first
    operand of each in LOCAL_PAIRS; paired is the set of (name, first line, last line) of every name a pair
    instruction carries, with the lines of the code object it is in; in the code Python compiles from `source`,
    nested code objects included (functions, lambdas, classes, comprehensions, annotation scopes); a part of a span
    Python does not give is None. Card S1-R11: compiled at optimization levels 0 and 1 (both arms of `if __debug__`,
    whatever the running interpreter's level), never run; an instruction not classified above is refused."""
    reads, local, paired = set(), set(), set()
    todo = [compile(source, "run_all.py", "exec", dont_inherit=True, optimize=level) for level in (0, 1)]
    while todo:
        code = todo.pop()
        found = list(dis.get_instructions(code))
        lines = [ins.positions.lineno for ins in found if ins.positions is not None and ins.positions.lineno]
        for ins in found:
            op, arg, p = ins.opname, ins.argval, ins.positions
            span = (None,) * 4 if p is None else (p.lineno, p.end_lineno, p.col_offset, p.end_col_offset)
            known = op in NAMED_OPS or op in NAMELESS_LOADS
            if not known and (ins.opcode in dis.hasname or ins.opcode in dis.haslocal or ins.opcode in dis.hasfree
                              or "LOAD" in op):
                return None, None, None, "the compiled dispatcher has the instruction " + op + ", which " \
                    "dispatchwalk does not classify (a Python it was not checked against)"
            if op in MODULE_WRITES:
                return None, None, None, "the compiled dispatcher writes the module's name " + str(arg) + " (" + op + ")"
            pair = op in LOCAL_PAIRS
            if op in NAMED_OPS and not (isinstance(arg, tuple) and len(arg) == 2 and all(isinstance(a, str) for a in arg)
                                        if pair else isinstance(arg, str)):
                return None, None, None, "the compiled dispatcher has the instruction " + op + " with an argument " \
                    "dispatchwalk does not expect"
            if op in MODULE_READS:
                reads.add((arg,) + span)
            elif op in LOCAL_OPS:
                local.add((arg,) + span)
            elif pair:
                local.add((arg[0],) + span)
                if lines:
                    paired.update((a, min(lines), max(lines)) for a in arg)
        todo.extend(c for c in code.co_consts if isinstance(c, types.CodeType))
    return reads, local, paired, None


def _attribute_node_refusal(node, top, judged):
    """Card S1-R13 (Codex Q's S1-R12 finding; Claude A's rule): None, or why the stage-code node `node` reads a
    refused attribute (_attribute_refused): a dotted read, write or deletion, or a class pattern's keyword; or is a
    class pattern with positional subpatterns, which read the attributes the class's __match_args__ names (a value).
    At the top level (top), the self-check's reads (TOP_CHAINS, TOP_ATTRS) are allowed, and their spans added to
    `judged` (the compiled check allows a refused attribute only there)."""
    if isinstance(node, ast.Attribute) and _attribute_refused(node.attr):
        if not (top and (node.attr in TOP_ATTRS or isinstance(node.value, ast.Name) and
                         node.value.id + "." + node.attr in TOP_CHAINS)):
            return "run_all.py line " + str(node.lineno) + ": stage code reads the attribute " + node.attr
        judged.add((node.lineno, node.end_lineno, node.col_offset, node.end_col_offset))
    if isinstance(node, ast.MatchClass):
        if node.patterns:
            return "run_all.py line " + str(node.lineno) + ": stage code has a class pattern with positional " \
                "subpatterns, which read the attributes the class's __match_args__ names (a value this check does " \
                "not see)"
        for name in node.kwd_attrs:
            if _attribute_refused(name):
                return "run_all.py line " + str(node.lineno) + ": stage code reads the attribute " + name + " by a " \
                    "class pattern's keyword"
    return None


def _span(st):
    """Card S1-R10: the start and end (line, column) of a top-level statement, its decorators included."""
    decorators = st.decorator_list if isinstance(st, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) else []
    first = min([st] + decorators, key=lambda n: (n.lineno, n.col_offset))
    return (first.lineno, first.col_offset), (st.end_lineno, st.end_col_offset)


def _body_span(st):
    """Card S1-R11: the start and end (line, column) of a function's body (a housekeeping function's exempt part)."""
    return (st.body[0].lineno, st.body[0].col_offset), (st.body[-1].end_lineno, st.body[-1].end_col_offset)


def _generic(node):
    """Card S1-R7: True if node is a def or class with a generic parameter list (PEP 695: `def f[T](...)`), whose
    names and bounds are evaluated in a scope of their own, which _local does not follow (so it is refused)."""
    return isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and bool(node.type_params)


def _top_bound(tree):
    """{name: line} of the names the file binds at its top level other than by an import: def, class, assignment, and
    the targets of a top-level for or with (nested in a top-level if, for, while, with or try)."""
    bound = {}

    def target(t):
        if isinstance(t, ast.Name):
            bound.setdefault(t.id, t.lineno)
        elif isinstance(t, (ast.Tuple, ast.List)):
            for e in t.elts:
                target(e)
        elif isinstance(t, ast.Starred):
            target(t.value)

    def block(body):
        for st in body:
            if isinstance(st, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                bound.setdefault(st.name, st.lineno)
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
                        bound.setdefault(h.name, h.lineno)
                    block(h.body)
    block(tree.body)
    return bound


def _imports(tree, names_of):
    """(origins, None) or (None, refusal): origins maps each name a top-level import binds to what it denotes:
    ("standard", M) for a standard module, ("member", origin module, name) for a name read from a module (standard or
    of the package), ("module", "skeinlab.m") for a module of the package. Card S1-R6: what cannot be placed so is
    refused (see the module's text)."""
    origins = {}

    def bind(name, origin, node):
        if origins.setdefault(name, origin) != origin:
            return "run_all.py line " + str(node.lineno) + ": the name " + name + " is bound to two different imports"
        return None

    for st in tree.body:
        if not isinstance(st, (ast.Import, ast.ImportFrom)):
            continue
        line = "run_all.py line " + str(st.lineno) + ": "
        if isinstance(st, ast.Import):
            for a in st.names:
                if a.name not in STANDARD or a.asname is not None:
                    return None, line + "imports " + a.name + (" as " + a.asname if a.asname else "") + "; only the " \
                        "standard modules in dispatchwalk.STANDARD are imported this way, without an alias"
                bad = bind(a.name, ("standard", a.name), st)
                if bad:
                    return None, bad
            continue
        mod = st.module or ""
        if st.level or any(a.name == "*" for a in st.names):
            return None, line + "a relative import or an import of *, which is not followed"
        if mod in FROM_STANDARD:
            for a in st.names:
                if a.name not in FROM_STANDARD[mod] or a.asname is not None:
                    return None, line + "imports " + a.name + " from " + mod + ", which is not in " \
                        "dispatchwalk.FROM_STANDARD (or under another name)"
                bad = bind(a.name, ("member", mod, a.name), st)
                if bad:
                    return None, bad
            continue
        if mod != "skeinlab" and not mod.startswith("skeinlab."):
            return None, line + "imports from " + mod + ", which is neither a module of the package nor in " \
                "dispatchwalk.FROM_STANDARD"
        names = names_of(mod)
        if names is None:
            return None, line + "imports from " + mod + ", which is not a module file of the package"
        defined, imported = names
        for a in st.names:
            local = a.asname or a.name
            sub = names_of(mod + "." + a.name) if mod == "skeinlab" else None
            if sub is not None:
                if a.name in defined or a.name in imported:
                    return None, line + "skeinlab." + a.name + " is both a module file and a name the package binds"
                origin = ("module", "skeinlab." + a.name)
            elif _private(a.name):
                return None, line + "imports " + a.name + " from " + mod + ", a name private to it"
            elif a.name in imported or a.name not in defined:
                return None, line + "imports " + a.name + " from " + mod + ", which " + \
                    ("binds it only by an import" if a.name in imported else "does not define it")
            else:
                origin = ("member", mod, a.name)
            bad = bind(local, origin, st)
            if bad:
                return None, bad
    return origins, None


# card S1-R12: the instructions that bind or delete a name of the module's namespace, in its own code object
MODULE_BINDS = frozenset({"STORE_NAME", "DELETE_NAME", "STORE_GLOBAL", "DELETE_GLOBAL"})


def _escape_refusal(tree, source, housekeeping, reads):
    """Card S1-R12 (Codex Q's S1-R11 finding, and Claude A's rule): None, or why a housekeeping function's exempt body
    could run, or its function object reach code this check does not exempt, while the dispatcher is imported, or why
    the command-line entry could run on import. A body is exempt only if the function object reaches no one but its
    direct callers:
    (1) no decorator on a housekeeping function (Python hands the new function to the decorator, which may call or
        keep it: Q's `@remember`);
    (2) the compiled dispatcher reads a housekeeping name from the module only as the direct callee of a call (`f(...)`)
        in a housekeeping body or the entry (stage code may not name one at all, S1-R5), never as a value (`x = f`,
        `map(f, xs)`, `def g(h=f)`, `return f`);
    (3) the module's own code binds each housekeeping name exactly once (its def) and never deletes it, so no second
        def, import, class or assignment of the name stands in for the exempt one; and never binds or deletes
        __name__, which decides whether the entry runs (Q's `__name__ = "__main__"`).
    Dynamic access to the namespace (globals, vars, locals, getattr, sys.modules, __dict__, __globals__, frames) is
    refused in stage code already: REFUSED_NAMES and REFUSED_ATTRS."""
    for st in tree.body:
        if isinstance(st, ast.FunctionDef) and st.name in housekeeping and st.decorator_list:
            return "run_all.py line " + str(st.decorator_list[0].lineno) + ": the housekeeping function " + st.name + \
                " has a decorator, which Python hands the function to while the dispatcher is imported"
    up = {}
    for node in ast.walk(tree):
        for child in ast.iter_child_nodes(node):
            up[child] = node
    callees = {(n.id, n.lineno, n.end_lineno, n.col_offset, n.end_col_offset) for n in ast.walk(tree)
               if isinstance(n, ast.Name) and n.id in housekeeping and isinstance(up.get(n), ast.Call)
               and up[n].func is n}
    for read in sorted(reads, key=repr):
        if read[0] in housekeeping and read not in callees:
            return "run_all.py line " + str(read[1]) + ": the compiled dispatcher reads the housekeeping function " + \
                read[0] + " other than as the direct callee of a call (a value can carry it to code this check " \
                "does not exempt)"
    for level in (0, 1):
        binds = {}
        for ins in dis.get_instructions(compile(source, "run_all.py", "exec", dont_inherit=True, optimize=level)):
            if ins.opname in MODULE_BINDS:
                binds.setdefault(ins.argval, []).append(ins.opname)
        if binds.get("__name__"):
            return "the dispatcher's top level binds or deletes __name__, which decides whether its command-line " \
                "entry runs"
        for name in sorted(housekeeping):
            if binds.get(name) != ["STORE_NAME"]:
                return "the dispatcher's top level binds the housekeeping name " + name + " other than once, by its " \
                    "def (" + ", ".join(binds.get(name, [])) + ")"
    return None


def dispatcher_refusal(source, housekeeping, root):
    """None if the stage code of the dispatcher whose bytes are `source` passes the check above; otherwise the first
    refusal, with its line. housekeeping: the names of the housekeeping functions (each a top-level function); root:
    the repository, whose package modules the imports are resolved against (card S1-R6)."""
    tree = ast.parse(source)
    defined = {st.name for st in tree.body if isinstance(st, ast.FunctionDef)}
    missing = sorted(set(housekeeping) - defined)
    if missing:
        return "the housekeeping functions " + ", ".join(missing) + " are not top-level functions of the dispatcher"
    cache = {}

    def names_of(dotted):
        if dotted not in cache:
            cache[dotted] = package_names(root, dotted)
        return cache[dotted]

    origins, bad = _imports(tree, names_of)
    if bad:
        return bad
    scopes = {}
    for name, line in sorted(_top_bound(tree).items()):
        if name in origins:
            return "run_all.py line " + str(line) + ": the imported name " + name + " is bound again"
    for node in ast.walk(tree):
        if isinstance(node, (ast.Global, ast.Nonlocal)):
            return "run_all.py line " + str(node.lineno) + ": a global or nonlocal statement, which could rebind a " \
                "name stage code reads"
        if isinstance(node, ast.TypeAlias) or _generic(node):
            return "run_all.py line " + str(node.lineno) + ": a generic parameter list or `type` statement (PEP 695), " \
                "whose names live in a scope this check does not follow"
    reads, local, paired, bad = _compiled_names(source)        # card S1-R10
    if bad:
        return bad
    attributes, positional, bad = _compiled_attributes(source)     # card S1-R13
    if bad:
        return bad
    placed, exempt, judged = set(), [], set()
    for st in tree.body:
        parts = [st]
        if _main_block(st):
            exempt.append(_span(st))
            continue
        if isinstance(st, ast.FunctionDef) and st.name in housekeeping:
            # card S1-R11: only a housekeeping function's body is exempt; its decorators, defaults and annotations
            # run when the dispatcher is imported, and are checked as stage code
            exempt.append(_body_span(st))
            parts = st.decorator_list + [st.args] + ([st.returns] if st.returns else [])
        top = not isinstance(st, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))
        if top and isinstance(st, (ast.Import, ast.ImportFrom)):
            continue                    # resolved above (_imports)
        up = {}
        for node in ast.walk(st):
            for child in ast.iter_child_nodes(node):
                up[child] = node
        for node in (n for part in parts for n in ast.walk(part)):
            if isinstance(node, (ast.Import, ast.ImportFrom)):
                return "run_all.py line " + str(node.lineno) + ": an import inside stage code, which is not followed"
            bad = _attribute_node_refusal(node, top, judged)        # card S1-R13: by family too, and patterns
            if bad:
                return bad
            if not isinstance(node, ast.Name):
                continue
            line = "run_all.py line " + str(node.lineno) + ": "
            origin = origins.get(node.id)
            where = ""
            if origin and origin[0] in ("module", "member"):
                scope = _local(node, up, scopes)
                key = (node.id, node.lineno, node.end_lineno, node.col_offset, node.end_col_offset)
                placed.add(key)
                if key in reads:        # card S1-R10: the compiler reads it from the module here
                    if scope is True:
                        where = " (Python reads it from the module here, though a scope around it binds " + \
                            node.id + " too)"
                    elif scope:
                        where = " (read in the body of class " + scope.name + ", which binds " + node.id + \
                            " too: until it does, the name there is the import)"
                elif key in local or scope is True or any(n == node.id and lo <= node.lineno <= hi
                                                          for n, lo, hi in paired):
                    # a local name that spells an import (stirling2's S) denotes the local; card S1-R10: the compiler
                    # decides where it compiled the name at its span; card S1-R11 (Codex Q's S1-R10 note 1): and,
                    # where it did not, a pair instruction of the code object around it naming it as a frame name
                    # (its second operand has no span of its own). Only then does the model decide: code Python
                    # leaves out, and names whose instruction sits at a span no judged name has (refused below)
                    origin = None
                elif scope:             # card S1-R7: a class body's read of a name it binds may be the import
                    where = " (read in the body of class " + scope.name + ", which binds " + node.id + " too: " \
                        "until it does, the name there is the import)"
            if node.id in housekeeping:
                return line + "stage code names the housekeeping function " + node.id
            if node.id in REFUSED_NAMES and not (top and node.id in TOP_NAMES):
                return line + "stage code uses the name " + node.id
            if origin and origin[0] == "member" and origin[2] in REFUSED_NAMES and not (top and origin[2] in TOP_NAMES):
                return line + "stage code uses the name " + node.id + ", which denotes " + origin[1] + "." + \
                    origin[2] + where
            if origin and origin[0] == "module":
                holder = up.get(node)
                if not (isinstance(holder, ast.Attribute) and holder.value is node):
                    return line + "stage code uses the module name " + node.id + " other than to read a name from " \
                        "it" + where
                names = names_of(origin[1])
                if names is None or _private(holder.attr) or holder.attr in names[1] or holder.attr not in names[0]:
                    return line + "stage code reads " + node.id + "." + holder.attr + ", which " + origin[1] + \
                        " does not define (or keeps private, or binds only by an import)" + where
            if origin and origin[0] == "standard":
                dotted = _chain(node, up)
                if dotted not in STAGE_CHAINS and not (top and dotted in TOP_CHAINS):
                    return line + "stage code reads " + dotted + ", which is not among the standard names it may read"
    bad = _escape_refusal(tree, source, housekeeping, reads)   # card S1-R12
    if bad:
        return bad
    # card S1-R13 (Codex Q's S1-R12 finding; Claude A's rule): the compiler's view of every attribute, whatever its
    # spelling, outside housekeeping bodies and the entry: a refused one only where the walk above allowed it (the
    # self-check's top-level reads), and no class pattern with positional subpatterns
    for span in sorted(positional, key=repr):
        first, last, col, end = span
        if None in span or not any(lo <= (first, col) and (last, end) <= hi for lo, hi in exempt):
            return "run_all.py line " + str(first) + ": the compiled dispatcher has a class pattern with positional " \
                "subpatterns, which read the attributes the class's __match_args__ names (a value this check does " \
                "not see)"
    for name, first, last, col, end in sorted(attributes, key=repr):
        if not _attribute_refused(name):
            continue
        if first is None or last is None or col is None or end is None:
            return "the compiled dispatcher reads the attribute " + name + " at a place Python does not give (its " \
                "source span), which this check cannot judge"
        if any(lo <= (first, col) and (last, end) <= hi for lo, hi in exempt):
            continue
        if (first, last, col, end) not in judged:
            return "run_all.py line " + str(first) + ": the compiled dispatcher reads the attribute " + name + \
                " at column " + str(col) + ", where this check allows no read of it"
    # card S1-R10: every module read of a name imported from the package, outside housekeeping, sits on a name judged
    # above; a read this check cannot place (no span, or a span no judged name has) is refused
    for name, first, last, col, end in sorted(reads, key=repr):
        origin = origins.get(name)
        if not origin or origin[0] not in ("module", "member"):
            continue
        if first is None or last is None or col is None or end is None:
            return "the compiled dispatcher reads the name " + name + " from the module at a place Python does not " \
                "give (its source span), which this check cannot judge"
        if any(lo <= (first, col) and (last, end) <= hi for lo, hi in exempt):
            continue
        if (name, first, last, col, end) not in placed:
            return "run_all.py line " + str(first) + ": the compiled dispatcher reads the name " + name + " from the " \
                "module at column " + str(col) + ", where this check places no read of it"
    return None
