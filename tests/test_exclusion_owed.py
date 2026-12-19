"""Card 0014: the tests the reviews of Dot cards 0012 to 0016 asked for, beyond the tests those cards deliver.

Each case is an input on which the delivered checker and at least one weakened checker answer differently, so the case
fails on that weakening and passes on the delivered checker. Its name says which weakening it stops, and where that
weakening comes from: a list in the SkeinRev review, a refusal of the checker deleted, or one place in the source
changed. The sweep and the weakenings that no input separates are in INTEGRATE.md of
2026-12-19-CLAUDE-MATH-SKEINLAB-TRACKB-INTEGRATE.

A case is (name, function, arguments, answer): an answer that is a string is the refusal tag the checker must raise,
and any other answer is the value it must return. The matrices are complete, symmetric and zero on the diagonal; `put`
changes cells of one, both ways round, and `row` replaces a whole row, so that a malformed input reads as the edit it
is. `key` is the matrix binding a pipeline certificate carries.
"""
import json
import unittest
from fractions import Fraction
from itertools import permutations

from skeinlab import exchange_check, wider_exchange_check, one_obligation_check, forced_bounds_check, pipeline_check

key = pipeline_check.matrix_id
CHECKERS = (exchange_check, wider_exchange_check, one_obligation_check, forced_bounds_check, pipeline_check)
# A certificate the pipeline passes on is refused by the checker it belongs to, so a case names the tag, not the class.
REFUSED = tuple({x for m in CHECKERS for x in vars(m).values()
                 if type(x) is type and issubclass(x, ValueError) and x.__name__.endswith("Refused")})


def inexact(x):
    """The float of the same value: a cost or a bound that is no exact number."""
    return json.loads("%d.0" % x)


def put(c, *edits):
    """The matrix c with each (i, j, value) set at (i, j) alone, so that one-sided edits stay one-sided."""
    d = [list(r) for r in c]
    for i, j, v in edits:
        d[i][j] = v
    return tuple(map(tuple, d))


def row(c, i, r):
    """The matrix c with row i replaced, which may make it no matrix at all."""
    return c[:i] + (r,) + c[i + 1:]

