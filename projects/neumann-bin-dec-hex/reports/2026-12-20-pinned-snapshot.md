# Caller-retained snapshot digest · 20 December 2026

`snapshot_guard.replay_pinned_snapshot` requires an explicit expected SHA256
digest before invoking the existing `cursor_recovery.replay_tail` function.
The digest covers the exact saved snapshot bytes. Its lowercase hexadecimal
format is checked and compared with Python's standard-library compare_digest.
A mismatch raises SNAPSHOT_DIGEST_MISMATCH before decoding or event replay.

The caller retains the expected digest separately after verifying a current
snapshot. The helper `snapshot_digest` computes a byte digest and leaves
snapshot validation to the existing recovery contract. Computing a reference
from an untrusted replacement at recovery time would defeat this assumption.

```sh
python3 -m unittest discover -s projects/neumann-bin-dec-hex -p 'test_snapshot_guard.py' -v
```

The fixture uses 11/46 in each of bases 2, 10 and 16. Four advance events move
through indices 1, 3, 6 and 7. A separately saved expected.sha256 identifies
the snapshot at sequence 3 / index 6. With the current tail, recovery must
reach sequence 4 / index 7 exactly and reproduce the same structured result.

A second case replaces both snapshot.json and tail.jsonl with an older valid
pair that would recover sequence 2 / index 3 under the existing replay API.
The reference file is kept unchanged. The new guard must reject this pair
before replay. A mock checks that the replay function was never called, and
the reference file must still contain the original expected digest.

Additional cases require rejection of even whitespace-only byte changes,
invalid expected digest formats, and malformed snapshots despite a matching
digest. Matching the snapshot digest must also preserve the existing event
sequence validation. These are five focused test methods.

## Continuity contract

The existing numeric and replay implementations are reused directly. Fixed
intent and base 2/10/16 restrictions remain documented. Strategy chooses when
a previously verified snapshot becomes the expected one. The current work
state is identified by its separately retained digest; the snapshot and event
tail carry historical state and transitions. This step grants no authority.

The fixture models a reference outside the replaceable package, on the same
local filesystem. It does not create an immutable or authenticated reference
service. A party able to replace that reference too can supply another valid
pair. Byte pinning intentionally rejects equivalent JSON with different
formatting. Writer identity, atomic persistence and concurrent updates remain
open. The guard checks the starting snapshot; it permits a valid shorter or
empty tail under the existing replay contract.

Next checkpoint: require an independently retained expected tail sequence and
last event hash, then test omission of the last otherwise valid event.
