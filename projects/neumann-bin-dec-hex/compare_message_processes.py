"""Check saved adapter messages using fresh, isolated receiver processes."""

import json
import subprocess
import sys
import unittest
from fractions import Fraction
from pathlib import Path
from tempfile import TemporaryDirectory

import neumann

from core import represent
from mission_message import encode_mission_message


RECEIVER = '''
import json
import sys
from pathlib import Path

sys.path.insert(0, sys.argv[2])
from neumann.message import decode_message

payload = Path(sys.argv[1]).read_bytes()
value = decode_message(payload)
print(json.dumps({
    "numerator": value.numerator,
    "denominator": value.denominator,
    "payload_hex": payload.hex(),
}))
'''


class SavedMessageComparison(unittest.TestCase):
    def test_two_receivers_preserve_value_and_bytes_in_each_base(self):
        reference_root = Path(neumann.__file__).resolve().parents[1]
        expected = Fraction(11, 46)
        for base in (2, 10, 16):
            with self.subTest(base=base), TemporaryDirectory() as directory:
                payload = encode_mission_message(represent(expected, base))
                path = Path(directory) / 'message.json'
                path.write_bytes(payload)
                for receiver in range(2):
                    with self.subTest(receiver=receiver):
                        result = subprocess.run(
                            [sys.executable, '-I', '-c', RECEIVER, str(path), str(reference_root)],
                            cwd=directory,
                            capture_output=True,
                            text=True,
                            timeout=10,
                            check=True,
                        )
                        self.assertEqual(json.loads(result.stdout), {
                            'numerator': 11,
                            'denominator': 46,
                            'payload_hex': payload.hex(),
                        })
                        self.assertEqual(path.read_bytes(), payload)
                print(f'base {base}: two fresh receivers returned 11/46; message bytes preserved')


if __name__ == '__main__':
    unittest.main()
