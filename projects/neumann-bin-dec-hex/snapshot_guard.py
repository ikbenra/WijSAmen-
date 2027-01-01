"""Verify a caller-retained snapshot digest before invoking cursor recovery."""

import hashlib
import hmac

from cursor_recovery import Recovery, replay_tail


def snapshot_digest(snapshot: bytes) -> str:
    """Digest the exact saved bytes of a previously verified snapshot."""
    if not isinstance(snapshot, bytes):
        raise ValueError('snapshot must be bytes')
    return hashlib.sha256(snapshot).hexdigest()


def replay_pinned_snapshot(snapshot: bytes, tail: str, *, expected_digest: str) -> Recovery:
    """Require a separately trusted lowercase SHA256 digest before recovery."""
    if (not isinstance(expected_digest, str) or len(expected_digest) != 64
            or any(char not in '0123456789abcdef' for char in expected_digest)):
        raise ValueError('INVALID_EXPECTED_DIGEST')
    if not hmac.compare_digest(snapshot_digest(snapshot), expected_digest):
        raise ValueError('SNAPSHOT_DIGEST_MISMATCH')
    return replay_tail(snapshot, tail)
