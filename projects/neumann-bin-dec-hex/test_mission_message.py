import json
import unittest
from dataclasses import replace
from fractions import Fraction
from unittest.mock import patch

from core import Representation, represent
from mission_message import encode_mission_message


class MissionMessageTests(unittest.TestCase):
    def test_exact_hexadecimal_payload(self):
        self.assertEqual(
            encode_mission_message(represent(Fraction(11, 46), 16)),
            b'{"base":16,"integer":"0","prefix":"3","repetend":"D37A6F4DE9B"}',
        )

    def test_rejects_negative_or_invalid_sign_before_serialization(self):
        for sign in (-1, 0, 2, True):
            value = Representation(10, sign, '0', '8', '3')
            with self.subTest(sign=sign), patch('mission_message.json.dumps') as serialize:
                with self.assertRaises(ValueError):
                    encode_mission_message(value)
                serialize.assert_not_called()

    def test_rejects_invalid_digit_fields(self):
        valid = represent(Fraction(11, 46), 2)
        for changes in (
            {'base': 8}, {'base': True}, {'integer': ''},
            {'integer': '2'}, {'prefix': '2'}, {'cycle': '2'},
            {'prefix': None}, {'cycle': 1},
        ):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                encode_mission_message(replace(valid, **changes))

    def test_preserves_digit_strings(self):
        value = Representation(2, 1, '00', '00', '01')
        self.assertEqual(json.loads(encode_mission_message(value)), {
            'base': 2, 'integer': '00', 'prefix': '00', 'repetend': '01',
        })


if __name__ == '__main__':
    unittest.main()