A = (
    ((0, 5, 2, 2), (5, 0, 5, 3), (2, 5, 0, 2), (2, 3, 2, 0)),
    ((0, 3, 2, 2), (3, 0, 5, 3), (2, 5, 0, 2), (2, 3, 2, 0)),
    ((0, 4, 2, 2), (4, 0, 5, 3), (2, 5, 0, 2), (2, 3, 2, 0)),
    ((0, 2, 2, 3, 1), (2, 0, 1, 3, 3), (2, 1, 0, 2, 2), (3, 3, 2, 0, 2), (1, 3, 2, 2, 0)),
    ((0, 3, 3, 3, 2), (3, 0, 2, 4, 2), (3, 2, 0, 5, 4), (3, 4, 5, 0, 5), (2, 2, 4, 5, 0)),
    ((0, 2, 1, 1, 2), (2, 0, 1, 3, 3), (1, 1, 0, 3, 2), (1, 3, 3, 0, 2), (2, 3, 2, 2, 0)),
    ((0, 1, 4, 3, 3), (1, 0, 1, 4, 3), (4, 1, 0, 1, 2), (3, 4, 1, 0, 3), (3, 3, 2, 3, 0)),
    ((0, 3, 1, 1, 2), (3, 0, 1, 2, 1), (1, 1, 0, 1, 2), (1, 2, 1, 0, 4), (2, 1, 2, 4, 0)),
    ((0, 1, 3, 2, 2), (1, 0, 2, 1, 3), (3, 2, 0, 1, 1), (2, 1, 1, 0, 1), (2, 3, 1, 1, 0)),
    ((0, 3, 3, 3, 2), (3, 0, 1, 1, 3), (3, 1, 0, 3, 3), (3, 1, 3, 0, 2), (2, 3, 3, 2, 0)),
    ((0, 1, 3, 1, 3), (1, 0, 2, 1, 3), (3, 2, 0, 1, 2), (1, 1, 1, 0, 1), (3, 3, 2, 1, 0)),
    ((0, 3, 1, 1, 3), (3, 0, 1, 3, 3), (1, 1, 0, 1, 3), (1, 3, 1, 0, 1), (3, 3, 3, 1, 0)),
    ((0, 1, 3, 1, 1), (1, 0, 4, 4, 2), (3, 4, 0, 1, 3), (1, 4, 1, 0, 1), (1, 2, 3, 1, 0)),
    ((0, 2, 3, 2, 3), (2, 0, 5, 7, 6), (3, 5, 0, 2, 5), (2, 7, 2, 0, 6), (3, 6, 5, 6, 0)),
    ((0, 1, 3, 4, 2), (1, 0, 3, 4, 4), (3, 3, 0, 3, 2), (4, 4, 3, 0, 3), (2, 4, 2, 3, 0)),
    ((0, 5, 7, 3, 6), (5, 0, 4, 3, 2), (7, 4, 0, 1, 3), (3, 3, 1, 0, 4), (6, 2, 3, 4, 0)),
    ((0, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3), (3, 0, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3), (3, 3, 0, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3), (3, 3, 3, 0, 3, 3, 3, 3, 3, 3, 3, 3, 3), (3, 3, 3, 3, 0, 3, 3, 3, 3, 3, 3, 3, 3), (3, 3, 3, 3, 3, 0, 3, 3, 3, 3, 3, 3, 3), (3, 3, 3, 3, 3, 3, 0, 3, 3, 3, 3, 3, 3), (3, 3, 3, 3, 3, 3, 3, 0, 3, 3, 3, 3, 3), (3, 3, 3, 3, 3, 3, 3, 3, 0, 3, 3, 3, 3), (3, 3, 3, 3, 3, 3, 3, 3, 3, 0, 3, 3, 3), (3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 0, 3, 3), (3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 0, 3), (3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 0)),
    ((0, 3, 3, 3, 3), (3, 0, 3, 3, 3), (3, 3, 0, 3, 3), (3, 3, 3, 0, 1), (3, 3, 3, 1, 0)),
    ((0, 4, 4, 1, 4), (4, 0, 2, 4, 3), (4, 2, 0, 2, 2), (1, 4, 2, 0, 3), (4, 3, 2, 3, 0)),
    ((0, 1, 1, 3, 1), (1, 0, 1, 2, 2), (1, 1, 0, 1, 1), (3, 2, 1, 0, 3), (1, 2, 1, 3, 0)),
    ((0, 2, 4, 3, 3), (2, 0, 2, 2, 3), (4, 2, 0, 1, 3), (3, 2, 1, 0, 1), (3, 3, 3, 1, 0)),
    ((0, 7, 3, 4, 4), (7, 0, 5, 7, 3), (3, 5, 0, 1, 4), (4, 7, 1, 0, 3), (4, 3, 4, 3, 0)),
    ((0, 3, 1, 2, 2), (3, 0, 1, 2, 1), (1, 1, 0, 3, 1), (2, 2, 3, 0, 2), (2, 1, 1, 2, 0)),
    ((0, 3, 3), (3, 0, 3), (3, 3, 0)),
    ((0, 6, 4, 5, 4), (6, 0, 3, 5, 1), (4, 3, 0, 3, 7), (5, 5, 3, 0, 2), (4, 1, 7, 2, 0)),
    ((0, 3, 3, 3, 3), (3, 0, 1, 2, 3), (3, 1, 0, 2, 2), (3, 2, 2, 0, 3), (3, 3, 2, 3, 0)),
    ((0, 3, 1, 3, 1), (3, 0, 1, 1, 2), (1, 1, 0, 2, 1), (3, 1, 2, 0, 1), (1, 2, 1, 1, 0)),
    ((0, 1, 1, 1, 3), (1, 0, 2, 3, 2), (1, 2, 0, 1, 2), (1, 3, 1, 0, 3), (3, 2, 2, 3, 0)),
    ((0, 3, 1, 2, 3), (3, 0, 3, 3, 1), (1, 3, 0, 1, 1), (2, 3, 1, 0, 2), (3, 1, 1, 2, 0)),
    ((0, 2, 3, 3, 2), (2, 0, 2, 2, 3), (3, 2, 0, 3, 1), (3, 2, 3, 0, 2), (2, 3, 1, 2, 0)),
    ((0, 2, 3, 2, 2), (2, 0, 1, 3, 3), (3, 1, 0, 3, 3), (2, 3, 3, 0, 2), (2, 3, 3, 2, 0)),
    ((0, 1, 6, 2, 5), (1, 0, 5, 3, 6), (6, 5, 0, 6, 7), (2, 3, 6, 0, 7), (5, 6, 7, 7, 0)),
    ((0, 4, 4, 2, 3), (4, 0, 3, 3, 2), (4, 3, 0, 4, 2), (2, 3, 4, 0, 2), (3, 2, 2, 2, 0)),
    ((0, 6, 3, 7, 2), (6, 0, 4, 3, 7), (3, 4, 0, 4, 7), (7, 3, 4, 0, 2), (2, 7, 7, 2, 0)),
    ((0, 2, 3, 3, 3), (2, 0, 1, 3, 2), (3, 1, 0, 3, 2), (3, 3, 3, 0, 2), (3, 2, 2, 2, 0)),
    ((0, 6, 5, 4, 3), (6, 0, 6, 6, 3), (5, 6, 0, 4, 5), (4, 6, 4, 0, 7), (3, 3, 5, 7, 0)),
    ((0, 3, 3, 2, 2, 1), (3, 0, 1, 3, 3, 3), (3, 1, 0, 2, 2, 1), (2, 3, 2, 0, 1, 2), (2, 3, 2, 1, 0, 1), (1, 3, 1, 2, 1, 0)),
    ((0, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3), (3, 0, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3), (3, 3, 0, 4, 4, 4, 4, 4, 4, 4, 4, 4), (3, 3, 4, 0, 4, 4, 4, 4, 4, 4, 4, 4), (3, 3, 4, 4, 0, 4, 4, 4, 4, 4, 4, 4), (3, 3, 4, 4, 4, 0, 4, 4, 4, 4, 4, 4), (3, 3, 4, 4, 4, 4, 0, 4, 4, 4, 4, 4), (3, 3, 4, 4, 4, 4, 4, 0, 4, 4, 4, 4), (3, 3, 4, 4, 4, 4, 4, 4, 0, 4, 4, 4), (3, 3, 4, 4, 4, 4, 4, 4, 4, 0, 4, 4), (3, 3, 4, 4, 4, 4, 4, 4, 4, 4, 0, 4), (3, 3, 4, 4, 4, 4, 4, 4, 4, 4, 4, 0)),
    ((0, 1, 3, 3, 3), (1, 0, 2, 2, 2), (3, 2, 0, 3, 1), (3, 2, 3, 0, 2), (3, 2, 1, 2, 0)),
    ((0, 3, 2, 1, 2), (3, 0, 2, 3, 2), (2, 2, 0, 3, 3), (1, 3, 3, 0, 2), (2, 2, 3, 2, 0)),
    ((0, 1, 3, 1, 3), (1, 0, 2, 3, 1), (3, 2, 0, 1, 2), (1, 3, 1, 0, 1), (3, 1, 2, 1, 0)),
    ((0, 4, 3, 3, 2), (4, 0, 2, 2, 4), (3, 2, 0, 2, 2), (3, 2, 2, 0, 1), (2, 4, 2, 1, 0)),
    ((0, 1, 1, 1, 1), (1, 0, 2, 1, 1), (1, 2, 0, 2, 2), (1, 1, 2, 0, 1), (1, 1, 2, 1, 0)),
    ((0, 2, 1, 1, 2), (2, 0, 1, 2, 2), (1, 1, 0, 1, 1), (1, 2, 1, 0, 1), (2, 2, 1, 1, 0)),
    ((0, 4, 3, 2, 1), (4, 0, 2, 3, 2), (3, 2, 0, 2, 2), (2, 3, 2, 0, 3), (1, 2, 2, 3, 0)),
    ((0, 1, 4, 2), (1, 0, 1, 4), (4, 1, 0, 1), (2, 4, 1, 0)),
    ((0, 2, 2, 1), (2, 0, 1, 1), (2, 1, 0, 2), (1, 1, 2, 0)),
    ((0, 6, 7, 3, 2), (6, 0, 6, 5, 2), (7, 6, 0, 5, 2), (3, 5, 5, 0, 1), (2, 2, 2, 1, 0)),
    ((0, 3, 1, 3, 3), (3, 0, 2, 1, 1), (1, 2, 0, 3, 3), (3, 1, 3, 0, 2), (3, 1, 3, 2, 0)),
    ((0, 1, 3, 3, 1), (1, 0, 3, 1, 2), (3, 3, 0, 1, 2), (3, 1, 1, 0, 2), (1, 2, 2, 2, 0)),
    ((0, 1, 4, 1, 4), (1, 0, 2, 2, 4), (4, 2, 0, 1, 2), (1, 2, 1, 0, 3), (4, 4, 2, 3, 0)),
    ((0, 7, 2, 4), (7, 0, 1, 7), (2, 1, 0, 4), (4, 7, 4, 0)),
    ((0, 7, 3, 2, 2), (7, 0, 3, 4, 2), (3, 3, 0, 4, 1), (2, 4, 4, 0, 5), (2, 2, 1, 5, 0)),
    ((0, 2, 2, 2, 1), (2, 0, 1, 2, 1), (2, 1, 0, 2, 2), (2, 2, 2, 0, 2), (1, 1, 2, 2, 0)),
    ((0, 2, 3, 1, 3), (2, 0, 3, 4, 2), (3, 3, 0, 4, 2), (1, 4, 4, 0, 1), (3, 2, 2, 1, 0)),
    ((0, 7, 1, 6, 5), (7, 0, 2, 4, 6), (1, 2, 0, 1, 1), (6, 4, 1, 0, 1), (5, 6, 1, 1, 0)),
    ((0, 2, 1, 2, 2), (2, 0, 1, 3, 2), (1, 1, 0, 2, 1), (2, 3, 2, 0, 2), (2, 2, 1, 2, 0)),
    ((0, 1, 1, 2, 1), (1, 0, 1, 1, 2), (1, 1, 0, 2, 2), (2, 1, 2, 0, 1), (1, 2, 2, 1, 0)),
    ((0, 1, 5, 7, 2), (1, 0, 6, 6, 4), (5, 6, 0, 2, 7), (7, 6, 2, 0, 7), (2, 4, 7, 7, 0)),
    ((0, 6, 1, 1, 3), (6, 0, 6, 7, 3), (1, 6, 0, 2, 4), (1, 7, 2, 0, 4), (3, 3, 4, 4, 0)),
    ((0, 5, 2, 7, 4), (5, 0, 4, 7, 5), (2, 4, 0, 1, 2), (7, 7, 1, 0, 5), (4, 5, 2, 5, 0)),
    ((0, 2, 7, 4, 6), (2, 0, 3, 4, 2), (7, 3, 0, 2, 1), (4, 4, 2, 0, 7), (6, 2, 1, 7, 0)),
    ((0, 1, 1, 2, 1), (1, 0, 2, 1, 2), (1, 2, 0, 1, 2), (2, 1, 1, 0, 2), (1, 2, 2, 2, 0)),
    ((0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1), (1, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1), (1, 1, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1), (1, 1, 1, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1), (1, 1, 1, 1, 0, 1, 1, 1, 1, 1, 1, 1, 1), (1, 1, 1, 1, 1, 0, 1, 1, 1, 1, 1, 1, 1), (1, 1, 1, 1, 1, 1, 0, 1, 1, 1, 1, 1, 1), (1, 1, 1, 1, 1, 1, 1, 0, 1, 1, 1, 1, 1), (1, 1, 1, 1, 1, 1, 1, 1, 0, 1, 1, 1, 1), (1, 1, 1, 1, 1, 1, 1, 1, 1, 0, 1, 1, 1), (1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 0, 1, 1), (1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 0, 1), (1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 0)),
    ((0, 9, 1), (9, 0, 1), (1, 1, 0)),
    ((0, 1, 2, 2), (1, 0, 3, 3), (2, 3, 0, 2), (2, 3, 2, 0)),
    ((0, 2, 2, 2), (2, 0, 2, 1), (2, 2, 0, 2), (2, 1, 2, 0)),
    ((0, 1, 4, 4, 3), (1, 0, 4, 2, 3), (4, 4, 0, 1, 2), (4, 2, 1, 0, 2), (3, 3, 2, 2, 0)),
    ((0, 3, 2, 4, 5), (3, 0, 3, 2, 2), (2, 3, 0, 7, 1), (4, 2, 7, 0, 3), (5, 2, 1, 3, 0)),
    ((0, 2, 7, 2), (2, 0, 5, 2), (7, 5, 0, 6), (2, 2, 6, 0)),
    ((0, 3, 1, 2), (3, 0, 2, 3), (1, 2, 0, 4), (2, 3, 4, 0)),
    ((0, 2, 2, 3, 4), (2, 0, 4, 2, 1), (2, 4, 0, 2, 4), (3, 2, 2, 0, 3), (4, 1, 4, 3, 0)),
    ((0, 1, 2, 2, 1), (1, 0, 1, 2, 1), (2, 1, 0, 2, 1), (2, 2, 2, 0, 1), (1, 1, 1, 1, 0)),
    ((0, 2, 3, 1, 2), (2, 0, 1, 4, 1), (3, 1, 0, 3, 2), (1, 4, 3, 0, 3), (2, 1, 2, 3, 0)),
    ((0, 4, 1, 1, 1), (4, 0, 4, 1, 1), (1, 4, 0, 2, 3), (1, 1, 2, 0, 3), (1, 1, 3, 3, 0)),
    ((0, 2, 1, 4, 2), (2, 0, 1, 2, 1), (1, 1, 0, 4, 4), (4, 2, 4, 0, 1), (2, 1, 4, 1, 0)),
    ((0, 1, 3, 4, 4), (1, 0, 1, 1, 2), (3, 1, 0, 2, 2), (4, 1, 2, 0, 3), (4, 2, 2, 3, 0)),
    ((0, 2, 2, 3, 2), (2, 0, 1, 2, 3), (2, 1, 0, 3, 2), (3, 2, 3, 0, 2), (2, 3, 2, 2, 0)),
    ((0, 1, 2, 2, 4), (1, 0, 4, 1, 2), (2, 4, 0, 3, 1), (2, 1, 3, 0, 2), (4, 2, 1, 2, 0)),
    ((0, 6, 6, 3, 6), (6, 0, 1, 4, 4), (6, 1, 0, 1, 3), (3, 4, 1, 0, 3), (6, 4, 3, 3, 0)),
    ((0, 2, 1, 3, 3), (2, 0, 2, 2, 1), (1, 2, 0, 1, 3), (3, 2, 1, 0, 1), (3, 1, 3, 1, 0)),
    ((0, 4, 3, 1, 2), (4, 0, 3, 1, 1), (3, 3, 0, 4, 1), (1, 1, 4, 0, 1), (2, 1, 1, 1, 0)),
    ((0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1), (1, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1), (1, 1, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1), (1, 1, 1, 0, 1, 1, 1, 1, 1, 1, 1, 1), (1, 1, 1, 1, 0, 1, 1, 1, 1, 1, 1, 1), (1, 1, 1, 1, 1, 0, 1, 1, 1, 1, 1, 1), (1, 1, 1, 1, 1, 1, 0, 1, 1, 1, 1, 1), (1, 1, 1, 1, 1, 1, 1, 0, 1, 1, 1, 1), (1, 1, 1, 1, 1, 1, 1, 1, 0, 1, 1, 1), (1, 1, 1, 1, 1, 1, 1, 1, 1, 0, 1, 1), (1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 0, 1), (1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 0)),
    ((0, 2, 2, 3), (2, 0, 3, 1), (2, 3, 0, 3), (3, 1, 3, 0)),
    ((0, 1, 2, 2), (1, 0, 1, 1), (2, 1, 0, 1), (2, 1, 1, 0)),
    ((0, 1, 2, 2), (1, 0, 3, 1), (2, 3, 0, 2), (2, 1, 2, 0)),
    ((0, 3, 2, 4), (3, 0, 2, 2), (2, 2, 0, 1), (4, 2, 1, 0)),
    ((0, 3, 2, 2, 1), (3, 0, 2, 2, 1), (2, 2, 0, 1, 2), (2, 2, 1, 0, 3), (1, 1, 2, 3, 0)),
    ((0, 1, 2, 1, 1), (1, 0, 3, 1, 2), (2, 3, 0, 1, 3), (1, 1, 1, 0, 2), (1, 2, 3, 2, 0)),
    ((0, 3, 2, 4, 4), (3, 0, 2, 1, 4), (2, 2, 0, 4, 4), (4, 1, 4, 0, 1), (4, 4, 4, 1, 0)),
    ((0, 1, 3, 2, 1), (1, 0, 1, 1, 2), (3, 1, 0, 3, 1), (2, 1, 3, 0, 1), (1, 2, 1, 1, 0)),
    ((0, 5, 1, 7, 3), (5, 0, 6, 1, 4), (1, 6, 0, 4, 5), (7, 1, 4, 0, 3), (3, 4, 5, 3, 0)),
    ((0, 1, 1, 1, 2), (1, 0, 1, 3, 1), (1, 1, 0, 2, 2), (1, 3, 2, 0, 2), (2, 1, 2, 2, 0)),
    ((0, 2, 4, 3, 1, 3), (2, 0, 2, 1, 2, 3), (4, 2, 0, 4, 1, 2), (3, 1, 4, 0, 2, 4), (1, 2, 1, 2, 0, 2), (3, 3, 2, 4, 2, 0)),
    ((0, 4, 2, 1, 1), (4, 0, 2, 4, 2), (2, 2, 0, 1, 1), (1, 4, 1, 0, 1), (1, 2, 1, 1, 0)),
    ((0, 1, 1, 1), (1, 0, 1, 1), (1, 1, 0, 1), (1, 1, 1, 0)),
    ((0, 1, 1, 1, 2, 2), (1, 0, 1, 2, 0, 2), (1, 1, 0, 2, 2, 0), (1, 2, 2, 0, 1, 1), (2, 0, 2, 1, 0, 1), (2, 2, 0, 1, 1, 0)),
    ((0, 3, 3, 5), (3, 0, 1, 3), (3, 1, 0, 5), (5, 3, 5, 0)),
    ((0, 2, 4, 4), (2, 0, 3, 1), (4, 3, 0, 4), (4, 1, 4, 0)),
    ((0, 1, 5, 2), (1, 0, 1, 1), (5, 1, 0, 2), (2, 1, 2, 0)),
    ((0, 1, 1), (1, 0, 1), (1, 1, 0)),
    ((0, 1, 2, 5), (1, 0, 4, 2), (2, 4, 0, 1), (5, 2, 1, 0)),
    ((0, 4, 3, 5), (4, 0, 1, 3), (3, 1, 0, 5), (5, 3, 5, 0)),
    ((0, 1, 2, 3), (1, 0, 2, 1), (2, 2, 0, 3), (3, 1, 3, 0)),
    ((0, 2, 2, 3), (2, 0, 2, 1), (2, 2, 0, 3), (3, 1, 3, 0)),
    ((0, 3, 2, 3), (3, 0, 2, 1), (2, 2, 0, 3), (3, 1, 3, 0)),
    ((0, 1, 2, 5, 4), (1, 0, 7, 7, 8), (2, 7, 0, 2, 2), (5, 7, 2, 0, 6), (4, 8, 2, 6, 0)),
    ((0, 10, 1, 1), (10, 0, 1, 1), (1, 1, 0, 1), (1, 1, 1, 0)),
    ((0, 5, 2, 1, 3), (5, 0, 7, 2, 9), (2, 7, 0, 2, 7), (1, 2, 2, 0, 8), (3, 9, 7, 8, 0)),
    ((0, 5, 7, 5, 6, 3, 1), (5, 0, 3, 5, 2, 8, 8), (7, 3, 0, 1, 4, 8, 1), (5, 5, 1, 0, 1, 3, 7), (6, 2, 4, 1, 0, 3, 4), (3, 8, 8, 3, 3, 0, 3), (1, 8, 1, 7, 4, 3, 0)),
    ((0, 1, 1, 1, 2, 2), (1, 0, 1, 2, 0, 1), (1, 1, 0, 2, 2, 0), (1, 2, 2, 0, 1, 1), (2, 0, 2, 1, 0, 1), (2, 1, 0, 1, 1, 0)),
    ((0, 3, 4, 4, 3), (3, 0, 4, 2, 4), (4, 4, 0, 1, 4), (4, 2, 1, 0, 6), (3, 4, 4, 6, 0)),
)
A0 = A[0]
A1 = A[1]
A2 = A[2]
A3 = A[3]
A4 = A[4]
A5 = A[5]
A6 = A[6]
A7 = A[7]
A8 = A[8]
A9 = A[9]
A10 = A[10]
A11 = A[11]
A12 = A[12]
A13 = A[13]
A14 = A[14]
A15 = A[15]
A16 = A[16]
A17 = A[17]
A18 = A[18]
A19 = A[19]
A20 = A[20]
A21 = A[21]
A22 = A[22]
A23 = A[23]
A24 = A[24]
A25 = A[25]
A26 = A[26]
A27 = A[27]
A28 = A[28]
A29 = A[29]
A30 = A[30]
A31 = A[31]
A32 = A[32]
A33 = A[33]
A34 = A[34]
A35 = A[35]
A36 = A[36]
A37 = A[37]
A38 = A[38]
A39 = A[39]
A40 = A[40]
A41 = A[41]
A42 = A[42]
A43 = A[43]
A44 = A[44]
A45 = A[45]
A46 = A[46]
A47 = A[47]
A48 = A[48]
A49 = A[49]
A50 = A[50]
A51 = A[51]
A52 = A[52]
A53 = A[53]
A54 = A[54]
A55 = A[55]
A56 = A[56]
A57 = A[57]
A58 = A[58]
A59 = A[59]
A60 = A[60]
A61 = A[61]
A62 = A[62]
A63 = A[63]
A64 = A[64]
A65 = A[65]
A66 = A[66]
A67 = A[67]
A68 = A[68]
A69 = A[69]
A70 = A[70]
A71 = A[71]
A72 = A[72]
A73 = A[73]
A74 = A[74]
A75 = A[75]
A76 = A[76]
A77 = A[77]
A78 = A[78]
A79 = A[79]
A80 = A[80]
A81 = A[81]
A82 = A[82]
A83 = A[83]
A84 = A[84]
A85 = A[85]
A86 = A[86]
A87 = A[87]
A88 = A[88]
A89 = A[89]
A90 = A[90]
A91 = A[91]
A92 = A[92]
A93 = A[93]
A94 = A[94]
A95 = A[95]
A96 = A[96]
A97 = A[97]
A98 = A[98]
A99 = A[99]
A100 = A[100]
A101 = A[101]
A102 = A[102]
A103 = A[103]
A104 = A[104]
A105 = A[105]
A106 = A[106]
A107 = A[107]
A108 = A[108]
A109 = A[109]
A110 = A[110]
A111 = A[111]

