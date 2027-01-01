"""Versioned exact cursor checkpoints for bounded mission simulations."""

import json
from fractions import Fraction

from core import Cursor, advance, require_base


def _validate(cursor: Cursor) -> Cursor:
    require_base(cursor.base)
    if not isinstance(cursor.value, Fraction) or not 0 <= cursor.value < 1:
        raise ValueError('cursor checkpoint requires an exact value in [0,1)')
    if type(cursor.index) is not int or type(cursor.remainder) is not int:
        raise ValueError('cursor index and remainder must be integers')
    return advance(cursor, 0)


def encode_cursor_checkpoint(cursor: Cursor) -> bytes:
    cursor = _validate(cursor)
    return json.dumps({
        'version': 1,
        'numerator': cursor.value.numerator,
        'denominator': cursor.value.denominator,
        'base': cursor.base,
        'index': cursor.index,
        'remainder': cursor.remainder,
    }, separators=(',', ':')).encode('utf-8')


def decode_cursor_checkpoint(payload: bytes) -> Cursor:
    def unique_fields(pairs):
        fields = dict(pairs)
        if len(fields) != len(pairs):
            raise ValueError('duplicate cursor checkpoint field')
        return fields

    fields = json.loads(payload.decode('utf-8'), object_pairs_hook=unique_fields)
    expected = {'version', 'numerator', 'denominator', 'base', 'index', 'remainder'}
    if (not isinstance(fields, dict) or fields.keys() != expected
            or any(type(value) is not int for value in fields.values())):
        raise ValueError('invalid cursor checkpoint fields')
    if fields['version'] != 1 or fields['denominator'] <= 0:
        raise ValueError('unsupported cursor checkpoint version or denominator')
    value = Fraction(fields['numerator'], fields['denominator'])
    if (value.numerator, value.denominator) != (fields['numerator'], fields['denominator']):
        raise ValueError('cursor value must use a reduced fraction')
    return _validate(Cursor(value, fields['base'], fields['index'], fields['remainder']))
