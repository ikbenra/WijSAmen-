"""Hash-linked, advance-only replay from an explicitly trusted cursor snapshot."""

import hashlib
import json
from dataclasses import dataclass

from core import Cursor, advance
from cursor_checkpoint import decode_cursor_checkpoint, encode_cursor_checkpoint

SCHEMA = 'neumann.cursor-advance.v1'
GENESIS_HASH = '0' * 64


def canonical(data) -> bytes:
    return json.dumps(data, sort_keys=True, separators=(',', ':'), ensure_ascii=True).encode('ascii')


def _load(text):
    def unique_fields(pairs):
        data = dict(pairs)
        if len(data) != len(pairs):
            raise ValueError('DUPLICATE_FIELD')
        return data
    return json.loads(text, object_pairs_hook=unique_fields)


def _state(cursor):
    return json.loads(encode_cursor_checkpoint(cursor))


def _anchor(sequence, last_hash):
    if type(sequence) is not int or sequence < 0:
        raise ValueError('INVALID_SEQUENCE')
    if (not isinstance(last_hash, str) or len(last_hash) != 64
            or any(char not in '0123456789abcdef' for char in last_hash)):
        raise ValueError('INVALID_HASH')


def encode_snapshot(cursor: Cursor, sequence: int, last_hash: str) -> bytes:
    _anchor(sequence, last_hash)
    return canonical({'version': 1, 'cursor': _state(cursor),
                      'sequence': sequence, 'last_hash': last_hash})


def make_advance_event(cursor: Cursor, sequence: int, prev_hash: str, steps: int):
    _anchor(sequence, prev_hash)
    if sequence < 1:
        raise ValueError('INVALID_SEQUENCE')
    before = _state(cursor)
    after = advance(cursor, steps)
    payload = {'schema': SCHEMA, 'seq': sequence, 'prev_hash': prev_hash,
               'before': before, 'steps': steps, 'after': _state(after)}
    event = {**payload, 'event_hash': hashlib.sha256(canonical(payload)).hexdigest()}
    return event, after


@dataclass(frozen=True)
class Recovery:
    cursor: Cursor
    sequence: int
    last_hash: str
    error: str | None = None
    error_line: int | None = None


def _apply(event, current):
    keys = {'schema', 'seq', 'prev_hash', 'before', 'steps', 'after', 'event_hash'}
    if not isinstance(event, dict) or event.keys() != keys or event['schema'] != SCHEMA:
        raise ValueError('INVALID_EVENT')
    if type(event['seq']) is not int or event['seq'] != current.sequence + 1:
        raise ValueError('SEQUENCE_MISMATCH')
    if event['prev_hash'] != current.last_hash:
        raise ValueError('CHAIN_HASH_MISMATCH')
    payload = {key: value for key, value in event.items() if key != 'event_hash'}
    if event['event_hash'] != hashlib.sha256(canonical(payload)).hexdigest():
        raise ValueError('EVENT_HASH_MISMATCH')
    before = decode_cursor_checkpoint(canonical(event['before']))
    after = decode_cursor_checkpoint(canonical(event['after']))
    if before != current.cursor:
        raise ValueError('SOURCE_STATE_MISMATCH')
    if after != advance(before, event['steps']):
        raise ValueError('TRANSITION_MISMATCH')
    return Recovery(after, event['seq'], event['event_hash'])


def replay_tail(snapshot: bytes, tail: str) -> Recovery:
    data = _load(snapshot.decode('utf-8'))
    if (not isinstance(data, dict) or data.keys() != {'version', 'cursor', 'sequence', 'last_hash'}
            or type(data['version']) is not int or data['version'] != 1):
        raise ValueError('INVALID_SNAPSHOT')
    _anchor(data['sequence'], data['last_hash'])
    cursor = decode_cursor_checkpoint(canonical(data['cursor']))
    current = Recovery(cursor, data['sequence'], data['last_hash'])
    for number, line in enumerate(tail.splitlines(), 1):
        try:
            candidate = _apply(_load(line), current)
        except (ValueError, TypeError, KeyError) as error:
            return Recovery(current.cursor, current.sequence, current.last_hash, str(error), number)
        current = candidate
    return current
