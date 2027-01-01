import json
import unittest
from fractions import Fraction
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from core import start_cursor
from cursor_recovery import GENESIS_HASH, encode_snapshot, make_advance_event, replay_tail
from snapshot_guard import replay_pinned_snapshot, snapshot_digest


def history(base):
    first, state1 = make_advance_event(start_cursor(Fraction(11, 46), base), 1, GENESIS_HASH, 1)
    second, state3 = make_advance_event(state1, 2, first['event_hash'], 2)
    third, state6 = make_advance_event(state3, 3, second['event_hash'], 3)
    fourth, state7 = make_advance_event(state6, 4, third['event_hash'], 1)
    return (
        encode_snapshot(state1, 1, first['event_hash']), json.dumps(second) + '\n',
        encode_snapshot(state6, 3, third['event_hash']), json.dumps(fourth) + '\n', state7,
    )


class SnapshotGuardTests(unittest.TestCase):
    def test_retained_digest_recovers_current_tail(self):
        for base in (2, 10, 16):
            with self.subTest(base=base), TemporaryDirectory() as directory:
                _, _, current, tail, expected = history(base)
                reference = Path(directory) / 'expected.sha256'
                reference.write_text(snapshot_digest(current), encoding='ascii')
                result = replay_pinned_snapshot(current, tail, expected_digest=reference.read_text('ascii'))
                self.assertIsNone(result.error)
                self.assertEqual(result.cursor, expected)
                self.assertEqual(result.sequence, 4)
                self.assertEqual(result, replay_pinned_snapshot(
                    current, tail, expected_digest=reference.read_text('ascii'),
                ))

    def test_replacing_snapshot_and_tail_is_rejected_before_replay(self):
        for base in (2, 10, 16):
            with self.subTest(base=base), TemporaryDirectory() as directory:
                old, old_tail, current, current_tail, _ = history(base)
                legacy = replay_tail(old, old_tail)
                self.assertIsNone(legacy.error)
                self.assertEqual(legacy.cursor.index, 3)
                root = Path(directory)
                reference = root / 'expected.sha256'
                reference.write_text(snapshot_digest(current), encoding='ascii')
                snapshot_file, tail_file = root / 'snapshot.json', root / 'tail.jsonl'
                snapshot_file.write_bytes(current)
                tail_file.write_text(current_tail, encoding='utf-8')
                snapshot_file.write_bytes(old)
                tail_file.write_text(old_tail, encoding='utf-8')
                with patch('snapshot_guard.replay_tail') as replay:
                    with self.assertRaisesRegex(ValueError, 'SNAPSHOT_DIGEST_MISMATCH'):
                        replay_pinned_snapshot(
                            snapshot_file.read_bytes(), tail_file.read_text('utf-8'),
                            expected_digest=reference.read_text('ascii'),
                        )
                    replay.assert_not_called()
                self.assertEqual(reference.read_text('ascii'), snapshot_digest(current))

    def test_exact_byte_policy_rejects_reformatting(self):
        _, _, current, tail, _ = history(2)
        changed = current + b'\n'
        self.assertIsNone(replay_tail(changed, tail).error)
        with self.assertRaisesRegex(ValueError, 'SNAPSHOT_DIGEST_MISMATCH'):
            replay_pinned_snapshot(changed, tail, expected_digest=snapshot_digest(current))

    def test_invalid_reference_is_rejected(self):
        _, _, current, tail, _ = history(2)
        for invalid in (None, b'0' * 64, '', '0' * 63, 'A' * 64, 'g' * 64):
            with self.subTest(invalid=invalid), patch('snapshot_guard.replay_tail') as replay:
                with self.assertRaisesRegex(ValueError, 'INVALID_EXPECTED_DIGEST'):
                    replay_pinned_snapshot(current, tail, expected_digest=invalid)
                replay.assert_not_called()

    def test_matching_digest_still_requires_valid_recovery(self):
        _, old_tail, current, _, _ = history(16)
        result = replay_pinned_snapshot(current, old_tail, expected_digest=snapshot_digest(current))
        self.assertEqual(result.error, 'SEQUENCE_MISMATCH')
        self.assertEqual(result.cursor.index, 6)
        self.assertEqual(result.sequence, 3)
        with self.assertRaises(ValueError):
            replay_pinned_snapshot(b'{', '', expected_digest=snapshot_digest(b'{'))


if __name__ == '__main__':
    unittest.main()