# Card 0012, the exchange rule
EXCHANGE = (
    ("the review lists, the last row's length is not read", "check_exclusion", (row(A0, 3, (2, 3, 2, 0, 0)), (0, 1), 2, (3,)), 'ROW'),
    ("the review lists, any row type of the right length (and 2 more)", "check_exclusion", (row(A0, 3, [2, 3, 2, 0]), (0, 1), 2, (3,)), 'ROW'),
    ("the review lists, costs: floats allowed", "check_exclusion", (put(A0, (0, 1, inexact(3)), (1, 0, inexact(3))), (0, 1), 2, (3,)), 'COST'),
    ("the review lists, costs: only the first row read", "check_exclusion", (put(A0, (1, 3, inexact(3)), (3, 1, inexact(3))), (0, 1), 2, (3,)), 'COST'),
    ("the review lists, the diagonal only at city 0", "check_exclusion", (put(A0, (1, 1, 1)), (0, 1), 2, (3,)), 'DIAGONAL'),
    ("the review lists, the diagonal may be negative", "check_exclusion", (put(A0, (0, 0, -1)), (0, 1), 2, (3,)), 'DIAGONAL'),
    ("the review lists, symmetry only in rows 1 and 2 (and 1 more)", "check_exclusion", (put(A0, (3, 2, 3)), (0, 1), 2, (3,)), 'ASYMMETRIC'),
    ("the review lists, symmetry one way", "check_exclusion", (put(A0, (3, 2, 1)), (0, 1), 2, (3,)), 'ASYMMETRIC'),
    ("one place changed, line 29: loop over range(i) without its last", "check_exclusion", (put(A0, (0, 1, 4)), (0, 1), 2, (3,)), 'ASYMMETRIC'),
    ("one place changed, line 32: drop len(edge) != 2", "check_exclusion", (A0, (), 2, (3,)), 'EDGE_SHAPE'),
    ("one place changed, line 39: drop type(partners) is not tuple", "check_exclusion", (A0, (0, 1), 2, [3]), 'PARTNER_TYPE'),
    ("one place changed, line 24: loop over row without its first", "check_exclusion", (put(A0, (0, 0, False)), (0, 1), 2, (3,)), 'COST'),
    ("one place changed, line 24: loop over row without its last", "check_exclusion", (put(A0, (3, 3, False)), (0, 1), 2, (3,)), 'COST'),
)

