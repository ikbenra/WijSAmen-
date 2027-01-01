import json
from pathlib import Path
import tempfile
import unittest

from checkpoint_store_v01 import commit, recover, scan
from storage_probe_v01 import pair_write, pair_read


class CheckpointStoreTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.old = {"events": ["original"]}
        self.receipt = commit(self.root, self.old)

    def test_roundtrip_preserves_history_and_rejects_stale_receipt(self):
        old_files = {p.name: p.read_bytes() for p in self.root.iterdir()}
        new = {"events": ["original", "new"]}
        after = commit(self.root, new, self.receipt)
        self.assertEqual(recover(self.root, after), new)
        self.assertEqual(len(scan(self.root)), 2)
        for name, content in old_files.items():
            self.assertEqual((self.root / name).read_bytes(), content)
        with self.assertRaises(ValueError):
            recover(self.root, self.receipt)

    def test_old_writer_cannot_publish_new_generation(self):
        commit(self.root, {"new": 1}, self.receipt)
        before = set(self.root.iterdir())
        with self.assertRaises(ValueError):
            commit(self.root, {"new": 2}, self.receipt)
        self.assertEqual(set(self.root.iterdir()), before)

    def test_partial_stage_and_orphan_object_do_not_change_confirmed_state(self):
        (self.root / ".stage-interrupted").write_bytes(b'{"partial":')
        (self.root / ("f" * 64 + ".snapshot.json")).write_bytes(b"orphan")
        self.assertEqual(recover(self.root, self.receipt), self.old)

    def test_corrupted_committed_payload_refused(self):
        path = next(self.root.glob("*.snapshot.json"))
        path.write_text('{"changed":true}')  # confined fault injection fixture
        with self.assertRaises(ValueError):
            recover(self.root, self.receipt)

    def test_truncated_manifest_refused(self):
        path = next(self.root.glob("*.commit.json"))
        path.write_text(path.read_text()[:-3])
        with self.assertRaises(ValueError):
            recover(self.root, self.receipt)

    def test_generation_gap_refused(self):
        path = next(self.root.glob("*.commit.json"))
        path.rename(self.root / "000000000002.commit.json")
        with self.assertRaises(ValueError):
            recover(self.root, self.receipt)

    def test_missing_receipt_and_bad_input_refused(self):
        for receipt in (None, "", "g" * 64):
            with self.assertRaises(ValueError):
                recover(self.root, receipt)
        for value in ([], {"bad": float("nan")}):
            with self.assertRaises(ValueError):
                commit(self.root, value, self.receipt)
        self.assertEqual(recover(self.root, self.receipt), self.old)

    def test_pair_omission_control_exposes_false_old_confirmation(self):
        pair = self.root / "pair"
        before = pair_write(pair, self.old)
        (pair / "state.json").write_text(json.dumps({"new": True}))
        with self.assertRaises(ValueError):
            pair_read(pair, before)
        self.assertEqual(pair_read(pair, before, strict=False), {"new": True})


if __name__ == "__main__":
    unittest.main()
