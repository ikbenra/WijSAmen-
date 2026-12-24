"""Behavioral lifecycle and adversarial message-order contract tests."""
import unittest

from context_overlay_v01 import Overlay, Rule
from shared_overlay_v01 import LineageArm, SharedNodule, Transfer
from transfer_probe_v01 import observations, reference


class SharedOverlayTests(unittest.TestCase):
    def setUp(self):
        self.source_base = Rule((0, 2, 0))
        self.target_base = Rule((2, 0, 0))
        self.source = Transfer.originate(Overlay("B", self.source_base.fingerprint(),
                                                Rule((-1, -2, -1), -1)))
        self.target = LineageArm(self.target_base)
        self.payload = self.source.rebase(self.target_base)
        self.xs = observations(57001)

    def test_rebase_changes_local_version_but_preserves_source(self):
        self.assertNotEqual(self.payload.local.version(), self.source.root)
        self.assertEqual(self.payload.root, self.source.root)
        self.assertEqual(self.payload.source, self.source.source)

    def test_source_retirement_restores_independent_base_oracle(self):
        version = self.target.install(self.payload)
        expected = [reference((2, 0, 0), x) for x in self.xs]
        self.assertNotEqual([self.target.predict(x, "B") for x in self.xs], expected)
        self.target.retire_root(self.source.root)
        self.assertEqual([self.target.predict(x, "B") for x in self.xs], expected)
        self.assertIn(version, self.target.arm.history)
        self.assertEqual(self.target.base, self.target_base)

    def test_retirement_before_payload_prevents_reordered_reactivation(self):
        self.target.retire_root(self.source.root)
        with self.assertRaisesRegex(ValueError, "retired"):
            self.target.install(self.payload)
        self.assertEqual(self.target.arm.history, {})

    def test_duplicate_retirement_and_stale_delivery(self):
        self.target.install(self.payload)
        for _ in range(3):
            self.target.retire_root(self.source.root)
        with self.assertRaisesRegex(ValueError, "retired"):
            self.target.install(self.payload)

    def test_healthy_newer_overlay_same_context_survives(self):
        self.target.install(self.payload)
        healthy = Transfer.originate(Overlay("B", self.target_base.fingerprint(),
                                             Rule((0, 0, 0), 0)))
        self.target.install(healthy)
        self.target.retire_root(self.source.root)
        self.assertEqual([self.target.predict(x, "B") for x in self.xs], [1] * 64)

    def test_distinct_sources_same_payload_preserve_union_of_dependencies(self):
        self.target.install(self.payload)
        second = Transfer.originate(Overlay("B", Rule((1, 1, 1)).fingerprint(),
                                            self.source.source.rule)).rebase(self.target_base)
        self.target.install(second)
        self.target.retire_root(second.root)
        self.assertEqual([self.target.predict(x, "B") for x in self.xs],
                         [reference((2, 0, 0), x) for x in self.xs])
        with self.assertRaisesRegex(ValueError, "retired"):
            self.target.install(self.payload)

    def test_wrong_parent_and_missing_lineage_do_not_mutate_arm(self):
        with self.assertRaises(ValueError):
            self.target.install(self.source)
        with self.assertRaises(ValueError):
            self.target.install(self.payload.local)
        self.assertEqual(self.target.arm.history, {})
        self.assertEqual(self.target.lineage, {})

    def test_transfer_cannot_change_rule_or_context(self):
        with self.assertRaises(ValueError):
            Transfer(self.source.source, Overlay("A", self.target_base.fingerprint(),
                                                self.source.source.rule))
        with self.assertRaises(ValueError):
            Transfer(self.source.source, Overlay("B", self.target_base.fingerprint(),
                                                Rule((0, 0, 0))))

    def test_partition_has_residual_effect_until_synchronization(self):
        head = SharedNodule()
        head.publish(self.source)
        self.target.install(head.transfer(self.source.root, self.target_base))
        head.retire_root(self.source.root)
        expected = [reference((2, 0, 0), x) for x in self.xs]
        self.assertNotEqual([self.target.predict(x, "B") for x in self.xs], expected)
        self.assertEqual(head.synchronize(self.target), 1)
        self.assertEqual([self.target.predict(x, "B") for x in self.xs], expected)
        self.assertIn(self.source.root, head.history)

    def test_head_tombstone_prevents_old_publication_and_transfer(self):
        head = SharedNodule()
        head.publish(self.source)
        head.retire_root(self.source.root)
        head.retire_root(self.source.root)
        with self.assertRaises(ValueError):
            head.publish(self.source)
        with self.assertRaises(ValueError):
            head.transfer(self.source.root, self.target_base)

    def test_invalid_tombstone_rejected_without_state_change(self):
        for bad in (None, "", "g" * 64):
            with self.assertRaises(ValueError):
                self.target.retire_root(bad)
        self.assertEqual(self.target.retired_roots, set())


if __name__ == "__main__":
    unittest.main()