# Card 0013, the wider exchange rules
WIDER = (
    ("the review lists, block: continuations to the ends of e skipped (and 1 more)", "check_block", (A3, (2, 3), 0, ((1, 2, 1), (1, 3, 1), (1, 4, 4), (2, 4, 4), (3, 4, 4))), 'BLOCK_GAIN'),
    ("the review lists, block: only continuations after p (and 1 more)", "check_block", (A4, (2, 3), 1, ((2, 4, 4), (3, 4, 4))), 'BLOCK_GAIN'),
    ("the review lists, block: the 4-cycle exception is wider (and 2 more)", "check_block", (A5, (1, 4), 3, ((0, 1, 0), (0, 4, 0))), 'BLOCK_GAIN'),
    ("the review lists, block: p may be any city (and 2 more)", "check_block", (A6, (0, 4), 3, ((0, 2, 2), (2, 4, 1))), 'DIRECTION'),
    ("the review lists, coverage: as a set", "check_block", (A7, (2, 4), 0, ((3, 4, 3), (2, 3, 3))), 'COVERAGE'),
    ("the review lists, coverage: some rows are enough", "check_block", (A8, (3, 4), 0, ((1, 3, 1),)), 'COVERAGE'),
    ("the review lists, city: negative allowed", "check_block", (A9, (2, 3), -1, ((0, 2, 0), (0, 3, 0))), 'CITY'),
    ("the review lists, city: any type (and 1 more)", "check_block", (A10, (2, 3), True, ((0, 2, 0), (0, 3, 0))), 'CITY'),
    ("the review lists, rows: entry types not read (and 3 more)", "check_block", (A11, (0, 1), 4, ((0, 3, 3), (True, 3, 3))), 'ROWS'),
    ("the review lists, leaves: only the first city read (and 3 more)", "check_path", (A12, (0, 2), 'leaves', (1, 3, 4)), 'LEAF_DEGREE'),
    ("the review lists, vertices: order and repeats not read (and 1 more)", "check_path", (A13, (1, 4), 'cut', (0, 0, 2)), 'PATH_VERTICES'),
    ("the review lists, vertices: an end of e allowed (and 4 more)", "check_path", (A14, (1, 3), 'cut', (1,)), 'PATH_VERTICES'),
    ("the review lists, vertices: entry types not read (and 1 more)", "check_path", (A15, (2, 4), 'cut', (Fraction(0, 1),)), 'PATH_VERTICES'),
    ("the review lists, reach: 13 cities allowed (and 1 more)", "check_path", (A16, (0, 1), 'reach', ()), 'REACH_SCOPE'),
    ("the review lists, matrix: the last row's length", "check_path", (row(A17, 4, (3, 3, 3, 1, 0, 0)), (0, 4), 'reach', ()), 'ROW'),
    ("the review lists, matrix: floats allowed (and 1 more)", "check_path", (put(A18, (1, 4, inexact(3)), (4, 1, inexact(3))), (1, 2), 'reach', ()), 'COST'),
    ("the review lists, matrix: symmetry not read (and 3 more)", "check_path", (put(A19, (4, 0, 2)), (0, 1), 'reach', ()), 'SYMMETRY'),
    ("the review lists, edge: reversed or loop allowed (and 1 more)", "check_path", (A20, (3, 1), 'reach', ()), 'EDGE'),
    ("the review lists, edge: negative allowed", "check_path", (A21, (-1, 4), 'reach', ()), 'EDGE'),
    ("one place changed, line 14: loop over c without its last (and 1 more)", "check_path", (row(A22, 4, [2, 1, 1, 2, 0]), (1, 3), 'reach', ()), 'ROW'),
    ("one place changed, line 11: drop len(c) < 4", "check_path", (A23, (0, 1), 'cut', ()), 'MATRIX'),
    ("one place changed, line 22: drop type(e) is not tuple", "check_path", (A24, [0, 1], 'reach', ()), 'EDGE'),
    ("one place changed, line 22: drop len(e) != 2", "check_path", (A25, (), 'reach', ()), 'EDGE'),
    ("one place changed, line 41: drop not 0 <= w < n (and 1 more)", "check_block", (A26, (2, 4), 5, ((1, 2, 1), (1, 4, 1))), 'CITY'),
    ("one place changed, line 43: drop any(type(r) is not tuple or len(r) != 3 or any(type(x) is not int for (and 2 more)", "check_block", (A27, (1, 2), 4, ((1, 3, 3), (2, 3))), 'ROWS'),
    ("one place changed, line 58: loop over range(n) without its last", "check_block", (A28, (1, 3), 0, ((1, 2, 2), (2, 3, 2))), 'BLOCK_GAIN'),
    ("one place changed, line 22: flip Lt in 0 <= e[0] < e[1] < n", "check_path", (A29, (0, 0), 'reach', ()), 'EDGE'),
    ("one place changed, line 22: flip Lt in 0 <= e[0] < e[1] < n", "check_path", (A30, (0, 5), 'reach', ()), 'EDGE'),
    ("one place changed, line 41: flip LtE in 0 <= w < n (and 1 more)", "check_block", (A31, (3, 4), 0, ((1, 3, 1), (1, 4, 1))), 'BLOCK_GAIN'),
    ("one place changed, line 104: loop over range(n) without its first", "check_path", (A32, (1, 4), 'cut', ()), 'CUT_COMPONENTS'),
    ("one place changed, line 17: loop over r without its last", "check_path", (put(A33, (4, 4, False)), (1, 2), 'reach', ()), 'COST'),
    ("one place changed, line 22: loop over e without its last", "check_path", (A34, (0, True), 'reach', ()), 'EDGE'),
    ("one place changed, line 43: drop type(r) is not tuple (and 1 more)", "check_block", (A35, (0, 1), 3, ([0, 2, 2], (1, 2, 2))), 'ROWS'),
    ("one place changed, line 59: drop not _possible(c, e, p, t)", "check_block", (A36, (1, 5), 3, ((0, 1, 0), (0, 4, 4), (0, 5, 0), (1, 4, 4), (4, 5, 4))), (1, 5)),
    ("one place changed, line 120: flip Gt in n > 12", "check_path", (A37, (0, 1), 'reach', ()), (0, 1)),
    ("one place changed, line 20: loop over range(i) without its last", "check_path", (put(A38, (4, 3, 3)), (0, 3), 'reach', ()), 'SYMMETRY'),
    ("one place changed, line 112: loop over W without its first", "check_path", (A21, (0, 3), 'cut', ()), 'CUT_COMPONENTS'),
    ("one place changed, line 117: flip Gt in sum(_possible(c, e, i, j) for j in W if j != i) > 1", "check_path", (A39, (2, 3), 'leaves', (0, 1, 4)), (2, 3)),
    ("one place changed, line 117: loop over vertices without its first", "check_path", (A40, (2, 4), 'leaves', (0, 1, 3)), 'LEAF_DEGREE'),
    ("one place changed, line 43: loop over r without its last", "check_block", (A8, (3, 4), 0, ((1, 3, True), (1, 4, 1))), 'ROWS'),
    ("one place changed, line 117: loop over W without its last", "check_path", (A41, (0, 2), 'leaves', (1, 3, 4)), 'LEAF_DEGREE'),
)

