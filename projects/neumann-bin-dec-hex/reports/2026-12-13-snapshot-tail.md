# Cursor snapshot and hash-linked tail · 13 December 2026

`cursor_recovery.py` adds bounded recovery using the existing Cursor,
`advance` and version-1 cursor checkpoint. A snapshot contains a cursor
checkpoint, last verified event sequence, last event hash and format version.
The caller supplies a trusted snapshot from an already verified history.

Advance events contain schema, seq, prev_hash, before, steps, after and
event_hash. SHA256 covers canonical JSON of every field except event_hash.
Replay validates sequence, previous hash, event hash, both cursor states,
source-state equality and the recomputed advance. It publishes the new cursor
and hash only after all checks pass. On an invalid event, the immutable
Recovery result keeps the last verified cursor, sequence and hash and reports
the failing line. An invalid starting snapshot raises ValueError.

```sh
python3 -m unittest discover -s projects/neumann-bin-dec-hex -p 'test_cursor_recovery.py' -v
```

The main fixture starts at 11/46 in each of bases 2, 10 and 16. Event 1 advances
one digit. Its state and hash form the snapshot. Tail events 2 and 3 advance
two and three more digits. Successful recovery must equal index 6 from the
original cursor and return event 3's sequence and hash. Repeating recovery
must give an identical structured result. An older snapshot paired with that
later tail must fail its sequence check.

A foreign history reaches the identical cursor at the same sequence via a
zero-step event. Its next event has a different prev_hash and must be rejected
with CHAIN_HASH_MISMATCH while preserving the original snapshot state/hash.
Further cases inject a duplicate, a truncated second line, changed steps and
a wrong transition with an independently recomputed valid hash. Every failure
must preserve the last fully verified prefix.

## Historical mapping

The historical transition-log probe uses SchedulerState(p, base, index, phase)
and switch events. For its rational family the corresponding Cursor stores
value=p/(2*(2*p+1)), with phase=remainder/value.denominator. This step keeps
that distinction explicit. The new schema is neumann.cursor-advance.v1 and
permits advance operations only. The older switch event format remains an
independent contract.

The source transition_log.py and its preregistration were reread from the
preserved archive with SHA256
434ac91e7276c9d3a4634e21c3d0f06d12e094f499f6cd7b882562c7b2bc21ff.
The new implementation uses the same canonical hashing and verified-prefix
recovery pattern, plus the current repository's strict cursor serializer and
existing advance invariant. The old replay always starts from its genesis
hash and sequence zero; the new adapter accepts an explicit snapshot anchor.

## Assumptions and next checkpoint

The snapshot and its anchor are trusted inputs. An attacker who replaces both
snapshot and complete valid history can still pass this contract. SHA256 does
not authenticate a writer or establish freshness. Storage atomicity, parallel
writers, base-switch replay and operational mission safety remain open.
Both continuation paths use the same advance primitive.

The four continuity layers remain explicit: fixed intent and numerical
boundaries in project documentation, strategy restricted here to advance,
current verified state in the snapshot, historical memory in the event tail.
The snapshot grants no execution authority.

Next checkpoint: require an independently retained expected snapshot digest
and test replacement of both snapshot and tail with an older valid history.
