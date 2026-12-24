# Candidate to mission-core message adapter

`mission_message.encode_mission_message` accepts the candidate's `Representation`
and returns UTF-8 JSON bytes for the mission-core receiver fixed at
`41a2926962c3fb9f99d614db0d06efbd47d830f5`.

| Candidate field | Message field | Rule |
| --- | --- | --- |
| `base` | `base` | Integer 2, 10 or 16 |
| `sign` | Input guard | Integer 1 required before serialization |
| `integer` | `integer` | Nonempty valid uppercase digit string |
| `prefix` | `prefix` | Valid digits or empty string |
| `cycle` | `repetend` | Valid digits or empty string |

Digit strings are preserved, including leading zeroes. The adapter validates
fields using the existing candidate base and digit validators. JSON contains
exactly the four existing receiver fields and deterministic separators.
For 11/46 in hexadecimal the bytes are

```json
{"base":16,"integer":"0","prefix":"3","repetend":"D37A6F4DE9B"}
```

From the candidate repository root, prepare the fixed receiver in a new sibling
worktree if it is not already available.

```sh
git fetch origin 41a2926962c3fb9f99d614db0d06efbd47d830f5
git worktree add --detach ../neumann-mission-reference 41a2926962c3fb9f99d614db0d06efbd47d830f5
python3 -m unittest discover -s projects/neumann-bin-dec-hex -p 'test_mission_message.py' -v
PYTHONPATH=../neumann-mission-reference/projects/neumann-mission-core \
  python3 projects/neumann-bin-dec-hex/compare_message_adapter.py -v
```

The receiver checks cover 0, 5/8, 11/46 and 17/6 in all three bases, plus a
noncanonical leading-zero example whose value is 1/12. Each generated message
must match the reference encoder's bytes and decode to the exact input value.
Negative representations and invalid signs are rejected before `json.dumps`.
Malformed digit fields are rejected as well.

The adapter transports values. Cursor phase, digit index, carry, overlap,
transport identity and persistent-log recovery remain separate contracts.
The Neumann-Octo experiment in PR #17 uses a separate lowercase digit format
and omits the integer field, so compatibility with that experiment requires
its own explicit review. This adapter uses the established candidate API and
mission-core receiver directly.

Next checkpoint: write one adapter-produced message to a file and let two
separate receiver processes decode it to 11/46, checking exact value and byte
preservation across the candidate-to-receiver handoff.