# Card 0014, the bounded repair grammar
ONEOBLIGATION = (
    ("the review lists, kernel: only the first outside pairing is read", "check_d", (A42, (1, 2), (0, 4), 4, ((1, 0), (2, 0), (3, -1))), 'TRIPLES'),
    ("the review lists, kernel: one-city pieces not used (and 2 more)", "check_d", (A43, (1, 2), (0, 4), 0, ((1, 2), (2, 1), (3, 3))), 'PATH'),
    ("the review lists, reveal: z may have no edge", "check_d", (A44, (0, 3), (2, 4), 4, ((0, 3), (1, 1), (3, 1))), 'D_REVEAL'),
    ("the review lists, reveal: only the first reply is read (and 9 more)", "check_d", (A45, (2, 3), (0, 1), 0, ((2, 3), (3, 2))), 'D_REVEAL'),
    ("the review lists, reveal: replies at the ends of e skipped", "check_d", (A46, (1, 2), (0, 3), 3, ((1, 0), (2, 0))), 'D_REVEAL'),
    ("the review lists, block: tie (and 1 more)", "check_b", (A47, (3, 4), 2, ((1, 3, 3, 4), (1, 4, 1, 1))), 'BLOCK'),
    ("the review lists, block: continuations at the ends of e skipped", "check_b", (A48, (3, 4), 2, ((0, 1, 1, 0), (0, 3, 1, 0), (0, 4, 3, 0), (1, 3, 1, 1), (1, 4, 3, 1))), 'BLOCK'),
    ("the review lists, block: only the first continuation", "check_b", (A49, (2, 4), 1, ((0, 2, 1, 0), (0, 3, 1, 0), (0, 4, 3, 0), (2, 3, 1, 3), (3, 4, 3, 2))), 'BLOCK'),
    ("the review lists, block: p may be any city (and 1 more)", "check_b", (A50, (3, 4), 2, ((1, 3, 3, 4), (1, 4, 1, 0))), 'BLOCK'),
    ("the review lists, B: four cities allowed (and 3 more)", "check_b", (A51, (1, 2), 0, ()), 'CITY'),
    ("the review lists, B: city of any type (and 1 more)", "check_b", (A52, (2, 3), True, ((2, 4, 3, 4), (3, 4, 3, 2))), 'CITY'),
    ("the review lists, B: negative city", "check_b", (A53, (0, 1), -3, ((0, 3, 3, 1), (1, 3, 1, 3))), 'CITY'),
    ("the review lists, B: row entry types not read (and 3 more)", "check_b", (A54, (2, 3), 4, ((1, 2, 1, True), (1, 3, 3, 1))), 'ROWS'),
    ("the review lists, B: rows as a set", "check_b", (A55, (0, 1), 2, ((1, 3, 3, 0), (0, 3, 3, 1))), 'COVERAGE'),
    ("the review lists, B: three repairs allowed (and 1 more)", "check_b", (A56, (2, 4), 0, ((1, 2, 3, 1), (1, 3, 3, 1), (1, 4, 3, 2), (2, 3, 1, 3), (3, 4, 1, 3))), 'BUDGET'),
    ("the review lists, B: unknown row kinds pass as reveal (and 1 more)", "check_b", (A57, (2, 3), 4, ((0, 2, 4, 3), (0, 3, 1, 0))), 'ACTION'),
    ("the review lists, B: the last row is not checked (and 4 more)", "check_b", (A58, (1, 2), 3, ((1, 4, 3, 2), (2, 4, 3, 4))), 'REVEAL'),
    ("the review lists, path: starts only at the first city (and 1 more)", "check_d", (A59, (0, 3), (2, 4), 2, ((0, 3), (1, 3), (3, 0))), 'PATH'),
    ("the review lists, D: mark need not be live (and 1 more)", "check_d", (A60, (1, 4), (0, 3), 0, ()), 'MARK'),
    ("the review lists, D: step entry types not read (and 3 more)", "check_d", (A61, (1, 4), (0, 2), 0, ((True, 2), (3, 3), (4, 2))), 'D_ROWS'),
    ("the review lists, D: replies as a set", "check_d", (A62, (0, 2), (3, 4), 4, ((2, 3), (1, 1), (0, 2))), 'D_COVERAGE'),
    ("the review lists, domain: 13 cities allowed", "check_b", (A63, (0, 1), 2, ()), 'DOMAIN'),
    ("the review lists, domain: three cities allowed (and 1 more)", "check_b", (A64, (0, 1), 2, ()), 'DOMAIN'),
    ("the review lists, matrix: floats allowed", "check_d", (put(A65, (1, 3, inexact(3)), (3, 1, inexact(3))), (0, 3), (1, 2), 2, ((0, -1), (3, -1))), 'COST'),
    ("the review lists, matrix: symmetry not read (and 2 more)", "check_d", (put(A66, (1, 0, 1)), (0, 3), (1, 2), 2, ((0, 3), (3, 1))), 'SYMMETRY'),
    ("the review lists, edge: reversed or loop allowed", "check_d", (A67, (2, 3), (4, 1), 4, ((0, 3), (2, 3), (3, 2))), 'MARK'),
    ("the review lists, edge: negative allowed", "check_d", (A68, (3, 4), (-4, 2), 2, ((0, 4), (3, 4), (4, 1))), 'MARK'),
    ("one place changed, line 85: loop over range(len(c)) without its first", "check_d", (A69, (2, 3), (0, 1), 1, ((2, 3), (3, 0))), 'D_REVEAL'),
    ("one place changed, line 85: loop over range(len(c)) without its last", "check_d", (A70, (0, 2), (1, 3), 1, ((0, 3), (2, 0))), 'D_REVEAL'),
    ("one place changed, line 100: loop over range(len(c)) without its last", "check_b", (A52, (1, 2), 3, ((0, 1, 1, 0), (0, 2, 3, 1))), 'BLOCK'),
    ("one place changed, line 11: drop type(e) is tuple", "check_d", (A71, (1, 4), [0, 3], 3, ((1, 4), (2, 4), (4, 1))), 'MARK'),
    ("one place changed, line 11: drop len(e)==2 (and 1 more)", "check_d", (A72, (3, 4), (), 2, ((1, 1), (3, 4), (4, 3))), 'MARK'),
    ("one place changed, line 11: drop 0<=e[0]<e[1]<n (and 1 more)", "check_d", (A67, (2, 3), (1, 5), 4, ((0, 3), (2, 3), (3, 2))), 'MARK'),
    ("a refusal dropped, line 103: refusal return False (and 4 more)", "check_b", (A73, (0, 4), 1, ((0, 2, 3, 4), (2, 4, 1, 2))), 'BLOCK'),
    ("one place changed, line 112: drop not 0<=w<n (and 1 more)", "check_b", (A74, (2, 4), 5, ((2, 3, 3, 4), (3, 4, 3, 3))), 'CITY'),
    ("one place changed, line 114: drop any(type(r) is not tuple or len(r)!=4 or any(type(x) is not int for x (and 2 more)", "check_b", (A75, (0, 3), 1, ((0, 2, 3, 2), (2, 3, 3))), 'ROWS'),
    ("one place changed, line 167: drop type(z) is not int", "check_d", (A76, (3, 4), (1, 2), True, ((0, 3), (3, 2), (4, 3))), 'DIRECTION'),
    ("one place changed, line 169: drop any(type(r) is not tuple or len(r)!=2 or any(type(x) is not int for x (and 2 more)", "check_d", (A77, (1, 2), (0, 3), 0, ((1, 2), (2, 1), (4,))), 'D_ROWS'),
    ("one place changed, line 11: flip Lt in 0<=e[0]<e[1]<n", "check_d", (A78, (3, 4), (1, 1), 1, ((0, 3), (3, 2), (4, 3))), 'MARK'),
    ("one place changed, line 98: flip Eq in p==a", "check_b", (A79, (1, 4), 0, ((1, 3, 1, 3), (3, 4, 3, 3))), 'REVEAL'),
    ("one place changed, line 114: swap any(type(r) is not tuple or len(r)!=4 or any(type(x) is not int for x", "check_b", (A80, (0, 4), 2, ()), 'COVERAGE'),
    ("one place changed, line 169: swap any(type(r) is not tuple or len(r)!=2 or any(type(x) is not int for x", "check_d", (A81, (1, 3), (0, 4), 0, ()), 'D_COVERAGE'),
    ("one place changed, line 15: flip LtE in 4<=len(c)<=12", "check_b", (A82, (0, 1), 2, ()), 'COVERAGE'),
    ("one place changed, line 18: drop type(r) is not tuple", "check_b", (row(A51, 3, [4, 7, 4, 0]), (1, 2), 0, ((1, 3, 3, 3), (2, 3, 1, 3))), 'SHAPE'),
    ("one place changed, line 18: loop over c without its first", "check_b", (row(A83, 0, [0, 2, 2, 3]), (1, 3), 2, ((0, 1, 3, 0), (0, 3, 1, 0))), 'SHAPE'),
    ("one place changed, line 20: loop over c without its first (and 1 more)", "check_b", (put(A84, (0, 0, False)), (0, 2), 1, ((0, 3, 1, 3), (2, 3, 3, 3))), 'COST'),
    ("one place changed, line 22: loop over range(n) without its first", "check_b", (put(A83, (0, 0, 1)), (1, 3), 2, ((0, 1, 3, 0), (0, 3, 1, 0))), 'SYMMETRY'),
    ("one place changed, line 22: loop over range(n) without its last", "check_b", (put(A85, (3, 3, 1)), (0, 1), 2, ((0, 3, 1, 3), (1, 3, 3, 3))), 'SYMMETRY'),
    ("one place changed, line 83: flip LtE in 0<=z<len(c) (and 1 more)", "check_d", (A86, (2, 3), (0, 1), 1, ((2, 0), (3, -1))), 'TRIPLES'),
    ("one place changed, line 112: flip LtE in 0<=w<n (and 1 more)", "check_b", (A54, (1, 2), 0, ((1, 3, 3, 1), (2, 3, 3, 1))), 'REVEAL'),
    ("one place changed, line 117: loop over combinations(pts,2) without its first", "check_b", (A87, (0, 2), 3, ((0, 1, 3, 2), (1, 2, 3, 3))), 'REVEAL'),
    ("one place changed, line 141: loop over range(len(c)) without its first", "check_d", (A55, (1, 3), (2, 4), 2, ((0, 1), (1, 3), (3, 1))), 'PATH'),
    ("one place changed, line 11: loop over e without its last", "check_b", (A85, (0, True), 2, ((0, 3, 1, 3), (1, 3, 3, 3))), 'EDGE'),
    ("one place changed, line 114: drop type(r) is not tuple (and 1 more)", "check_b", (A88, (1, 2), 0, ([1, 4, 1, 4], (2, 4, 1, 4))), 'ROWS'),
    ("one place changed, line 120: loop over rows without its last", "check_b", (A89, (1, 3), 0, ((1, 2, 3, 2), (1, 4, 1, 4), (2, 3, 1, 2), (2, 4, 3, 1), (3, 4, 3, 4))), 'BUDGET'),
    ("one place changed, line 144: loop over enumerate(W) without its last", "check_d", (A90, (0, 1), (2, 3), 2, ((0, 3), (1, 3), (4, 4))), 'PATH'),
    ("one place changed, line 169: drop type(r) is not tuple (and 1 more)", "check_d", (A91, (1, 3), (2, 4), 2, ([0, 0], (1, 3), (3, 1))), 'D_ROWS'),
    ("one place changed, line 120: constant 3 is 4", "check_b", (A92, (0, 3), 2, ((0, 1, 3, 2), (0, 4, 3, 3), (1, 3, 3, 0), (1, 4, 3, 1), (3, 4, 3, 0))), 'BUDGET'),
    ("one place changed, line 154: constant 1 is 2", "check_d", (A93, (3, 5), (1, 2), 1, ((0, 2), (3, 5), (5, 2))), 'PATH'),
    ("one place changed, line 114: loop over r without its first", "check_b", (A94, (3, 4), 2, ((True, 3, 1, 1), (1, 4, 3, 1))), 'ROWS'),
    ("one place changed, line 169: loop over r without its last", "check_d", (A77, (1, 2), (0, 3), 0, ((1, 2), (2, True), (4, 4))), 'D_ROWS'),
)

