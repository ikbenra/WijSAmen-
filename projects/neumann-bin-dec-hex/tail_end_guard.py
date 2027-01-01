"""Require a caller-retained terminal event marker for complete recovery."""

from dataclasses import replace

from cursor_recovery import Recovery, _anchor
from snapshot_guard import replay_pinned_snapshot


def replay_expected_end(
    snapshot: bytes, tail: str, *, expected_digest: str,
    expected_sequence: int, expected_last_hash: str,
) -> Recovery:
    """Preserve verified prefixes and mark any terminal mismatch as incomplete."""
    _anchor(expected_sequence, expected_last_hash)
    result = replay_pinned_snapshot(snapshot, tail, expected_digest=expected_digest)
    if result.error is not None:
        return result
    if result.sequence != expected_sequence:
        return replace(result, error='TAIL_END_SEQUENCE_MISMATCH')
    if result.last_hash != expected_last_hash:
        return replace(result, error='TAIL_END_HASH_MISMATCH')
    return result
