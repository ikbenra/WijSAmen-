import tempfile
from pathlib import Path
import unittest
from checkpoint_store_v01 import commit
from reconcile_store_v01 import request, status


class ReconcileTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.parent = commit(self.root, {"base": 1})
        self.req = request("op1", self.parent, {"new": 2})
        self.receipt = commit(self.root, self.req, self.parent)

    def test_candidate_and_independent_confirmation_are_distinct(self):
        self.assertEqual(status(self.root, self.req)["status"], "recorded_unconfirmed")
        answer = status(self.root, self.req, self.receipt)
        self.assertEqual(answer["status"], "confirmed_current")
        self.assertFalse(answer["authority_to_execute"])

    def test_repeated_status_does_not_change_files(self):
        before = {p.name: p.read_bytes() for p in self.root.iterdir()}
        self.assertEqual(status(self.root, self.req), status(self.root, self.req))
        self.assertEqual(before, {p.name: p.read_bytes() for p in self.root.iterdir()})

    def test_payload_and_parent_conflict(self):
        for req in (request("op1", self.parent, {"other": 3}), request("op1", None, {"new": 2}), request("op1", self.parent, {"new": 2.0})):
            with self.assertRaises(ValueError): status(self.root, req)

    def test_duplicate_operation_id_refused(self):
        commit(self.root, self.req, self.receipt)
        with self.assertRaises(ValueError): status(self.root, self.req)

    def test_superseded_is_not_current(self):
        end = commit(self.root, {"next": 3}, self.receipt)
        self.assertEqual(status(self.root, self.req, end)["status"], "recorded_superseded")
        with self.assertRaises(ValueError): status(self.root, self.req, self.receipt)

    def test_valid_tail_omission_detected_by_independent_end(self):
        end = commit(self.root, {"next": 3}, self.receipt)
        (self.root / "000000000003.commit.json").rename(self.root / "omitted.fixture")
        with self.assertRaises(ValueError): status(self.root, self.req, end)
        self.assertEqual(status(self.root, self.req)["status"], "recorded_unconfirmed")

    def test_missing_operation_is_unconfirmed(self):
        answer = status(self.root, request("missing", self.parent, {}), self.receipt)
        self.assertEqual(answer["status"], "not_found_unconfirmed")
        self.assertIsNone(answer["receipt"])

    def test_invalid_request_and_marker_refused(self):
        for op in ("", "../op", "x" * 81):
            with self.assertRaises(ValueError): request(op, self.parent, {})
        with self.assertRaises(ValueError): status(self.root, self.req, "bad")
        with self.assertRaises(ValueError): status(self.root, {})


if __name__ == "__main__": unittest.main()
