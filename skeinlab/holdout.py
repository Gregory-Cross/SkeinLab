"""The one-look held-out protocol (PLAN.md section 6).

HeldOut(items, log_path, store_ids) wraps one census split. Its id is "split:" + SHA-256 of
the canonical JSON of the items. Creating it appends a "created" line to the look log. It
allows one look(frozen_query_ids) call: every query id must already be a claim id in the store
(queries are frozen by writing them as claims before the look); the look appends a "look" line
naming the split and the queries, then returns the items. A second look raises HoldoutError,
whether through the same object or through a new object for the same split in the same log
(the log is read back before each look). A new split is a new object with a new id.

Python cannot enforce use-once the way Loom's checker would; the object and its log stand in,
and the report prints the log.
"""
import os

from .util import canonical_json, loads_strict, sha256_of_obj


class HoldoutError(RuntimeError):
    pass


def read_log(log_path):
    if not os.path.exists(log_path):
        return []
    with open(log_path, "r", encoding="utf-8", newline="") as fh:
        return [loads_strict(line) for line in fh if line.strip()]


def _append(log_path, entry):
    parent = os.path.dirname(log_path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    entry = dict(entry)
    entry["seq"] = len(read_log(log_path)) + 1
    with open(log_path, "a", encoding="utf-8", newline="\n") as fh:
        fh.write(canonical_json(entry) + "\n")


class HeldOut:
    def __init__(self, items, log_path, store_ids):
        self._items = items
        self.split_id = "split:" + sha256_of_obj(items)
        self.log_path = log_path
        self._store_ids = store_ids
        self._looked = False
        if any(e.get("split") == self.split_id and e.get("event") == "look"
               for e in read_log(log_path)):
            raise HoldoutError("split " + self.split_id + " was already looked at")
        _append(log_path, {"event": "created", "split": self.split_id, "size": len(items)})

    def look(self, frozen_query_ids):
        if self._looked:
            raise HoldoutError("second look at " + self.split_id)
        if any(e.get("split") == self.split_id and e.get("event") == "look"
               for e in read_log(self.log_path)):
            raise HoldoutError("split " + self.split_id + " was already looked at")
        queries = list(frozen_query_ids)
        if not queries:
            raise HoldoutError("a look needs at least one frozen query")
        unknown = [q for q in queries if q not in self._store_ids]
        if unknown:
            raise HoldoutError("queries not frozen in the store before the look: " + ", ".join(unknown))
        self._looked = True
        _append(self.log_path, {"event": "look", "split": self.split_id, "queries": sorted(queries)})
        return self._items
