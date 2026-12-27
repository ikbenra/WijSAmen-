import json
import unittest
from fractions import Fraction
from unittest.mock import patch

from core import start_cursor
from cursor_recovery import GENESIS_HASH, encode_snapshot, make_advance_event
from snapshot_guard import replay_pinned_snapshot, snapshot_digest
from tail_end_guard import replay_expected_end


def fixture(base):
    first, state1 = make_advance_event(start_cursor(Fraction(11, 46), base), 1, GENESIS_HASH, 1)
    second, state3 = make_advance_event(state1, 2, first['event_hash'], 2)
    third, state6 = make_advance_event(state3, 3, second['event_hash'], 3)
    return encode_snapshot(state1, 1, first['event_hash']), second, third, state3, state6


def lines(*events):
    return ''.join(json.dumps(event) + '\n' for event in events)


class TailEndGuardTests(unittest.TestCase):
    def test_complete_recovery_in_each_base(self):
        for base in (2, 10, 16):
            with self.subTest(base=base):
                snapshot, second, third, _, final = fixture(base)
                reference = dict(expected_digest=snapshot_digest(snapshot),
                                 expected_sequence=3, expected_last_hash=third['event_hash'])
                result = replay_expected_end(snapshot, lines(second, third), **reference)
                self.assertIsNone(result.error)
                self.assertEqual(result.cursor, final)
                self.assertEqual(result.sequence, 3)
                self.assertEqual(result.last_hash, third['event_hash'])
                self.assertEqual(result, replay_expected_end(snapshot, lines(second, third), **reference))
                anchor = json.loads(snapshot)
                empty = replay_expected_end(snapshot, '', expected_digest=reference['expected_digest'],
                                            expected_sequence=1, expected_last_hash=anchor['last_hash'])
                self.assertIsNone(empty.error)

    def test_omitted_final_event_retains_prefix_but_is_incomplete(self):
        for base in (2, 10, 16):
            snapshot, second, third, _, _ = fixture(base)
            digest = snapshot_digest(snapshot)
            for tail, index, sequence in ((lines(second), 3, 2), ('', 1, 1)):
                with self.subTest(base=base, tail=tail):
                    legacy = replay_pinned_snapshot(snapshot, tail, expected_digest=digest)
                    self.assertIsNone(legacy.error)
                    result = replay_expected_end(snapshot, tail, expected_digest=digest,
                                                 expected_sequence=3, expected_last_hash=third['event_hash'])
                    self.assertEqual(result.error, 'TAIL_END_SEQUENCE_MISMATCH')
                    self.assertIsNone(result.error_line)
                    self.assertEqual(result.cursor, legacy.cursor)
                    self.assertEqual((result.cursor.index, result.sequence), (index, sequence))
                    self.assertEqual(result.last_hash, legacy.last_hash)

    def test_matching_sequence_with_wrong_hash_is_incomplete(self):
        snapshot, second, third, _, final = fixture(2)
        result = replay_expected_end(snapshot, lines(second, third), expected_digest=snapshot_digest(snapshot),
                                     expected_sequence=3, expected_last_hash=GENESIS_HASH)
        self.assertEqual(result.error, 'TAIL_END_HASH_MISMATCH')
        self.assertEqual(result.cursor, final)
        self.assertEqual(result.last_hash, third['event_hash'])

    def test_existing_replay_errors_and_snapshot_guard_are_preserved(self):
        snapshot, second, third, middle, _ = fixture(10)
        result = replay_expected_end(snapshot, lines(second, second), expected_digest=snapshot_digest(snapshot),
                                     expected_sequence=3, expected_last_hash=third['event_hash'])
        self.assertEqual((result.error, result.error_line), ('SEQUENCE_MISMATCH', 2))
        self.assertEqual(result.cursor, middle)
        with self.assertRaisesRegex(ValueError, 'SNAPSHOT_DIGEST_MISMATCH'):
            replay_expected_end(snapshot + b'\n', lines(second, third), expected_digest=snapshot_digest(snapshot),
                                expected_sequence=3, expected_last_hash=third['event_hash'])

    def test_invalid_terminal_reference_is_rejected_before_replay(self):
        snapshot, second, third, _, _ = fixture(16)
        for sequence, last_hash in ((True, GENESIS_HASH), (-1, GENESIS_HASH), (3, 'bad'), (3, None)):
            with self.subTest(sequence=sequence, last_hash=last_hash), patch('tail_end_guard.replay_pinned_snapshot') as replay:
                with self.assertRaises(ValueError):
                    replay_expected_end(snapshot, lines(second, third), expected_digest=snapshot_digest(snapshot),
                                        expected_sequence=sequence, expected_last_hash=last_hash)
                replay.assert_not_called()


if __name__ == '__main__':
    unittest.main()
