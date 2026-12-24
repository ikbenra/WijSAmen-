import hashlib
import json
import unittest
from fractions import Fraction

from core import advance, start_cursor
from cursor_recovery import GENESIS_HASH, encode_snapshot, make_advance_event, replay_tail


def lines(*events):
    return ''.join(json.dumps(event) + '\n' for event in events)


class CursorRecoveryTests(unittest.TestCase):
    def test_snapshot_and_valid_tail_in_three_bases(self):
        for base in (2, 10, 16):
            with self.subTest(base=base):
                initial = start_cursor(Fraction(11, 46), base)
                first, checkpoint = make_advance_event(initial, 1, GENESIS_HASH, 1)
                second, middle = make_advance_event(checkpoint, 2, first['event_hash'], 2)
                third, final = make_advance_event(middle, 3, second['event_hash'], 3)
                snapshot = encode_snapshot(checkpoint, 1, first['event_hash'])
                result = replay_tail(snapshot, lines(second, third))
                self.assertIsNone(result.error)
                self.assertEqual(result.cursor, advance(initial, 6))
                self.assertEqual(result.cursor, final)
                self.assertEqual((result.sequence, result.last_hash), (3, third['event_hash']))
                self.assertEqual(result, replay_tail(snapshot, lines(second, third)))
                stale = replay_tail(encode_snapshot(initial, 0, GENESIS_HASH), lines(second, third))
                self.assertEqual(stale.error, 'SEQUENCE_MISMATCH')
                self.assertEqual(stale.cursor, initial)
                self.assertEqual(replay_tail(encode_snapshot(final, 3, result.last_hash), '').cursor, final)

    def test_foreign_chain_with_identical_state_is_rejected(self):
        initial = start_cursor(Fraction(11, 46), 2)
        first, checkpoint = make_advance_event(initial, 1, GENESIS_HASH, 1)
        # A different valid history reaches the very same state using a no-op.
        alternative, same = make_advance_event(checkpoint, 1, GENESIS_HASH, 0)
        self.assertEqual(checkpoint, same)
        foreign, _ = make_advance_event(same, 2, alternative['event_hash'], 2)
        result = replay_tail(encode_snapshot(checkpoint, 1, first['event_hash']), lines(foreign))
        self.assertEqual(result.error, 'CHAIN_HASH_MISMATCH')
        self.assertEqual((result.cursor, result.sequence, result.last_hash),
                         (checkpoint, 1, first['event_hash']))

    def test_failure_retains_the_verified_prefix(self):
        initial = start_cursor(Fraction(11, 46), 10)
        first, checkpoint = make_advance_event(initial, 1, GENESIS_HASH, 1)
        second, middle = make_advance_event(checkpoint, 2, first['event_hash'], 2)
        third, _ = make_advance_event(middle, 3, second['event_hash'], 3)
        snapshot = encode_snapshot(checkpoint, 1, first['event_hash'])
        altered = {**third, 'steps': 4}
        cases = (
            (lines(second, second), 'SEQUENCE_MISMATCH'),
            (lines(second, altered), 'EVENT_HASH_MISMATCH'),
            (lines(second) + '{"schema":', None),
        )
        for tail, expected_error in cases:
            with self.subTest(tail=tail):
                result = replay_tail(snapshot, tail)
                self.assertIsNotNone(result.error)
                if expected_error:
                    self.assertEqual(result.error, expected_error)
                self.assertEqual(result.error_line, 2)
                self.assertEqual((result.cursor, result.sequence, result.last_hash),
                                 (middle, 2, second['event_hash']))

    def test_rehashed_wrong_transition_is_rejected(self):
        initial = start_cursor(Fraction(11, 46), 16)
        first, checkpoint = make_advance_event(initial, 1, GENESIS_HASH, 1)
        event, _ = make_advance_event(checkpoint, 2, first['event_hash'], 2)
        event['steps'] = 1
        # Independently rehash: a consistent hash must still obey the numerical transition.
        payload = {key: value for key, value in event.items() if key != 'event_hash'}
        event['event_hash'] = hashlib.sha256(json.dumps(
            payload, sort_keys=True, separators=(',', ':'), ensure_ascii=True,
        ).encode('ascii')).hexdigest()
        result = replay_tail(encode_snapshot(checkpoint, 1, first['event_hash']), lines(event))
        self.assertEqual(result.error, 'TRANSITION_MISMATCH')
        self.assertEqual(result.cursor, checkpoint)

    def test_snapshot_shape_and_duplicate_fields_are_rejected(self):
        for payload in (b'null', b'{"version":1,"version":1}', b'{"version":true}', b'{'):
            with self.subTest(payload=payload), self.assertRaises(ValueError):
                replay_tail(payload, '')


if __name__ == '__main__':
    unittest.main()
