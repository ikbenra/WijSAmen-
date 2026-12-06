# Exact cursor checkpoint v1 · 6 December 2026

`cursor_checkpoint.py` encodes and decodes the existing immutable `Cursor` as
UTF-8 JSON. Its six fields are version, numerator, denominator, base, index
and remainder. The value is a reduced fraction in [0,1); all fields are exact
integers. Bases remain 2, 10 and 16. Version 1 rejects unknown or duplicate
fields, other versions, unreduced fractions and non-integer field values.

For value 11/46 after one binary digit, the checkpoint bytes are

```json
{"version":1,"numerator":11,"denominator":46,"base":2,"index":1,"remainder":22}
```

Validation delegates the source-state invariant to existing `core.advance`
with zero steps. An invalid checkpoint raises ValueError before returning a
new cursor. Validation during encoding applies the same contract.

```sh
python3 -m unittest discover -s projects/neumann-bin-dec-hex -p 'test_cursor_checkpoint.py' -v
```

The tests require exact state equality, repeated decode equality, identical
re-encoded bytes and identical state after three further digits. They cover
values 0, 5/8 and 11/46, bases 2/10/16 and indices 0/1/7 (27 cases).
For 11/46 at index 1, expected remainders are 22, 18 and 38 respectively.
Adding one to any remainder must be rejected by both decoder and encoder.
A separate 1/3 binary case proves that indices 2 and 4 remain distinct even
though they have the same remainder. Malformed input tests cover schema,
type, value-range and fraction-canonicalization boundaries.

## Reconciliation with earlier recovery work

The historical switch-policy probe uses SchedulerState(p, base, index, phase)
for the family p/(2*(2*p+1)). The hash-chain probe wraps that state in events
with sequence, previous hash and recomputed policy decisions. Their archives
were inspected and matched the recorded hashes

- switch policy: fe1ae844e8cb5a2d61c2179034382a230cba7a9907e0c204da2132764cac20e5
- hash-chain replay: 434ac91e7276c9d3a4634e21c3d0f06d12e094f499f6cd7b882562c7b2bc21ff

The current Cursor stores the original exact value, digit index and integer
remainder. Its normalized phase is remainder/value.denominator. This step
reuses its own existing validator; the historical policy and hash-chain
algorithms retain their separate state contract and provenance.

## Continuity layers and limits

The fixed intent and numerical boundaries are documented here and in the
project. A future strategy may select operations. This checkpoint captures
current verified numerical work state. The append-only event history remains
a separate evidence source. A valid checkpoint carries no execution authority.

The decoder checks mathematical consistency. Another mathematically valid
checkpoint, including an older one, can still pass. Event provenance,
freshness and sender authentication require separate validation. The tests
use the same Python implementation for continuation. Filesystem atomicity,
concurrent writers, physical devices and mission safety remain open.

Next checkpoint: bind this cursor state to the last verified event hash and
require rejection of a tail from a different chain, reusing the historical
recovery probe after an explicit state mapping.
