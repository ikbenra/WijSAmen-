# Saved adapter message handoff · 29 November 2026

The test in `compare_message_processes.py` writes one candidate adapter message
for 11/46 per base (2, 10 and 16). It starts two new receiver processes for
each saved file. Each process uses Python isolated mode (`-I`), receives the
absolute fixed-reference source path explicitly and reads the message itself.
The temporary working directory contains the message. Parent process imports
and `PYTHONPATH` are excluded by isolated mode in the receiver.

Each receiver must return the exact numerator 11, denominator 46 and a hex
encoding identical to the original message bytes. The parent also checks the
file contents after each receiver. This exercises six new receiver processes.

Prepare the reference in a new sibling worktree if required.

```sh
git fetch origin 41a2926962c3fb9f99d614db0d06efbd47d830f5
git worktree add --detach ../neumann-mission-reference 41a2926962c3fb9f99d614db0d06efbd47d830f5
PYTHONPATH=../neumann-mission-reference/projects/neumann-mission-core \
  python3 projects/neumann-bin-dec-hex/compare_message_processes.py -v
```

The test covers one local file and two sequential readers for each base. Both
readers use the same fixed decoder implementation and local filesystem. Crash
atomicity, concurrent writers, remote transport, message authenticity and
cursor-state recovery remain open. Byte equality verifies the observed
handoff and does not authenticate the sender.

Next checkpoint: define a separate cursor checkpoint containing exact value,
base, index and remainder, then test deterministic recovery after a rejected
state modification. The existing scalar value message retains its current
four-field contract. Read the earlier switch-policy and hash-chain recovery
probes before implementing overlapping recovery logic.
