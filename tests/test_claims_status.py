import json
import os
import shutil
import tempfile
import unittest

from skeinlab.claims import ClaimError, Store, load, make_claim, statement_id
from skeinlab.status import StatusReader
from skeinlab.util import FloatRefused, canonical_json, check_no_floats, loads_strict


def ev(**extra):
    e = {"code_version": "test", "command": "test", "inputs": {}, "outputs": {}, "checker": "none"}
    e.update(extra)
    return e


def claim(name, gives="yes", assumptions=(), rests_on=(), **extra):
    formal = {"type": "test", "applies_to": "scope:t", "name": name}
    return make_claim(formal, "statement " + name, "scope:t", "computed", ev(**extra),
                      gives=gives, assumptions=assumptions, rests_on=rests_on)


def sid(name):
    return statement_id({"type": "test", "applies_to": "scope:t", "name": name}, "scope:t")


class Records(unittest.TestCase):
    def test_id_is_hash_of_canonical_json(self):
        c = claim("P")
        body = {k: v for k, v in c.items() if k != "id"}
        import hashlib
        self.assertEqual(c["id"], hashlib.sha256(canonical_json(body).encode("utf-8")).hexdigest())

    def test_floats_refused_everywhere(self):
        with self.assertRaises(FloatRefused):
            loads_strict('{"a": 1.5}')
        with self.assertRaises(FloatRefused):
            loads_strict('{"a": 1e3}')
        with self.assertRaises(FloatRefused):
            loads_strict('{"a": NaN}')
        self.assertEqual(loads_strict('{"a": 15}'), {"a": 15})
        a_float = json.loads("0.25")
        with self.assertRaises(FloatRefused):
            check_no_floats({"x": [1, {"y": a_float}]})
        with self.assertRaises(FloatRefused):
            make_claim({"type": "t", "applies_to": "s", "v": a_float}, "t", "s", "computed", ev(), gives="yes")

    def test_kind_and_gives_validated(self):
        with self.assertRaises(ClaimError):
            make_claim({"type": "t", "applies_to": "s"}, "t", "s", "proved", ev(), gives="yes")
        with self.assertRaises(ClaimError):
            make_claim({"type": "t", "applies_to": "s"}, "t", "s", "computed", ev(), gives="maybe")
        with self.assertRaises(ClaimError):
            make_claim({"type": "t", "applies_to": "s"}, "t", "s", "computed", ev(), gives="unknown")
        with self.assertRaises(ClaimError):
            make_claim({"type": "t", "applies_to": "s"}, "t", "s", "computed", {"command": "x"}, gives="yes")


class StoreFile(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="skeinlab-test-")
        self.path = os.path.join(self.dir, "claims.jsonl")

    def tearDown(self):
        shutil.rmtree(self.dir)

    def test_append_only_and_reload(self):
        s = Store(self.path, fresh=True)
        a = s.append(claim("A"))
        s.append(claim("B", rests_on=[a]))
        with self.assertRaises(ClaimError):
            s.append(claim("A"))
        with self.assertRaises(ClaimError):
            s.append(claim("C", rests_on=["0" * 64]))
        recs = load(self.path)
        self.assertEqual([r["id"] for r in recs], [r["id"] for r in s.records])
        with open(self.path, "rb") as fh:
            self.assertNotIn(b"\r", fh.read())

    def test_tampered_line_refused(self):
        s = Store(self.path, fresh=True)
        s.append(claim("A"))
        with open(self.path, encoding="utf-8") as fh:
            text = fh.read()
        with open(self.path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text.replace('"name":"A"', '"name":"Z"'))
        with self.assertRaises(ClaimError):
            load(self.path)

    def test_float_in_file_refused(self):
        with open(self.path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write('{"x": 0.5}\n')
        with self.assertRaises(FloatRefused):
            load(self.path)


class Status(unittest.TestCase):
    def test_plain_yes_and_no(self):
        y, n = claim("Y"), claim("N", gives="no")
        r = StatusReader([y, n])
        self.assertEqual(r.read_statement(y["statement_id"]).value, "yes")
        self.assertEqual(r.read_statement(n["statement_id"]).value, "no")

    def test_assumption_reading_no_gives_nothing(self):
        q = claim("Q", gives="no")
        p = claim("P", assumptions=[sid("Q")])
        r = StatusReader([q, p])
        self.assertEqual(r.read_claim(p["id"]).value, "nothing")
        rd = r.read_statement(sid("P"))
        self.assertEqual(rd.value, "unknown")
        self.assertEqual(rd.missing, [])  # nothing is named as missing

    def test_no_beats_unknown_and_conflict(self):
        q = claim("Q", gives="no")
        c1, c2 = claim("C"), make_claim({"type": "test", "applies_to": "scope:t", "name": "C"},
                                         "other evidence", "scope:t", "computed", ev(), gives="no")
        p = claim("P", assumptions=["missing-name", sid("C"), sid("Q")])
        r = StatusReader([q, c1, c2, p])
        self.assertEqual(r.read_claim(p["id"]).value, "nothing")
        self.assertEqual(r.read_claim(p["id"]).conflicts, [])

    def test_conflict(self):
        a = claim("C")
        b = make_claim({"type": "test", "applies_to": "scope:t", "name": "C"}, "against", "scope:t",
                       "computed", ev(), gives="no")
        dep = claim("D", rests_on=[a["id"]])
        r = StatusReader([a, b, dep])
        rd = r.read_statement(sid("C"))
        self.assertEqual(rd.value, "conflict")
        self.assertEqual(rd.conflicts, [sid("C")])
        piece = r.read_claim(dep["id"])
        self.assertEqual(piece.value, "nothing")
        self.assertEqual(piece.conflicts, [sid("C")])  # the conflict is reported
        self.assertEqual(r.read_statement(sid("D")).value, "unknown")

    def test_unknown_names_what_is_missing(self):
        p = claim("P", assumptions=["assumption:widget-lemma", sid("Q")], rests_on=["f" * 64])
        r = StatusReader([p])
        rd = r.read_statement(sid("P"))
        self.assertEqual(rd.value, "unknown")
        self.assertEqual(rd.missing, sorted(["assumption:widget-lemma", sid("Q"), "claim:" + "f" * 64]))

    def test_circular_support_reads_unknown(self):
        p = claim("P", assumptions=[sid("Q")])
        q = claim("Q", assumptions=[sid("P")])
        r = StatusReader([p, q])
        for name in ("P", "Q"):
            rd = r.read_statement(sid(name))
            self.assertEqual(rd.value, "unknown")
            self.assertTrue(rd.circular)
        # independent grounded support for Q grounds P
        q2 = make_claim({"type": "test", "applies_to": "scope:t", "name": "Q"}, "proof of Q", "scope:t",
                        "computed", ev(), gives="yes")
        r = StatusReader([p, q, q2])
        self.assertEqual(r.read_statement(sid("Q")).value, "yes")
        self.assertEqual(r.read_statement(sid("P")).value, "yes")

    def test_budget_stop_reads_unknown(self):
        b = claim("B", gives="unknown", stop="budget: 10^6 steps spent")
        dep = claim("D", assumptions=[sid("B")])
        r = StatusReader([b, dep])
        rd = r.read_statement(sid("B"))
        self.assertEqual(rd.value, "unknown")
        self.assertEqual(rd.missing, ["stop: budget: 10^6 steps spent"])
        self.assertEqual(r.read_statement(sid("D")).value, "unknown")
        self.assertNotEqual(r.read_statement(sid("D")).value, "no")


if __name__ == "__main__":
    unittest.main()
