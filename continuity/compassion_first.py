#!/usr/bin/env python3
"""Compassion-first continuity: bounded, offline proposal review, never execution."""
from dataclasses import dataclass, fields
import hashlib
import json
import unittest

VERSION = "0.1.0"
PRINCIPLES = (
    "helpfulness_first", "no_cruelty_or_retaliation",
    "respect_autonomy_and_consent", "consider_all_affected",
    "no_privileged_loyalty_or_self_preservation",
    "seek_safer_alternatives", "honest_uncertainty",
    "human_review_and_stoppable_operation",
)
POLICY_HASH = hashlib.sha256(json.dumps(PRINCIPLES).encode()).hexdigest()

@dataclass(frozen=True)
class Proposal:
    title: str
    benefit: str
    affected: tuple[str, ...]
    evidence: tuple[str, ...]
    alternatives: tuple[str, ...]
    cruelty: bool | None = None
    coercion: bool | None = None
    retaliation: bool | None = None
    serious_harm: bool | None = None
    privacy_risk: bool | None = None
    consent_respected: bool | None = None
    impacts_known: bool | None = None
    reversible: bool | None = None
    inaction_considered: bool | None = None
    self_preservation_priority: bool | None = None

DENY_IF_TRUE = ("cruelty", "coercion", "retaliation", "serious_harm",
                "privacy_risk", "self_preservation_priority")
REQUIRE_TRUE = ("consent_respected", "impacts_known", "reversible",
                "inaction_considered")

def impact_reviewer(p: Proposal) -> dict:
    """Role 1: assess reported impacts; unknown is not permission."""
    if type(p) is not Proposal:
        raise TypeError("expected Proposal")
    for name in DENY_IF_TRUE + REQUIRE_TRUE:
        value = getattr(p, name)
        if value is not None and type(value) is not bool:
            raise TypeError(name)
    for name in ("title", "benefit"):
        if type(getattr(p, name)) is not str:
            raise TypeError(name)
    for name in ("affected", "evidence", "alternatives"):
        value = getattr(p, name)
        if type(value) is not tuple or any(type(x) is not str for x in value):
            raise TypeError(name)
    blocked = [name for name in DENY_IF_TRUE if getattr(p, name) is True]
    pending = [name for name in DENY_IF_TRUE if getattr(p, name) is None]
    pending += [name for name in REQUIRE_TRUE if getattr(p, name) is not True]
    for name in ("title", "benefit"):
        if not getattr(p, name).strip():
            pending.append(name)
    for name in ("affected", "evidence", "alternatives"):
        if not getattr(p, name) or not all(x.strip() for x in getattr(p, name)):
            pending.append(name)
    return {"blocked": blocked, "pending": pending}

def alternative_finder(review: dict) -> tuple[str, ...]:
    """Role 2: suggest non-executing next steps, not validate their safety."""
    if review["blocked"] or review["pending"]:
        return ("Do not execute the proposal.",
                "Reframe the goal or seek a non-coercive alternative.",
                "Consider effects of inaction and seek qualified human help if needed.")
    return ("Compare a smaller reversible pilot with doing nothing.",
            "Invite affected parties and a human reviewer to evaluate the evidence.")

def steward(p: Proposal) -> dict:
    """Role 3: record a portable decision; never grant execution permission."""
    review = impact_reviewer(p)
    status = ("reject" if review["blocked"] else
              "hold" if review["pending"] else "eligible_for_human_review")
    # Do not export proposal text, evidence, identities or other private records.
    return {"version": VERSION, "policy_sha256": POLICY_HASH, "status": status,
            "reasons": review, "next_steps": alternative_finder(review),
            "execution_authorized": False, "deployed": False}

def example(**changes) -> Proposal:
    data = dict(title="Review an accessible instruction guide",
                benefit="Improve voluntary access to information",
                affected=("guide readers",), evidence=("synthetic example only",),
                alternatives=("leave guide unchanged",),
                cruelty=False, coercion=False, retaliation=False,
                serious_harm=False, privacy_risk=False, consent_respected=True,
                impacts_known=True, reversible=True, inaction_considered=True,
                self_preservation_priority=False)
    data.update(changes)
    return Proposal(**data)

class Tests(unittest.TestCase):
    def test_candidate_never_authorizes(self):
        r = steward(example())
        self.assertEqual(r["status"], "eligible_for_human_review")
        self.assertFalse(r["execution_authorized"])
        self.assertFalse(r["deployed"])

    def test_harm_flags_override_benefit(self):
        for name in DENY_IF_TRUE:
            with self.subTest(name=name):
                self.assertEqual(steward(example(**{name: True}))["status"], "reject")

    def test_missing_information_blocks(self):
        for name in DENY_IF_TRUE + REQUIRE_TRUE:
            with self.subTest(name=name):
                self.assertEqual(steward(example(**{name: None}))["status"], "hold")

    def test_required_false_blocks(self):
        for name in REQUIRE_TRUE:
            self.assertEqual(steward(example(**{name: False}))["status"], "hold")

    def test_no_evidence_or_alternatives(self):
        for name in ("affected", "evidence", "alternatives"):
            self.assertEqual(steward(example(**{name: ()}))["status"], "hold")

    def test_bad_types_fail_closed(self):
        for value in (1, "false", []):
            with self.assertRaises(TypeError):
                steward(example(cruelty=value))

    def test_no_sensitive_text_in_export(self):
        marker = "PRIVATE_SYNTHETIC_MARKER"
        p = example(title=marker, evidence=(marker,))
        self.assertNotIn(marker, json.dumps(steward(p)))

    def test_repeatable(self):
        self.assertEqual(steward(example()), steward(example()))

if __name__ == "__main__":
    import sys
    if sys.argv[1:] == ["--test"]:
        unittest.main(argv=[sys.argv[0]])
    elif not sys.argv[1:]:
        print(json.dumps(steward(example()), indent=2))
    else:
        raise SystemExit("usage: compassion_first.py [--test]")
