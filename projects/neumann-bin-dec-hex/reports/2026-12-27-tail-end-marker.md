# Expected terminal event marker · 27 December 2026

`tail_end_guard.replay_expected_end` combines the existing pinned snapshot
recovery with a caller-retained terminal sequence and last event hash. All
three expected references are required keyword arguments. Existing sequence
and hash validation is reused from `cursor_recovery._anchor`.

The returned Recovery is complete only when error is None. A valid but short,
empty or overlong tail yields TAIL_END_SEQUENCE_MISMATCH. A matching sequence
with another hash yields TAIL_END_HASH_MISMATCH. The fully verified prefix is
retained in either case. Terminal errors have error_line=None because the
failure concerns the expected endpoint rather than a particular invalid line.
An existing replay error retains its original code and failing line.

```sh
python3 -m unittest discover -s projects/neumann-bin-dec-hex -p 'test_tail_end_guard.py' -v
```

The fixture begins with 11/46 in each of bases 2, 10 and 16. Event 1 advances
to index 1 and forms the pinned snapshot. Events 2 and 3 advance by two and
three digits. The expected terminal marker is sequence 3 and event 3's hash;
complete recovery must reach index 6 with identical results on repetition.

Removing event 3 leaves a mathematically and cryptographically consistent
prefix ending at sequence 2 / index 3. The old pinned-snapshot API accepts
that prefix. The new endpoint check must mark it incomplete, while retaining
its cursor and last hash. Omitting both tail events must also be incomplete
under the expected sequence-3 marker. An empty tail remains valid when the
explicit expected marker instead identifies the snapshot itself.

Other tests cover the correct sequence with a wrong expected hash, a duplicate
event whose original replay error must survive, snapshot digest failure and
invalid terminal reference formats rejected before replay.

## Assumptions and next checkpoint

The expected snapshot digest and terminal marker are supplied from a trusted
source outside the replaceable package. A caller that accepts attacker-chosen
references loses that assumption. This step tests completion against a known
endpoint; it does not establish writer identity, immutable reference storage,
atomic persistence, concurrent writers or physical mission safety. Callers
must check Recovery.error before using a result as completed work. A verified
prefix remains useful for diagnosis and controlled retry.

The existing numeric and replay core is reused directly. Fixed intent and
base 2/10/16 limits stay in the project contract. Strategy selects the expected
endpoint. Current verified work state is checked against the retained marker;
historical state remains in the snapshot and event tail. These references
convey no execution authority.

Next checkpoint: add one audited rejected base-switch request using the
existing core.switch contract. For value 1/5 after one binary digit, switching
to hexadecimal must record UNREACHABLE_PHASE, preserve the full cursor and
remain reproducible during replay.