# Card 0015, the forced-edge bounds
FORCEDBOUNDS = (
    ("the review lists, rows: a shore need not be the canonical half (and 1 more)", "audit_lp", (A95, (0, 1), 1, ((14, ()), (13, ())), (0, 0, Fraction(1, 2), Fraction(1, 2)), (0, 0), (0, 0, 0, 0, 0), 4, (0, 1, 2, 3)), 'SHORE'),
    ("the review lists, rows: an odd row is allowed at any rung (and 1 more)", "audit_lp", (A96, (0, 3), 1, ((7, ((0, 3),)),), (0, 0, 0, 0, 0, 0), (Fraction(0, 1),), (1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1), 0, (0, 1, 4, 3, 5, 2)), 'ODD_CUT'),
    ("the review lists, rows: duplicate rows are allowed", "audit_lp", (A95, (0, 1), 1, ((1, ()), (1, ())), (0, Fraction(1, 2), Fraction(1, 2), Fraction(1, 2)), (0, 0), (0, 0, 0, 0, 0), 4, (0, 1, 2, 3)), 'CUT_ORDER'),
    ("the review lists, vectors: the multiplier vector may be short (and 1 more)", "audit_lp", (A95, (0, 1), 1, ((1, ()),), (0, Fraction(1, 2), Fraction(1, 2), Fraction(1, 2)), (), (0, 0, 0, 0, 0), 4, (0, 1, 2, 3)), 'VECTOR'),
    ("the review lists, vectors: the box vector may be short", "audit_lp", (A95, (0, 1), 0, (), (Fraction(1, 2), Fraction(1, 2), Fraction(1, 2), Fraction(1, 2)), (), (0, 0, 0, 0), 4, (0, 1, 2, 3)), 'VECTOR'),
    ("the review lists, matrix: floating-point costs allowed (and 1 more)", "audit_tree", (A97, (0, 2), (inexact(3), Fraction(0, 1), Fraction(1, 2), Fraction(2, 1)), Fraction(8, 1), (1, 3, 0, 2)), 'PENALTIES'),
    ("the review lists, 1-tree: the other root link may be the forced one", "audit_tree", (A98, (0, 1), (Fraction(3, 1), Fraction(1, 1), Fraction(1, 1), Fraction(3, 1)), Fraction(8, 1), (1, 3, 2, 0)), (Fraction(8, 1), 11)),
    ("the review lists, 1-tree: the penalties are not given back (and 2 more)", "audit_tree", (A99, (1, 3), (Fraction(3, 1), Fraction(1, 1), Fraction(0, 1), Fraction(1, 1)), Fraction(6, 1), (1, 3, 2, 0)), (Fraction(6, 1), 9)),
    ("one place changed, line 15: drop type(e) is tuple", "audit_lp", (A95, [0, 1], 0, (), (Fraction(1, 2), Fraction(1, 2), Fraction(1, 2), Fraction(1, 2)), (), (0, 0, 0, 0, 0), 4, (0, 1, 2, 3)), 'EDGE'),
    ("one place changed, line 15: drop len(e)==2", "audit_lp", (A95, (), 0, (), (Fraction(1, 2), Fraction(1, 2), Fraction(1, 2), Fraction(1, 2)), (), (0, 0, 0, 0, 0), 4, (0, 1, 2, 3)), 'EDGE'),
    ("one place changed, line 15: drop 0<=e[0]<e[1]<n", "audit_lp", (A95, (1, 0), 0, (), (Fraction(1, 2), Fraction(1, 2), Fraction(1, 2), Fraction(1, 2)), (), (0, 0, 0, 0, 0), 4, (0, 1, 2, 3)), 'EDGE'),
    ("one place changed, line 26: drop not 4<=len(c)<=12", "audit_tree", (A100, (0, 1), (0, 0, 0), 3, (0, 1, 2)), 'DOMAIN'),
    ("one place changed, line 41: drop type(t) is not tuple", "audit_tree", (A97, (0, 2), (Fraction(3, 2), Fraction(0, 1), Fraction(1, 2), Fraction(2, 1)), Fraction(8, 1), [1, 3, 0, 2]), 'TOUR'),
    ("one place changed, line 47: drop not _number(claimed)", "audit_lp", (A95, (0, 1), 0, (), (Fraction(1, 2), Fraction(1, 2), Fraction(1, 2), Fraction(1, 2)), (), (0, 0, 0, 0, 0), inexact(4), (0, 1, 2, 3)), 'VALUE'),
    ("one place changed, line 59: drop len(x)==n (and 1 more)", "audit_tree", (A101, (0, 3), (Fraction(1, 2), Fraction(3, 1), Fraction(1, 1)), Fraction(4, 1), (0, 1, 3, 2)), 'PENALTIES'),
    ("one place changed, line 66: drop type(rung) is not int", "audit_lp", (A95, (0, 1), True, (), (Fraction(1, 2), Fraction(1, 2), Fraction(1, 2), Fraction(1, 2)), (), (0, 0, 0, 0, 0), 4, (0, 1, 2, 3)), 'RUNG'),
    ("one place changed, line 66: drop rung not in (0,1,2)", "audit_lp", (A95, (0, 1), 3, (), (Fraction(1, 2), Fraction(1, 2), Fraction(1, 2), Fraction(1, 2)), (), (0, 0, 0, 0, 0), 4, (0, 1, 2, 3)), 'RUNG'),
    ("one place changed, line 68: drop any(type(row) is not tuple or len(row)!=2 for row in cuts) (and 1 more)", "audit_lp", (A95, (0, 1), 1, ((1,), (2,)), (0, 0, Fraction(1, 2), Fraction(1, 2)), (0, 0), (0, 0, 0, 0, 0), 4, (0, 1, 2, 3)), 'CUT_FORMAT'),
    ("one place changed, line 15: flip Lt in 0<=e[0]<e[1]<n", "audit_lp", (A95, (0, 0), 0, (), (Fraction(1, 2), Fraction(1, 2), Fraction(1, 2), Fraction(1, 2)), (), (0, 0, 0, 0, 0), 4, (0, 1, 2, 3)), 'EDGE'),
    ("one place changed, line 15: flip Lt in 0<=e[0]<e[1]<n", "audit_lp", (A95, (0, 4), 0, (), (Fraction(1, 2), Fraction(1, 2), Fraction(1, 2), Fraction(1, 2)), (), (0, 0, 0, 0, 0), 4, (0, 1, 2, 3)), 'EDGE'),
    ("one place changed, line 70: constant 1 is 2", "audit_lp", (A95, (0, 1), 1, ((15, ()),), (0, 0, Fraction(1, 2), Fraction(1, 2)), (0,), (0, 0, 0, 0, 0), 4, (0, 1, 2, 3)), 'SHORE'),
    ("one place changed, line 72: drop type(mask) is not int", "audit_lp", (A95, (0, 1), 1, ((True, ()),), (0, Fraction(1, 2), Fraction(1, 2), Fraction(1, 2)), (0,), (0, 0, 0, 0, 0), 4, (0, 1, 2, 3)), 'SHORE'),
    ("one place changed, line 74: drop type(T) is not tuple", "audit_lp", (A95, (0, 1), 1, ((1, []), (2, [])), (0, 0, Fraction(1, 2), Fraction(1, 2)), (0, 0), (0, 0, 0, 0, 0), 4, (0, 1, 2, 3)), 'TEETH'),
    ("one place changed, line 26: flip LtE in 4<=len(c)<=12", "audit_tree", (A82, (0, 1), (0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0), 12, (0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11)), (12, 12)),
    ("one place changed, line 29: loop over c without its first", "audit_tree", (row(A97, 0, [0, 3, 3, 5]), (0, 2), (Fraction(3, 2), Fraction(0, 1), Fraction(1, 2), Fraction(2, 1)), Fraction(8, 1), (1, 3, 0, 2)), 'SHAPE'),
    ("one place changed, line 31: loop over c without its first (and 1 more)", "audit_tree", (put(A97, (0, 0, False)), (0, 2), (Fraction(3, 2), Fraction(0, 1), Fraction(1, 2), Fraction(2, 1)), Fraction(8, 1), (1, 3, 0, 2)), 'COST'),
    ("one place changed, line 33: loop over range(n) without its first", "audit_tree", (put(A97, (0, 0, 1)), (0, 2), (Fraction(3, 2), Fraction(0, 1), Fraction(1, 2), Fraction(2, 1)), Fraction(8, 1), (1, 3, 0, 2)), 'SYMMETRY'),
    ("one place changed, line 15: loop over e without its last", "audit_lp", (A95, (0, True), 0, (), (Fraction(1, 2), Fraction(1, 2), Fraction(1, 2), Fraction(1, 2)), (), (0, 0, 0, 0, 0), 4, (0, 1, 2, 3)), 'EDGE'),
    ("one place changed, line 26: constant 12 is 13", "audit_tree", (A63, (0, 1), (0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0), 13, (0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12)), 'DOMAIN'),
    ("one place changed, line 41: loop over t without its first", "audit_tree", (A97, (0, 2), (Fraction(3, 2), Fraction(0, 1), Fraction(1, 2), Fraction(2, 1)), Fraction(8, 1), (Fraction(1, 1), 3, 0, 2)), 'TOUR'),
    ("one place changed, line 68: drop type(row) is not tuple", "audit_lp", (A95, (0, 1), 1, ([1, ()], [2, ()]), (0, 0, Fraction(1, 2), Fraction(1, 2)), (0, 0), (0, 0, 0, 0, 0), 4, (0, 1, 2, 3)), 'CUT_FORMAT'),
    ("one place changed, line 68: loop over cuts without its first (and 1 more)", "audit_lp", (A95, (0, 1), 1, ((1,),), (0, Fraction(1, 2), Fraction(1, 2), Fraction(1, 2)), (0,), (0, 0, 0, 0, 0), 4, (0, 1, 2, 3)), 'CUT_FORMAT'),
    ("one place changed, line 72: flip Lt in 0<mask<full", "audit_lp", (A95, (0, 1), 1, ((0, ()),), (0, 0, Fraction(1, 2), Fraction(1, 2)), (0,), (0, 0, 0, 0, 0), 4, (0, 1, 2, 3)), 'SHORE'),
    ("one place changed, line 82: flip Lt in y<0", "audit_lp", (A95, (0, 1), 1, ((1, ()),), (0, Fraction(1, 2), Fraction(1, 2), Fraction(1, 2)), (0,), (0, 0, 0, 0, 0), 4, (0, 1, 2, 3)), 'VALUE'),
    ("one place changed, line 82: flip Lt in y<0", "audit_lp", (A95, (0, 1), 0, (), (1, Fraction(1, 2), Fraction(1, 2), Fraction(1, 2)), (), (0, 0, 0, 0, 0), 4, (0, 1, 2, 3)), 'FEASIBILITY'),
    ("one place changed, line 82: loop over mu without its first", "audit_lp", (A95, (0, 1), 1, ((1, ()),), (0, Fraction(1, 2), Fraction(1, 2), Fraction(1, 2)), (-1,), (0, 0, 0, 0, 0), 4, (0, 1, 2, 3)), 'SIGN'),
    ("one place changed, line 82: loop over z without its first", "audit_lp", (A95, (0, 1), 0, (), (Fraction(1, 2), Fraction(1, 2), Fraction(1, 2), Fraction(1, 2)), (), (-1, 0, 0, 0, 0), 4, (0, 1, 2, 3)), 'SIGN'),
    ("one place changed, line 107: loop over vertices without its first", "audit_tree", (A97, (0, 2), (Fraction(3, 2), Fraction(0, 1), Fraction(1, 2), Fraction(2, 1)), Fraction(8, 1), (1, 3, 0, 2)), (Fraction(8, 1), 12)),
    ("one place changed, line 33: loop over range(i) without its first", "audit_tree", (put(A97, (0, 1, 4)), (0, 2), (Fraction(3, 2), Fraction(0, 1), Fraction(1, 2), Fraction(2, 1)), Fraction(8, 1), (1, 3, 0, 2)), 'SYMMETRY'),
    ("one place changed, line 76: loop over T without its first", "audit_lp", (A96, (0, 3), 2, ((7, ((0, 1), (1, 4), (2, 5))),), (0, 0, 0, 0, 0, 0), (Fraction(0, 1),), (1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1), 0, (0, 1, 4, 3, 5, 2)), 'ODD_CUT'),
)

