"""Read-only records (card 0024), moved unchanged from skeinctl/core.py by card 0003 of Claude SkeinB2: the record
core keeps texts and needs none of this, and the harness still hands controllers and proposers read-only copies.
"""
import copy

from skeinlab.util import check_no_floats


# ---------------------------------------------------------------------------------------------------------
# Read-only records (card 0024). A record here is a JSON value: a dict with string keys, a list, a tuple, a
# string, an integer, a boolean or None. A read-only record turns a plain write into a TypeError at once. It is not
# a boundary (card 0026, SkeinRev card 0037 F1): code written in C writes a dict or a list directly, without calling
# its methods, and nothing raises. heapq's functions do so to a list, eval(text, record) to a dict, and any base-class
# call such as list.append(record, x) to either. So trusted code never hands out an object it will read again: a
# controller or a proposer gets its own copy (read_only with anew=True), and what comes back is copied when received.

def _refuse_change(self, *args, **kwargs):
    raise TypeError("a stored record is read-only (card 0024): copy it to change it")


def _held(v):
    """True iff a read-only record may hold v: a read-only record, a string, an integer (a boolean is one), None,
    or a tuple of such values."""
    if v is None or isinstance(v, (ReadOnlyDict, ReadOnlyList, str, int)):
        return True
    return type(v) is tuple and all(_held(w) for w in v)


class ReadOnlyDict(dict):
    """A dict whose every changing method refuses, and each of whose values is read-only too: a value that is not
    (a plain list or dict, say) is refused when the record is made (TypeError), so a record made directly, not by
    read_only, cannot share a changeable value (SkeinRev card 0035, T1), and a second __init__ call changes nothing.
    It is equal to the plain dict with the same items and has the same canonical JSON; copy.copy and copy.deepcopy
    give back a plain dict (deepcopy: of plain values), which the caller may change."""
    __slots__ = ()
    __setitem__ = __delitem__ = __ior__ = clear = pop = popitem = setdefault = update = _refuse_change

    def __new__(cls, items=()):
        self = dict.__new__(cls)
        dict.update(self, items)
        if not all(_held(v) for v in dict.values(self)):
            raise TypeError("a read-only record holds only read-only values (card 0024): make it with read_only")
        return self

    def __init__(self, *args, **kwargs):                # dict.__init__ would add the items again, in place
        pass

    def __copy__(self):
        return dict(self)

    def __deepcopy__(self, memo):
        return {k: copy.deepcopy(v, memo) for k, v in self.items()}

    def __reduce__(self):
        return dict, (dict(self),)


class ReadOnlyList(list):
    """A list whose every changing method refuses; otherwise as ReadOnlyDict."""
    __slots__ = ()
    __setitem__ = __delitem__ = __iadd__ = __imul__ = _refuse_change
    append = extend = insert = pop = remove = clear = sort = reverse = _refuse_change

    def __new__(cls, items=()):
        self = list.__new__(cls)
        list.extend(self, items)
        if not all(_held(v) for v in self):
            raise TypeError("a read-only record holds only read-only values (card 0024): make it with read_only")
        return self

    def __init__(self, *args, **kwargs):                # list.__init__ would empty the list and refill it from the
        pass                                            # items, which __new__ has used up: it must not run

    def __copy__(self):
        return list(self)

    def __deepcopy__(self, memo):
        return [copy.deepcopy(v, memo) for v in self]

    def __reduce__(self):
        return list, (list(self),)


def read_only(x, anew=False):
    """x as a read-only record: dicts and lists become ReadOnlyDict and ReadOnlyList, recursively; a tuple keeps its
    type with read-only items; strings, integers, booleans and None are kept. A part of x that is already a read-only
    record is returned as it is, so it stays shared with x; with anew=True every dict and list is made again, at every
    depth, and a string or integer of a subclass (which may answer == as it likes) becomes the plain one its JSON text
    shows, so the result shares with x nothing that any code can write (card 0026). Anything else is refused as
    canonical JSON refuses it (skeinlab.util.check_no_floats: FloatRefused for a float, TypeError for any other type)."""
    if not anew and isinstance(x, (ReadOnlyDict, ReadOnlyList)):
        return x
    if isinstance(x, dict):
        return ReadOnlyDict((k if type(k) is str else read_only(k, anew), read_only(v, anew)) for k, v in x.items())
    if isinstance(x, list):
        return ReadOnlyList(read_only(v, anew) for v in x)
    if isinstance(x, tuple):
        return tuple(read_only(v, anew) for v in x)
    check_no_floats(x)
    if anew and not (x is None or type(x) in (str, int, bool)):
        return str.__str__(x) if isinstance(x, str) else int.__int__(x)
    return x
