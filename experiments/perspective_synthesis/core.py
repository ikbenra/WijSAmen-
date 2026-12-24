"""Deterministic experiment; no external actions or AI consciousness claims."""
from dataclasses import dataclass

@dataclass(frozen=True)
class Review:
    role: str
    supports: frozenset[str]
    concerns: frozenset[str]
    veto: bool = False

def synthesize(reviews):
    reviews = tuple(reviews)
    if len(reviews) < 2 or len({r.role for r in reviews}) != len(reviews):
        raise ValueError("At least two distinct roles required")
    common = set.intersection(*(set(r.supports) for r in reviews))
    concerns = set.union(*(set(r.concerns) for r in reviews))
    return {
        "common": sorted(common),
        "distinct": {r.role: sorted(r.supports - common) for r in reviews},
        "concerns": sorted(concerns),
        "status": "blocked" if any(r.veto for r in reviews) else
                  "review_required" if concerns or not common else "candidate",
    }