# Card 0016, the certificate pipeline
PIPELINE = (
    ("the review lists, the completion z is dropped altogether (and 5 more)", "verify", (A95, (0, 1), (1, key(A95), (0, 1), 'L', (0, (), (0, 0, 1, 1), (), 4, (0, 1, 2, 3)))), 'STRICT'),
    ("the review lists, any envelope version is taken", "verify", (A103, (0, 3), (2, key(A103), (0, 3), 'F', (8, (1, 3, 2)))), 'VERSION'),
    ("the review lists, a longer envelope is accepted", "verify", (A103, (0, 3), (1, key(A103), (0, 3), 'F', (8, (1, 3, 2)), 0)), 'ENVELOPE'),
    ("the review lists, the payload may have the wrong number of parts", "verify", (A103, (0, 3), (1, key(A103), (0, 3), 'F', (8,))), 'PAYLOAD'),
    ("the review lists, a forced value below the true minimum passes", "verify", (A103, (0, 3), (1, key(A103), (0, 3), 'F', (7, (0, 1, 3, 2)))), 'FORCED_VALUE'),
    ("the review lists, the matrix need not be symmetric (and 5 more)", "verify", (put(A103, (0, 1, 2)), (0, 3), (1, key(put(A103, (0, 1, 2))), (0, 3), 'F', (8, (1, 3, 2)))), 'DOMAIN'),
    ("the review lists, a loop counts as an edge", "forced_min", (A103, (0, 0)), 'DOMAIN'),
    ("the review lists, the priced walk need not visit every city", "priced", (A103, (0, 0, 0, 0)), 'TOUR_DATA'),
    ("the review lists, the forced search takes the dearest continuation (and 2 more)", "forced_min", (A103, (0, 3)), 8),
    ("the review lists, the LP rung is not passed on", "verify", (A95, (0, 1), (1, key(A95), (0, 1), 'L', (1, ((1, ()),), (0, Fraction(1, 2), Fraction(1, 2), Fraction(1, 2)), (Fraction(1, 2),), 4, (0, 1, 2, 3)))), 'STRICT'),
    ("one place changed, line 19: drop type(e) is tuple", "forced_min", (A103, [0, 3]), 'DOMAIN'),
    ("one place changed, line 19: drop len(e)==2 (and 1 more)", "forced_min", (A103, ()), 'DOMAIN'),
    ("one place changed, line 19: drop all(type(i) is int for i in e) (and 2 more)", "forced_min", (A103, (False, 3)), 'DOMAIN'),
    ("one place changed, line 19: drop 0<=e[0]<e[1]<n", "forced_min", (A103, (3, 0)), 'DOMAIN'),
    ("one place changed, line 24: drop not 4<=n<=12", "forced_min", (A100, (0, 1)), 'DOMAIN'),
    ("one place changed, line 24: drop any(type(r) is not tuple or len(r)!=n for r in c) (and 3 more)", "forced_min", (row(A103, 3, [3, 1, 3, 0]), (0, 3)), 'DOMAIN'),
    ("one place changed, line 24: drop any(not _number(z) for r in c for z in r) (and 1 more)", "verify", (put(A103, (0, 1, inexact(3)), (1, 0, inexact(3))), (0, 3), (1, key(A105), (0, 3), 'F', (8, (1, 3, 2)))), 'DOMAIN'),
    ("one place changed, line 55: drop any(type(i) is not int for i in t) (and 2 more)", "priced", (A103, (False, 1, 2, 3)), 'TOUR_DATA'),
    ("one place changed, line 62: drop len(certificate)!=5", "verify", (A103, (0, 3), (1, key(A103), (0, 3), 'F')), 'ENVELOPE'),
    ("one place changed, line 65: drop version!=1", "verify", (A103, (0, 3), (0, key(A103), (0, 3), 'F', (8, (1, 3, 2)))), 'VERSION'),
    ("one place changed, line 65: drop type(key) is not str", "verify", (A103, (0, 3), (1, None, (0, 3), 'F', (8, (1, 3, 2)))), 'VERSION'),
    ("one place changed, line 67: drop not _edge(target,len(c))", "verify", (A103, (), (1, key(A103), (), 'F', (8, (1, 3, 2)))), 'TARGET'),
    ("one place changed, line 73: drop type(tag) is not str", "verify", (A103, (0, 3), (1, key(A103), (0, 3), ['T'], (8, (1, 3, 2)))), 'PAYLOAD'),
    ("one place changed, line 73: drop tag not in arity", "verify", (A103, (0, 3), (1, key(A103), (0, 3), 'Z', (8, (1, 3, 2)))), 'PAYLOAD'),
    ("one place changed, line 19: flip Lt in 0<=e[0]<e[1]<n", "forced_min", (A103, (0, 4)), 'DOMAIN'),
    ("one place changed, line 41: constant 1 is 2 (and 1 more)", "forced_min", (A106, (0, 3)), 18),
    ("one place changed, line 72: constant 3 is 4", "verify", (A107, (0, 1), (1, key(A107), (0, 1), 'T', (7, 7, 7))), 'TOUR'),
    ("one place changed, line 72: constant 3 is 4", "verify", (A108, (0, 3), (1, key(A108), (0, 3), 'RD', (7, 7, 7))), 'MARK'),
    ("one place changed, line 72: constant 2 is 3", "verify", (A106, (0, 3), (1, key(A106), (0, 3), 'X', (7, 7))), 'WITNESS'),
    ("one place changed, line 72: constant 2 is 3", "verify", (A106, (0, 3), (1, key(A106), (0, 3), 'B', (7, 7))), 'CITY'),
    ("one place changed, line 72: constant 2 is 3", "verify", (A106, (0, 3), (1, key(A106), (0, 3), 'Q', (7, 7))), 'PATH_VERTICES'),
    ("one place changed, line 72: constant 2 is 3", "verify", (A109, (2, 4), (1, key(A109), (2, 4), 'RB', (7, 7))), 'CITY'),
    ("one place changed, line 72: constant 2 is 3", "verify", (A103, (0, 3), (1, key(A103), (0, 3), 'F', (7, 7))), 'TOUR_DATA'),
    ("one place changed, line 102: drop not _number(L)", "verify", (A103, (0, 3), (1, key(A103), (0, 3), 'F', (inexact(8), (0, 1, 3, 2)))), 'FORCED_VALUE'),
    ("one place changed, line 24: flip LtE in 4<=n<=12", "verify", (A82, (0, 1), (1, key(A82), (0, 1), 'T', ((0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0), 12, (0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11)))), 'STRICT'),
    ("one place changed, line 78: drop type(rows) is not tuple", "verify", (A107, (0, 1), (1, key(A107), (0, 1), 'L', (1, [(1, ())], (0, Fraction(1, 2), Fraction(1, 2), Fraction(1, 2)), (Fraction(1, 2),), 13, (0, 2, 1, 3)))), 'LP_SHAPE'),
    ("one place changed, line 78: drop type(mu) is not tuple", "verify", (A107, (0, 1), (1, key(A107), (0, 1), 'L', (0, (), (Fraction(1, 2), Fraction(1, 2), Fraction(1, 2), Fraction(1, 2)), [], 13, (0, 2, 1, 3)))), 'LP_SHAPE'),
    ("one place changed, line 78: drop len(pi)!=len(c)", "verify", (A107, (0, 1), (1, key(A107), (0, 1), 'L', (0, (), (Fraction(1, 2), Fraction(1, 2), Fraction(1, 2), Fraction(1, 2), Fraction(1, 2)), (), 13, (0, 2, 1, 3)))), 'LP_SHAPE'),
    ("one place changed, line 78: drop len(rows)!=len(mu)", "verify", (A107, (0, 1), (1, key(A107), (0, 1), 'L', (1, ((1, ()),), (0, Fraction(1, 2), Fraction(1, 2), Fraction(1, 2)), (Fraction(1, 2), 0), 13, (0, 2, 1, 3)))), 'LP_SHAPE'),
    ("one place changed, line 19: loop over e without its last", "forced_min", (A107, (0, True)), 'DOMAIN'),
    ("one place changed, line 24: constant 12 is 13", "forced_min", (A63, (0, 1)), 'DOMAIN'),
    ("one place changed, line 25: drop len(r)!=n", "forced_min", (row(A103, 3, (3, 1, 3, 0, 0)), (0, 3)), 'DOMAIN'),
    ("one place changed, line 25: loop over c without its first", "forced_min", (row(A103, 0, [0, 1, 2, 3]), (0, 3)), 'DOMAIN'),
    ("one place changed, line 26: loop over c without its first (and 1 more)", "forced_min", (put(A103, (0, 0, False)), (0, 3)), 'DOMAIN'),
    ("one place changed, line 26: loop over c without its last (and 1 more)", "forced_min", (put(A103, (3, 3, False)), (0, 3)), 'DOMAIN'),
    ("one place changed, line 27: drop c[i][i]!=0 (and 1 more)", "forced_min", (put(A103, (0, 0, 1)), (0, 3)), 'DOMAIN'),
    ("one place changed, line 27: loop over range(n) without its last", "verify", (put(A96, (1, 5, 1)), (0, 3), (1, key(put(A96, (1, 5, 1))), (0, 3), 'L', (2, ((7, ((0, 3), (1, 4), (2, 5))),), (Fraction(1, 2), Fraction(1, 2), Fraction(1, 2), Fraction(1, 2), Fraction(1, 2), Fraction(1, 2)), (1,), 5, (0, 1, 4, 3, 5, 2)))), 'DOMAIN'),
    ("one place changed, line 55: loop over t without its last", "priced", (A103, (0, 1, 2, Fraction(3, 1))), 'TOUR_DATA'),
    ("one place changed, line 85: sign in pi[a]+pi[b]-c[a][b]+sum(y*cut_value(mask,teeth,(a,b)) for (mask,teeth) (and 2 more)", "verify", (A96, (0, 3), (1, key(A96), (0, 3), 'L', (2, ((7, ((0, 3), (1, 4), (2, 5))),), (Fraction(1, 2), Fraction(1, 2), Fraction(1, 2), Fraction(1, 2), Fraction(1, 2), Fraction(1, 2)), (1,), 5, (0, 1, 4, 3, 5, 2)))), (0, 3)),
    ("one place changed, line 48: loop over range(n) without its first", "forced_min", (A109, (2, 4)), 19),
    ("one place changed, line 57: constant 1 is 2", "priced", (A103, (0, 1, 2, 3)), 9),
    # Review finding F1 of 2026-12-19-CLAUDE-SKEINREV-DOT-PIPELINE-REVIEW: the two conditions of the exact fallback path
    # that survive weakening, reached through the envelope at n = 5. In A111 the forced minimum at (0, 2) is 14, the
    # dearest forced tour costs 22, and the cheapest tour avoiding the edge costs 13.
    ("the F payload priced on a walk that repeats a city", "verify", (A111, (0, 2), (1, key(A111), (0, 2), 'F', (14, (2, 3, 2, 3, 2)))), 'TOUR_DATA'),
    ("the F payload claiming the dearest forced tour", "verify", (A111, (0, 2), (1, key(A111), (0, 2), 'F', (22, (0, 1, 3, 2, 4)))), 'FORCED_VALUE'),
    ("the F payload those two cases weaken", "verify", (A111, (0, 2), (1, key(A111), (0, 2), 'F', (14, (0, 1, 3, 2, 4)))), (0, 2)),
)


