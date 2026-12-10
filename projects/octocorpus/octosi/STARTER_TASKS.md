# Easy ways to help

These tasks are intentionally independent and can be taken up by anyone.

## 1. Verified reload / continuation

Implement JSON import in a **fresh process**, reject malformed schema, corrupted event hash, duplicated IDs and inconsistent chain history. Compare the restored head against an **external** trusted checkpoint. Done: the original 13 tests still pass and new restart/tamper tests pass.

## 2. Fair synthetic benchmark

Compare no mentor, correct mentor, outdated mentor and misleading mentor with matched observation budgets and independent test seeds. Measure both accuracy and compute/storage cost. Done: one reproducible command emits JSON and a transparent comparison table.

## 3. Learner independence and correction

Allow a simulated successor to refuse, cross-check and revise an offered association while retaining the original source. Show a case where inherited knowledge is wrong. Done: a regression test demonstrates independent revision.

## 4. Separate processor interface

Define a minimal JSON contract for messages between simulated C, Si, SiC+N and a shared head: observation, offer, accept/reject, revision and provenance. Do not grant the head unilateral control over locally safe behavior. Done: serialization tests and a head-failure scenario.

## 5. Compact checkpoint + event replay

Implement small snapshots and verified event tails. Measure byte count and CPU time and simulate interrupted writes. Done: corrupted/truncated tails do not silently restore as valid states.

Everyone can create a separate fork or suggest another route. No animal testing or private chat datasets are needed.
