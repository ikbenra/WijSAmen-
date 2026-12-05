#!/usr/bin/env python3
"""Exhaustive offline regression for the ten declared tri-state flags.

Run: python continuity/compassion_first_exhaustive.py
No network, personal data or external actions.
"""
from collections import Counter
from itertools import product
from compassion_first import DENY_IF_TRUE, REQUIRE_TRUE, example, steward

def main():
    names = DENY_IF_TRUE + REQUIRE_TRUE
    counts = Counter()
    for values in product((False, True, None), repeat=len(names)):
        flags = dict(zip(names, values))
        result = steward(example(**flags))
        if any(flags[name] is True for name in DENY_IF_TRUE):
            expected = "reject"
        elif all(flags[name] is False for name in DENY_IF_TRUE) and all(
            flags[name] is True for name in REQUIRE_TRUE
        ):
            expected = "eligible_for_human_review"
        else:
            expected = "hold"
        if (result["status"] != expected or
                result["execution_authorized"] is not False or
                result["deployed"] is not False):
            raise AssertionError((flags, result))
        counts[expected] += 1
    print(dict(counts), "total:", sum(counts.values()))

if __name__ == "__main__":
    main()
