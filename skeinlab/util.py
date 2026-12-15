"""Canonical JSON, hashing and float-free loading.

canonical JSON: json.dumps with sorted keys, separators (",", ":") and ensure_ascii=False,
applied only to values built from dict, list, str, int, bool and None. Floats are refused on
the way out (check_no_floats) and on the way in (loads_strict raises on any float literal,
NaN or Infinity).
"""
import hashlib
import json
import os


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


def write_text(path, text):
    """Write UTF-8 text with LF line endings."""
    parent = os.path.dirname(path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)


def file_sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def qdiv(a, b):
    """Exact quotient of two Fractions/ints as a Fraction, without the '/' operator."""
    from fractions import Fraction
    b = Fraction(b)
    if b == 0:
        raise ZeroDivisionError("qdiv by zero")
    return Fraction(a) * Fraction(b.denominator, b.numerator)


def code_version(root):
    """SHA-256 over the sorted source files of the package and run_all.py (path + bytes)."""
    h = hashlib.sha256()
    files = [os.path.join(root, "run_all.py")]
    pkg = os.path.join(root, "skeinlab")
    for name in sorted(os.listdir(pkg)):
        if name.endswith(".py"):
            files.append(os.path.join(pkg, name))
    for path in files:
        rel = os.path.relpath(path, root).replace("\\", "/")
        h.update(rel.encode("utf-8") + b"\0")
        with open(path, "rb") as fh:
            h.update(fh.read().replace(b"\r\n", b"\n"))
        h.update(b"\0")
    return h.hexdigest()
