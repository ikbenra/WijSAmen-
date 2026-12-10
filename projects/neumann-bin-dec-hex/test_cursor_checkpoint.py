import json
import unittest
from dataclasses import replace
from fractions import Fraction

from core import advance, start_cursor
from cursor_checkpoint import decode_cursor_checkpoint, encode_cursor_checkpoint


class CursorCheckpointTests(unittest.TestCase):
    def test_exact_roundtrip_and_continuation(self):
        for value in (Fraction(0), Fraction(5, 8), Fraction(11, 46)):
            for base in (2, 10, 16):
                for index in (0, 1, 7):
                    with self.subTest(value=value, base=base, index=index):
                        original = advance(start_cursor(value, base), index)
                        payload = encode_cursor_checkpoint(original)
                        restored = decode_cursor_checkpoint(payload)
                        self.assertEqual(restored, original)
                        self.assertEqual(encode_cursor_checkpoint(restored), payload)
                        self.assertEqual(decode_cursor_checkpoint(payload), restored)
                        self.assertEqual(advance(restored, 3), advance(original, 3))

    def test_modified_remainder_is_rejected(self):
        for base, remainder in ((2, 22), (10, 18), (16, 38)):
            with self.subTest(base=base):
                current = advance(start_cursor(Fraction(11, 46), base), 1)
                self.assertEqual(current.remainder, remainder)
                payload = encode_cursor_checkpoint(current)
                data = json.loads(payload)
                data['remainder'] += 1
                with self.assertRaisesRegex(ValueError, 'Corrupted cursor'):
                    decode_cursor_checkpoint(json.dumps(data).encode())
                self.assertEqual(encode_cursor_checkpoint(current), payload)
                with self.assertRaisesRegex(ValueError, 'Corrupted cursor'):
                    encode_cursor_checkpoint(replace(current, remainder=remainder + 1))

    def test_equal_phase_preserves_distinct_indices(self):
        start = start_cursor(Fraction(1, 3), 2)
        earlier, later = advance(start, 2), advance(start, 4)
        self.assertEqual(earlier.remainder, later.remainder)
        restored = decode_cursor_checkpoint(encode_cursor_checkpoint(later))
        self.assertEqual(restored.index, 4)
        self.assertNotEqual(restored, earlier)

    def test_rejects_malformed_checkpoints(self):
        valid = json.loads(encode_cursor_checkpoint(start_cursor(Fraction(11, 46), 2)))
        invalid = [None, [], {'version': 1}]
        for changes in (
            {'version': 2}, {'denominator': 0}, {'denominator': -46},
            {'numerator': 22, 'denominator': 92}, {'numerator': -11},
            {'numerator': 46}, {'index': -1}, {'index': True},
            {'remainder': 11.0}, {'remainder': 46}, {'base': 8}, {'extra': 0},
        ):
            invalid.append({**valid, **changes})
        for data in invalid:
            with self.subTest(data=data), self.assertRaises(ValueError):
                decode_cursor_checkpoint(json.dumps(data).encode())
        with self.assertRaises(ValueError):
            decode_cursor_checkpoint(b'{"version":1,"version":1}')
        with self.assertRaises(ValueError):
            decode_cursor_checkpoint(b'{"version":')


if __name__ == '__main__':
    unittest.main()
