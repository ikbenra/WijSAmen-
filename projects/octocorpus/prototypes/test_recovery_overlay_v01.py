import copy
import json
import unittest
from context_overlay_v01 import Overlay, Rule
from shared_overlay_v01 import Transfer
from lease_overlay_v01 import Lease
from recovery_overlay_v01 import RecoverableArm, digest


class RecoveryTests(unittest.TestCase):
    def setUp(self):
        self.base = Rule((1, 2, 1))
        self.transfer = Transfer.originate(Overlay("B", self.base.fingerprint(), Rule((0, 0, 0), 0)))
        self.lease = Lease(self.transfer, 1, 0, 5)
        self.arm = RecoverableArm(self.base)
        self.arm.observe(0)
        self.assertTrue(self.arm.install(self.lease))
        self.snapshot = self.arm.snapshot()
        self.anchor = digest(self.snapshot)

    def test_roundtrip_expiry_and_offline_time(self):
        snap = json.loads(json.dumps(self.snapshot))
        recovered = RecoverableArm.restore(snap, self.anchor, self.base, 5)
        self.assertEqual(recovered.predict((0, 0, 0), "B"), 0)
        self.assertEqual(self.snapshot, snap)
        self.assertEqual(recovered.arm.arm.base, self.base)
        self.assertIn(self.transfer.root, recovered.arm.arm.arm.history)

    def test_lower_epoch_rejected_after_replay(self):
        self.arm.observe(2)
        self.arm.install(Lease(self.transfer, 4, 0, 100))
        snap = self.arm.snapshot()
        recovered = RecoverableArm.restore(snap, digest(snap), self.base, 6)
        self.assertFalse(recovered.install(Lease(self.transfer, 3, 0, 100)))
        self.assertEqual(recovered.rejection_reason, "stale_epoch")

    def test_retirement_survives_higher_epoch(self):
        self.arm.retire_root(self.transfer.root)
        snap = self.arm.snapshot()
        recovered = RecoverableArm.restore(snap, digest(snap), self.base, 6)
        self.assertFalse(recovered.install(Lease(self.transfer, 9, 0, 100)))
        self.assertEqual(recovered.rejection_reason, "retired")

    def test_current_anchor_rejects_old_valid_snapshot(self):
        self.arm.observe(6)
        latest = self.arm.snapshot()
        with self.assertRaises(ValueError):
            RecoverableArm.restore(self.snapshot, digest(latest), self.base, 6)

    def test_tampering_truncation_and_missing_anchor(self):
        changed = copy.deepcopy(self.snapshot)
        changed["events"] = changed["events"][:-1]
        for snapshot, anchor in ((changed, self.anchor), (self.snapshot, None)):
            with self.assertRaises(ValueError):
                RecoverableArm.restore(snapshot, anchor, self.base, 6)
        with self.assertRaises(json.JSONDecodeError):
            json.loads(json.dumps(self.snapshot)[:-2])

    def test_wrong_base_intent_and_error_bound_rejected(self):
        with self.assertRaises(ValueError):
            RecoverableArm.restore(self.snapshot, self.anchor, Rule((0, 2, 0)), 6)
        for key, value in (("intent", "other"), ("error_bound", 2)):
            snap = copy.deepcopy(self.snapshot)
            snap[key] = value
            with self.assertRaises(ValueError):
                RecoverableArm.restore(snap, digest(snap), self.base, 6)

    def test_invalid_replay_with_matching_digest_rejected(self):
        snap = copy.deepcopy(self.snapshot)
        snap["events"].append(["unknown", None])
        with self.assertRaises(ValueError):
            RecoverableArm.restore(snap, digest(snap), self.base, 6)
        snap = copy.deepcopy(self.snapshot)
        snap["events"] = [snap["events"][1]]  # accepted lease without clock
        with self.assertRaises(ValueError):
            RecoverableArm.restore(snap, digest(snap), self.base, 6)

    def test_conservative_future_and_early_expiry(self):
        self.arm.observe(3)  # real2, +1 error; upper4
        self.assertEqual(self.arm.predict((0, 0, 0), "B"), 1)
        self.arm.observe(4)  # real3, +1 error; upper5, early fallback
        self.assertEqual(self.arm.predict((0, 0, 0), "B"), 0)
        self.assertFalse(self.arm.install(Lease(self.transfer, 2, 4, 100)))
        self.assertEqual(self.arm.rejection_reason, "uncertain_future")

    def test_clock_reset_cannot_lower_recorded_upper_bound(self):
        self.arm.observe(6)
        self.arm.observe(0)
        self.assertEqual(self.arm.predict((0, 0, 0), "B"), 0)

    def test_fresh_valid_lease_recovers_healthy_context_preserved(self):
        healthy = Transfer.originate(Overlay("A", self.base.fingerprint(), Rule((0, 0, 0), 0)))
        self.arm.install(Lease(healthy, 0, 0, 100))
        snap = self.arm.snapshot()
        recovered = RecoverableArm.restore(snap, digest(snap), self.base, 6)
        self.assertEqual(recovered.predict((0, 0, 0), "A"), 1)
        recovered.observe(10)
        self.assertTrue(recovered.install(Lease(self.transfer, 2, 8, 20)))
        self.assertEqual(recovered.predict((0, 0, 0), "B"), 1)


if __name__ == "__main__":
    unittest.main()
