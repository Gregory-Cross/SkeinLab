import os
import shutil
import tempfile
import unittest

from skeinlab.claims import Store, make_claim
from skeinlab.holdout import HeldOut, HoldoutError, read_log
from skeinlab.report import ScopeRefused, StoredAnswerRefused, build_report, check_scope, rank_text


def ev():
    return {"code_version": "test", "command": "test", "inputs": {}, "outputs": {}, "checker": "none"}


def prediction_claim(basis_size, discovery_size, presented_as, flag=None):
    formal = {"type": "gluing-prediction", "applies_to": "discovery:x", "param": "random-control", "k": 2,
              "basis": list(range(basis_size)), "basis_size": basis_size, "discovery_size": discovery_size,
              "stores_answers": basis_size >= discovery_size if flag is None else flag,
              "presented_as": presented_as}
    return make_claim(formal, "prediction summary", "discovery:x", "conjecture", dict(ev(), stop="frozen"),
                      gives="unknown")


class StoredAnswer(unittest.TestCase):
    def test_refuses_whole_table_summary_as_finding(self):
        with self.assertRaises(StoredAnswerRefused):
            check_scope(prediction_claim(40, 40, "finding"))

    def test_flag_is_not_trusted(self):
        with self.assertRaises(StoredAnswerRefused):
            check_scope(prediction_claim(40, 40, "finding", flag=False))

    def test_compressing_summary_and_candidates_pass(self):
        check_scope(prediction_claim(5, 40, "finding"))
        check_scope(prediction_claim(40, 40, "candidate"))

    def test_finding_needs_a_prediction_summary(self):
        c = rank_claim({"presented_as": "finding"})
        with self.assertRaises(ScopeRefused):
            check_scope(c)


def rank_claim(formal_extra=None, text=None, scope="census:x"):
    formal = {"type": "table-rank", "applies_to": scope, "param": "p", "convention": "c", "k": 1,
              "field": "Q", "rank": 3, "rows": 5, "table_sha256": "0" * 64,
              "bound_on_connection_rank": "lower"}
    formal.update(formal_extra or {})
    return make_claim(formal, text or rank_text("Q", 5, "p", scope, 3, 1), scope, "computed", ev(), gives="yes")


class TempDir(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="skeinlab-test-")

    def tearDown(self):
        shutil.rmtree(self.dir)


class Holdout(TempDir):
    def test_one_look_then_raise(self):
        log = os.path.join(self.dir, "log.jsonl")
        store = Store(os.path.join(self.dir, "claims.jsonl"), fresh=True)
        q = store.append(rank_claim())
        h = HeldOut([[1, 2], [3]], log, store.ids)
        with self.assertRaises(HoldoutError):
            h.look(["not-a-frozen-claim"])
        items = h.look([q])
        self.assertEqual(items, [[1, 2], [3]])
        with self.assertRaises(HoldoutError):
            h.look([q])
        # a new object for the same split, same log: still refused
        with self.assertRaises(HoldoutError):
            HeldOut([[1, 2], [3]], log, store.ids)
        events = [(e["event"], e["seq"]) for e in read_log(log)]
        self.assertEqual(events, [("created", 1), ("look", 2)])
        # a new split is a new object, allowed one look
        h2 = HeldOut([[4]], log, store.ids)
        self.assertNotEqual(h2.split_id, h.split_id)
        h2.look([q])
        self.assertEqual(len(read_log(log)), 4)

    def test_two_objects_made_before_either_looks(self):
        # card D8-1 (outside review, finding M12): both objects pass the constructor's reading of the log, so only
        # look()'s own reading of it refuses the second look
        log = os.path.join(self.dir, "log.jsonl")
        store = Store(os.path.join(self.dir, "claims.jsonl"), fresh=True)
        q = store.append(rank_claim())
        a = HeldOut([[1, 2], [3]], log, store.ids)
        b = HeldOut([[1, 2], [3]], log, store.ids)
        self.assertEqual(a.split_id, b.split_id)
        self.assertEqual(a.look([q]), [[1, 2], [3]])
        with self.assertRaises(HoldoutError) as cm:
            b.look([q])
        self.assertIn("was already looked at", str(cm.exception))
        self.assertEqual([e["event"] for e in read_log(log)], ["created", "created", "look"])

    def test_look_needs_queries(self):
        h = HeldOut([1], os.path.join(self.dir, "log.jsonl"), set())
        with self.assertRaises(HoldoutError):
            h.look([])


class Report(TempDir):
    def test_accepts_scoped_claim(self):
        check_scope(rank_claim())

    def test_refuses_wider_scope(self):
        with self.assertRaises(ScopeRefused):
            check_scope(rank_claim({"applies_to": "all graphs"}))

    def test_refuses_exact_connection_rank(self):
        with self.assertRaises(ScopeRefused):
            check_scope(rank_claim({"bound_on_connection_rank": "exact"}))
        with self.assertRaises(ScopeRefused):
            check_scope(rank_claim({"connection_rank": 3}))
        with self.assertRaises(ScopeRefused):
            check_scope(rank_claim(text="So the connection rank is 3."))
        with self.assertRaises(ScopeRefused):
            check_scope(rank_claim(text="The connection rank of p at k = 1 equals exactly 3."))

    def test_refuses_unknown_statement_type(self):
        c = make_claim({"type": "finding", "applies_to": "census:x"}, "a finding", "census:x", "computed", ev(),
        gives="yes")
        with self.assertRaises(ScopeRefused):
            check_scope(c)

    def test_report_refuses_whole_store_with_one_bad_claim(self):
        path = os.path.join(self.dir, "claims.jsonl")
        s = Store(path, fresh=True)
        s.append(rank_claim())
        text = build_report(path, os.path.join(self.dir, "none.jsonl"))
        self.assertIn("Over Q", text)
        s.append(rank_claim({"applies_to": "every graph"}))
        with self.assertRaises(ScopeRefused):
            build_report(path, os.path.join(self.dir, "none.jsonl"))


if __name__ == "__main__":
    unittest.main()
