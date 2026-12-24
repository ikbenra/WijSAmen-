"""Encode a candidate representation for the existing mission-core receiver."""

import json

from core import Representation, decode_integer, require_base


def encode_mission_message(value: Representation) -> bytes:
    """Preserve valid nonnegative digit fields in the mission-core JSON format."""
    if type(value.sign) is not int or value.sign != 1:
        raise ValueError('mission-core messages require nonnegative representations')
    require_base(value.base)
    fields = (value.integer, value.prefix, value.cycle)
    if any(not isinstance(field, str) for field in fields):
        raise ValueError('representation digit fields must be strings')
    decode_integer(value.integer, value.base)
    for digits in (value.prefix, value.cycle):
        if digits:
            decode_integer(digits, value.base)
    return json.dumps({
        'base': value.base,
        'integer': value.integer,
        'prefix': value.prefix,
        'repetend': value.cycle,
    }, separators=(',', ':')).encode('utf-8')
