import unittest
from context_overlay_v01 import Overlay, Rule
from shared_overlay_v01 import Transfer
from lease_overlay_v01 import Lease, LeaseArm


class LeaseTests(unittest.TestCase):
    def setUp(self):
        self.base = Rule((1, 2, 1))
        self.arm = LeaseArm(self.base)
        self.source = Transfer.originate(Overlay("B", self.base.fingerprint(), Rule((0, 0, 0), 0)))
        self.msg = Lease(self.source, 1, 0, 3)
        self.x = (0, 0, 0)

    def test_expiry_boundary_and_history(self):
        self.assertTrue(self.arm.install(self.msg))
        self.arm.advance(2)
        self.assertEqual(self.arm.predict(self.x, "B"), 1)
        self.arm.advance(3)
        self.assertEqual(self.arm.predict(self.x, "B"), 0)
        self.assertEqual(self.arm.history, [self.msg])
        self.assertEqual(self.arm.arm.base, self.base)

    def test_replay_does_not_extend_deadline(self):
        self.arm.install(self.msg)
        self.arm.advance(2)
        self.assertTrue(self.arm.install(self.msg))
        self.arm.advance(3)
        self.assertFalse(self.arm.install(self.msg))
        self.assertEqual(self.arm.rejection_reason, "expired")
        self.assertEqual(self.arm.predict(self.x, "B"), 0)

    def test_future_and_clock_regression(self):
        self.assertFalse(self.arm.install(Lease(self.source, 2, 1, 4)))
        self.assertEqual(self.arm.rejection_reason, "future")
        self.arm.advance(2)
        with self.assertRaises(ValueError):
            self.arm.advance(1)
        for invalid in (True, -1, 1.5):
            with self.assertRaises(ValueError):
                self.arm.advance(invalid)

    def test_epoch_conflict_cannot_renew_lease(self):
        self.arm.install(self.msg)
        self.assertFalse(self.arm.install(Lease(self.source, 1, 0, 100)))
        self.assertEqual(self.arm.rejection_reason, "epoch_conflict")

    def test_new_epoch_recovers_after_expiry(self):
        self.arm.install(self.msg)
        self.arm.advance(4)
        self.assertEqual(self.arm.predict(self.x, "B"), 0)
        self.assertTrue(self.arm.install(Lease(self.source, 2, 4, 7)))
        self.assertEqual(self.arm.predict(self.x, "B"), 1)

    def test_retirement_prevents_new_epoch_revival(self):
        self.arm.install(self.msg)
        self.arm.retire_root(self.source.root)
        self.assertFalse(self.arm.install(Lease(self.source, 2, 0, 10)))
        self.assertEqual(self.arm.rejection_reason, "retired")
        self.assertEqual(self.arm.predict(self.x, "B"), 0)

    def test_healthy_other_context_survives_expiry_and_retirement(self):
        healthy = Transfer.originate(Overlay("A", self.base.fingerprint(), self.source.local.rule))
        self.arm.install(Lease(healthy, 0, 0, 10))
        self.arm.install(self.msg)
        self.arm.advance(3)
        self.arm.retire_root(self.source.root)
        self.assertEqual(self.arm.predict(self.x, "A"), 1)

    def test_epoch_ablation_exposes_old_but_unexpired_message(self):
        newer = Transfer.originate(Overlay("B", self.base.fingerprint(), self.base))
        old = Lease(self.source, 1, 0, 10)
        fresh = Lease(newer, 2, 1, 10)
        results = []
        for enabled in (True, False):
            arm = LeaseArm(self.base, enforce_epochs=enabled)
            arm.advance(1)
            arm.install(fresh)
            accepted = arm.install(old)
            results.append((accepted, arm.predict(self.x, "B")))
        self.assertEqual(results, [(False, 0), (True, 1)])

    def test_unlimited_baseline_remains_active(self):
        self.arm.install(Lease(self.source, 1, 0, None))
        self.arm.advance(10000)
        self.assertEqual(self.arm.predict(self.x, "B"), 1)

    def test_invalid_leases(self):
        for epoch, issued, expiry in [(True, 0, 3), (0, -1, 3), (0, 3, 3), (0, 0, 1.5)]:
            with self.assertRaises(ValueError):
                Lease(self.source, epoch, issued, expiry)


if __name__ == "__main__":
    unittest.main()
