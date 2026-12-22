"""Audit replay of record logs (SPEC 9.3; M4 of SkeinRev card 0040): a script, run in a fresh process as

    python -I -X pycache_prefix=skeinctl/replay.py/no-bytecode-cache skeinctl/replay.py LOG [LOG ...]

(one log per process for a replay that counts: each starts with nothing from another). It reads the bytes of the core
(skeinctl/core.py), of the TSP record kind (skeinctl/tsp_check.py) and of the one repository module that kind holds
(skeinlab/tspcheck.py), prints their SHA-256, and runs exactly those bytes: each is compiled from the bytes hashed and
run as its module, never imported from a file or a bytecode cache. The packages skeinctl and skeinlab are empty
stand-ins with no search path, so nothing else of the repository can be imported, and skeinlab's own loader
(skeinlab/__init__.py) is not run: tspcheck imports only the standard library.
Python's bytecode cache is dead from the start: the script refuses (exit status 2) unless the process was started with
-I and with -X pycache_prefix naming a path below a regular file, where no folder can exist (run_all.py uses such a
path), or an empty folder if -B is given too (without -B the imports before the check write bytecode into it, and the
check refuses); so the standard modules too are compiled from source. Before the first log, and again at the end, the
script refuses to go on if the process holds a module loaded from a repository file that is not one of the three, or
from a repository file whose name does not end in .py (exit status 2).

Then each log is replayed with core.replay into its own empty store and empty cache. A log is a file of ASCII text
whose every line ends with LF (SPEC 9.2); a file that is not is refused with L.bytes at line 1. One JSON line per log
is printed: the log's path and SHA-256, ok, the number of lines, the first line that fails and its label, the number
of records, and whether the header's code map names the bytes that ran (information only: a record's acceptance
never depends on it). The exit status is 0 if every log replays, 1 if one does not.

This script is for a fresh process: in a process that already holds skeinctl or skeinlab it refuses, and imported as
a module it runs nothing.
"""
import hashlib
import json
import os
import sys
import types

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILES = (("skeinlab.tspcheck", "skeinlab/tspcheck.py"), ("skeinctl.core", "skeinctl/core.py"),
         ("skeinctl.tsp_check", "skeinctl/tsp_check.py"))


def _under_root(path):
    p = os.path.normcase(os.path.abspath(path))
    r = os.path.normcase(ROOT)
    return p == r or p.startswith(r + os.sep)


def foreign_modules(ran):
    """The modules of this process loaded from a repository file other than the ones run here (and this script),
    or from a repository file whose name does not end in .py."""
    own = {os.path.normcase(os.path.join(ROOT, rel)) for _, rel in FILES}
    own.add(os.path.normcase(os.path.abspath(__file__)))
    bad = []
    for name, mod in list(sys.modules.items()):
        paths = [getattr(mod, "__file__", None)]
        spec = getattr(mod, "__spec__", None)
        if spec is not None:
            paths.append(getattr(spec, "origin", None))
        cached = getattr(mod, "__cached__", None)       # the cache path a standard module would use: under the
        if type(cached) is str and os.path.exists(cached):      # prefix inside this file, so it never exists
            paths.append(cached)
        for p in paths:
            if type(p) is not str or not os.path.isabs(p) or not _under_root(p):    # "built-in", "frozen": no file
                continue
            if not p.endswith(".py") or os.path.normcase(os.path.abspath(p)) not in own or name not in ran + ["__main__"]:
                bad.append((name, p))
    return bad


def load():
    """Run the three files from the bytes hashed. Returns ({relative path: SHA-256}, the record kind)."""
    hashes, ran = {}, []
    for pkg in ("skeinlab", "skeinctl"):
        stub = types.ModuleType(pkg)
        stub.__path__ = []                              # a package with no search path: no submodule can be found
        stub.__package__ = pkg
        sys.modules[pkg] = stub
    for name, rel in FILES:
        path = os.path.join(ROOT, rel)
        with open(path, "rb") as f:
            data = f.read()
        hashes[rel] = hashlib.sha256(data).hexdigest()
        mod = types.ModuleType(name)
        mod.__file__ = path
        mod.__package__ = name.rpartition(".")[0]
        sys.modules[name] = mod
        setattr(sys.modules[mod.__package__], name.rpartition(".")[2], mod)
        exec(compile(data, path, "exec", dont_inherit=True), mod.__dict__)
        ran.append(name)
    return hashes, ran, sys.modules["skeinctl.tsp_check"].KIND


def read_log(path):
    """The lines of a log file without their line ends, or None if it is not ASCII text whose lines all end in LF."""
    with open(path, "rb") as f:
        data = f.read()
    try:
        text = data.decode("ascii")
    except UnicodeDecodeError:
        return data, None
    if not text.endswith("\n"):
        return data, None
    return data, text[:-1].split("\n")


def no_cache_folder(prefix):
    """True iff the bytecode cache folder `prefix` cannot hold a file another run left: a path below a regular file
    (no folder can exist there), or an existing folder with nothing in it."""
    if type(prefix) is not str:
        return False
    p = os.path.abspath(prefix)
    if os.path.isdir(p):
        return not os.listdir(p)
    while True:
        if os.path.isfile(p):
            return True
        parent = os.path.dirname(p)
        if parent == p or os.path.isdir(p):
            return False
        p = parent


def main(paths):
    sys.dont_write_bytecode = True
    if not sys.flags.isolated or not no_cache_folder(sys.pycache_prefix):
        print(json.dumps({"refused": "start this script as SPEC 9.3 says: python -I -X pycache_prefix=PATH, PATH below "
                                     "a regular file, or an empty folder with -B"}))
        return 2
    if "skeinctl" in sys.modules or "skeinlab" in sys.modules:
        print(json.dumps({"refused": "the process already holds skeinctl or skeinlab: run this script alone"}))
        return 2
    hashes, ran, kind = load()
    core = sys.modules["skeinctl.core"]
    print(json.dumps({"ran": hashes, "script": hashlib.sha256(_OWN).hexdigest(), "modules": sorted(sys.modules)},
                     sort_keys=True))
    bad = foreign_modules(ran)
    if bad:
        print(json.dumps({"refused": "repository modules not run from hashed bytes", "modules": bad}))
        return 2
    status = 0
    for path in paths:
        data, lines = read_log(path)
        row = {"log": path, "sha256": hashlib.sha256(data).hexdigest()}
        if lines is None:
            row.update(ok=False, lines=0, line=1, label="L.bytes", records=0, code_matches=None)
        else:
            res = core.replay(lines, [kind])
            code = None
            try:
                head = core.parse(lines[0])
                code = head["header"]["code"] == hashes if type(head) is dict and "header" in head else None
            except (KeyError, TypeError, ValueError, RecursionError):
                code = None
            row.update(ok=res["ok"], lines=len(lines), line=res["line"], label=res["label"],
                       records=len(res["store"]), code_matches=code)
        print(json.dumps(row, sort_keys=True))
        if not row["ok"]:
            status = 1
    bad = foreign_modules(ran)
    if bad:
        print(json.dumps({"refused": "repository modules not run from hashed bytes", "modules": bad}))
        return 2
    return status


with open(__file__, "rb") as _f:
    _OWN = _f.read()
SELF_CHECKED = sys._getframe(0).f_code == compile(_OWN, __file__, "exec", dont_inherit=True)

if __name__ == "__main__":
    if not SELF_CHECKED:
        print(json.dumps({"refused": "the code Python ran is not the code this file's bytes compile to"}))
        sys.exit(2)
    sys.exit(main(sys.argv[1:]))
