"""Exercise the adapter against the fixed mission-core receiver on PYTHONPATH."""

import unittest
from fractions import Fraction

from core import Representation, represent
from mission_message import encode_mission_message
from neumann.core import expansion
from neumann.message import decode_message, encode_message


class MissionMessageComparison(unittest.TestCase):
    def test_receiver_decodes_exact_values(self):
        for value in (Fraction(0), Fraction(5, 8), Fraction(11, 46), Fraction(17, 6)):
            for base in (2, 10, 16):
                with self.subTest(value=value, base=base):
                    candidate = represent(value, base)
                    payload = encode_mission_message(candidate)
                    self.assertEqual(payload, encode_mission_message(candidate))
                    self.assertEqual(payload, encode_message(expansion(value, base)))
                    self.assertEqual(decode_message(payload), value)

    def test_noncanonical_leading_zeroes_remain_exact(self):
        candidate = Representation(2, 1, '00', '00', '01')
        self.assertEqual(decode_message(encode_mission_message(candidate)), Fraction(1, 12))


if __name__ == '__main__':
    unittest.main()
