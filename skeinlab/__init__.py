"""SkeinLab prototype, Track A (gluing algebras).

Vocabulary used across the package (defined once here, in mathematical words):

- boundaried graph: a finite simple graph on vertices 0..n-1 whose first k vertices are
  labelled 1..k (the boundary); the rest are unlabelled (the interior).
- gluing: disjoint union of two boundaried graphs with the same k, then identifying boundary
  vertex i of one with boundary vertex i of the other; the result is a multigraph (parallel
  edges are kept, never merged) whose boundary labels are then forgotten.
- census: a finite list of boundaried graphs, one per isomorphism class (isomorphisms fix
  every boundary label), with a record of how it was produced.
- table: for a graph parameter f and a census C, the square matrix T[G][H] = f(glue(G, H)).
- claim: a JSON record of a statement, its scope, its kind and its evidence (PLAN.md section 5).

No module here uses floating point; tests/test_float_guard.py enforces it.

Loading (card S1-R3, finding R2-F1). The snapshot of a process is a map from each file of this package folder that
the process has read to the bytes it read, each file read at most once. Importing this package installs a module
finder for its modules: skeinlab.m is compiled from the snapshot bytes of skeinlab/m.py and run, never from a cache
and never from a second read. A stage's code version (util.stage_code_version) and a lemma's source binding
(stagekit.source_digest) read the same snapshot (source_bytes, source_lines), so the bytes hashed are the bytes that
ran, even if a file is saved while a run is going. Python reads this file itself; the file then reads its own bytes
into the snapshot and checks that the code Python ran equals the code those bytes compile to (SELF_CHECKED).

Card S1-R4 (nit R3-N1): the dispatcher run_all.py, the one project file outside this folder that runs, keeps its bytes
in the snapshot too (keep_source) and checks its own code against them the same way. Card S1-R4 (finding R3-F4): the
loader counts the module bodies it is running (importing), so util.read_bytes can tell a read made at import time,
which may set a module's constants, from a read made later.
"""
import os
import sys

_PKG = os.path.dirname(os.path.abspath(__file__))
_SNAPSHOT = {}
_RUNNING = [0]          # module bodies the loader is running now (nested imports count once each)


def _key(path):
    return os.path.normcase(os.path.abspath(path))


def source_bytes(path):
    """The bytes of the file at `path`. For a file directly in this package folder, or one kept by keep_source: the
    bytes this process first read from it (read now if it has not been read). For any other file: read now, not
    kept."""
    key = _key(path)
    if key not in _SNAPSHOT:
        with open(path, "rb") as fh:
            data = fh.read()
        if os.path.dirname(key) != _key(_PKG):
            return data
        _SNAPSHOT[key] = data
    return _SNAPSHOT[key]


def keep_source(path):
    """Card S1-R4: the bytes of a code file outside this folder (the dispatcher run_all.py), read once and kept in the
    snapshot, so that the code version hashes the bytes the dispatcher checked against the code Python ran."""
    key = _key(path)
    if key not in _SNAPSHOT:
        with open(path, "rb") as fh:
            _SNAPSHOT[key] = fh.read()
    return _SNAPSHOT[key]


def importing():
    """Card S1-R4 (finding R3-F4): True while the package's loader is running a module body."""
    return _RUNNING[0] > 0


def snapshot_files():
    """Card S1-R4: the files whose bytes this process has kept (normalised absolute paths), sorted."""
    return sorted(_SNAPSHOT)


def changed_since_kept():
    """Card S1-R4 (outside design review, Bazel's concurrent-change guard): the first kept file whose bytes on disk now
    differ from the bytes this process kept (or that no longer exists), else None. A run asks this before it writes
    its results, so that it never publishes results for code that is no longer on disk."""
    for key in sorted(_SNAPSHOT):
        try:
            with open(key, "rb") as fh:
                if fh.read() != _SNAPSHOT[key]:
                    return key
        except OSError:
            return key
    return None


def source_lines(path):
    """The lines of a package file as this process ran them, decoded as Python's linecache decodes a file (UTF-8, a
    leading byte-order mark dropped, line ends read as LF, a last line given its LF), or None if `path` is not a
    package file in the snapshot."""
    data = _SNAPSHOT.get(_key(path))
    if data is None:
        return None
    text = data.decode("utf-8-sig").replace("\r\n", "\n").replace("\r", "\n")
    pieces = text.split("\n")
    lines = [p + "\n" for p in pieces]
    if pieces[-1] == "":
        lines.pop()
    return lines


class _Loader:
    """The module finder and loader for skeinlab.m (card S1-R3): the module is run from the snapshot bytes of
    skeinlab/m.py, the file with exactly that name in this package folder. Any other name, or a name with no such file,
    is left to Python's own finders (and run_all's origin check then refuses the module)."""

    def __init__(self):
        self.skeinlab_snapshot_folder = _key(_PKG)

    def find_spec(self, fullname, path, target=None):
        parent, _, leaf = fullname.rpartition(".")
        if parent != __name__ or not path or [_key(p) for p in path] != [_key(_PKG)]:
            return None
        if leaf + ".py" not in os.listdir(_PKG):
            return None
        spec = type(__spec__)(fullname, self, origin=os.path.join(_PKG, leaf + ".py"))
        spec.has_location = True
        return spec

    def create_module(self, spec):
        return None

    def exec_module(self, module):
        origin = module.__spec__.origin
        code = compile(source_bytes(origin), origin, "exec", dont_inherit=True)
        _RUNNING[0] += 1
        try:
            exec(code, module.__dict__)
        finally:
            _RUNNING[0] -= 1

    def source_lines(self, path):
        """source_lines for a module this loader ran (stagekit.source_digest asks the loader of a followed object's
        module, so a copy of the package under another name or folder binds its own snapshot)."""
        return source_lines(path)


# one finder per package folder: a fresh import of this package (tests do this) replaces its own earlier finder only
sys.meta_path[:] = [f for f in sys.meta_path if getattr(f, "skeinlab_snapshot_folder", None) != _key(_PKG)]
sys.meta_path.insert(0, _Loader())
SELF_CHECKED = sys._getframe(0).f_code == compile(source_bytes(__file__), __file__, "exec", dont_inherit=True)