# The eight weakenings of card 0014's checker that pass Dot's tests and accept a false exclusion: finding F1 of
# 2026-12-19-CLAUDE-SKEINREV-DOT-ONE-OBLIGATION-REVIEW, named as its logs/weak.txt names them. Each case is that
# review's own counterexample, the certificate the weakening accepts for an edge that does lie in an optimal tour; the
# delivered checker refuses it. The last field is the least tour cost with the edge and without it, recomputed here.
W5 = ((0, 1, 3, 3, 2), (1, 0, 3, 1, 3), (3, 3, 0, 4, 1), (3, 1, 4, 0, 4), (2, 3, 1, 4, 0))
W6 = ((0, 2, 5, 1, 3, 3), (2, 0, 1, 2, 3, 3), (5, 1, 0, 5, 3, 4), (1, 2, 5, 0, 2, 3), (3, 3, 3, 2, 0, 3),
      (3, 3, 4, 3, 3, 0))
FALSE_EXCLUSIONS = (
    ("kernel: only the first way the rest of the tour joins up is read", "check_b",
     (W5, (0, 1), 2, ((0, 3, 1, 3), (0, 4, 3, 4), (1, 3, 0, -1), (1, 4, 1, 4), (3, 4, 2, -1))), "KERNEL", (9, 10)),
    ("reveal: only the first reply is refuted", "check_b",
     (W5, (0, 1), 2, ((0, 3, 1, 3), (0, 4, 3, 1), (1, 3, 0, -1), (1, 4, 1, 4), (3, 4, 3, 0))), "REVEAL", (9, 10)),
    ("reveal: replies to the ends of e are skipped", "check_b",
     (W5, (0, 1), 2, ((0, 3, 1, 3), (0, 4, 3, 4), (1, 3, 0, -1), (1, 4, 1, 4), (3, 4, 3, 3))), "REVEAL", (9, 10)),
    ("reveal: only replies numbered above z", "check_b",
     (W5, (0, 1), 2, ((0, 3, 1, 3), (0, 4, 3, 4), (1, 3, 0, -1), (1, 4, 1, 4), (3, 4, 3, 3))), "REVEAL", (9, 10)),
    ("block: a tie counts as an improvement", "check_b",
     (W6, (1, 5), 2, ((1, 4, 1, 4), (4, 5, 0, -1))), "BLOCK", (13, 13)),
    ("block: continuations to the ends of e are skipped", "check_b",
     (W5, (0, 1), 2, ((0, 3, 1, 3), (0, 4, 3, 4), (1, 3, 0, -1), (1, 4, 1, 4), (3, 4, 1, 3))), "BLOCK", (9, 10)),
    ("block: only the first continuation", "check_b",
     (W5, (0, 4), 3, ((0, 1, 3, 1), (0, 2, 1, 2), (1, 2, 1, 2), (1, 4, 1, 1), (2, 4, 0, -1))), "BLOCK", (9, 10)),
    ("path: the path may start only at the first city", "check_d",
     (W5, (0, 1), (3, 4), 3, ((0, -1), (1, 0), (2, -1))), "PATH", (9, 10)),
)


def least_tours(c, e):
    """The least tour cost with the edge e and the least without it, by listing every tour."""
    best = {}
    for t in permutations(range(1, len(c))):
        tour = (0,) + t
        used = {(min(p), max(p)) for p in zip(tour, t + (0,))}
        v = sum(c[a][b] for a, b in used)
        best[e in used] = min(v, best.get(e in used, v))
    return best[True], best[False]


class Owed(unittest.TestCase):
    """One method for each checker; the cases of one checker are independent."""

    def owed(self, module, cases):
        for name, fn, args, want in cases:
            with self.subTest(name=name):
                if type(want) is str:
                    with self.assertRaisesRegex(REFUSED, "^" + want + "$"):
                        getattr(module, fn)(*args)
                else:
                    self.assertEqual(getattr(module, fn)(*args), want)

    def test_exchange(self):
        self.owed(exchange_check, EXCHANGE)

    def test_wider(self):
        self.owed(wider_exchange_check, WIDER)

    def test_oneobligation(self):
        self.owed(one_obligation_check, ONEOBLIGATION)

    def test_forcedbounds(self):
        self.owed(forced_bounds_check, FORCEDBOUNDS)

    def test_pipeline(self):
        self.owed(pipeline_check, PIPELINE)

    def test_false_exclusions(self):
        for name, fn, args, want, minima in FALSE_EXCLUSIONS:
            with self.subTest(name=name):
                self.assertEqual(least_tours(args[0], args[1]), minima)
                self.assertLessEqual(minima[0], minima[1])      # the edge lies in an optimal tour
                with self.assertRaisesRegex(REFUSED, "^" + want + "$"):
                    getattr(one_obligation_check, fn)(*args)


if __name__ == "__main__":
    unittest.main()
