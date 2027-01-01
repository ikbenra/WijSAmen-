"""Frozen outage/recovery cohorts; no optimization, labels do not select policy."""
import argparse
import json
from pathlib import Path
import random
from autonomy import validate_state
from context_overlay_v01 import Overlay, Rule
from shared_overlay_v01 import Transfer
from lease_overlay_v01 import Lease, LeaseArm
from transfer_probe_v01 import reference

SEEDS = tuple(range(67001, 67021))
STRATEGIES = ("unlimited", "short", "long", "mixed")


def cohort(state, seed, size, strategy):
    kinds = ["C"] * 2 + ["Si"] * 2 + ["SiC_N"] * size
    arms = [LeaseArm(Rule(tuple(state["policies"][k]))) for k in kinds]
    rng = random.Random(seed)
    xs = [tuple(rng.uniform(-.5, 1.5) for _ in range(3)) for _ in range(32)]
    source = Transfer.originate(Overlay("B", arms[0].arm.base.fingerprint(),
                                       Rule((-1, -2, -1), -1)))
    messages = []
    for issued in list(range(3)) + list(range(10, 17)):
        for i, arm in enumerate(arms):
            delay = rng.randrange(4)
            ttl = {"unlimited": None, "short": 2, "long": 5,
                   "mixed": 2 if kinds[i] == "C" or (kinds[i] == "SiC_N" and i % 2 == 0) else 5}[strategy]
            messages.append((issued + delay, i, Lease(source.rebase(arm.arm.base),
                            issued, issued, None if ttl is None else issued + ttl)))
    for arm in arms:
        healthy = Transfer.originate(Overlay("A", arm.arm.base.fingerprint(), Rule((0, 0, 0), 0)))
        arm.install(Lease(healthy, 0, 0, 100))
    stale = lost = 0
    last_stale = [-1] * len(arms)
    rejected = {}
    healthy_ok = True
    fresh_recovery_ok = True
    for now in range(17):
        for arm in arms:
            arm.advance(now)
        for delivery, i, lease in messages:
            if delivery == now:
                if not arms[i].install(lease):
                    reason = arms[i].rejection_reason
                    rejected[reason] = rejected.get(reason, 0) + 1
                elif lease.issued_at >= 10:
                    fresh_recovery_ok &= all(arms[i].predict(x, "B") == source.source.rule.predict(x) for x in xs)
        for i, (arm, kind) in enumerate(zip(arms, kinds)):
            base = [reference(state["policies"][kind], x) for x in xs]
            actual = [arm.predict(x, "B") for x in xs]
            adapted = [source.source.rule.predict(x) for x in xs]
            if 3 <= now <= 9:
                mismatch = sum(a != b for a, b in zip(actual, base))
                stale += mismatch
                if mismatch:
                    last_stale[i] = now
            else:
                lost += sum(a != b for a, b in zip(actual, adapted))
            healthy_ok &= all(arm.predict(x, "A") == 1 for x in xs)
    return {"seed": seed, "arms": len(arms), "strategy": strategy,
            "stale_action_mismatches": stale, "missed_useful_actions": lost,
            "max_stale_ticks_from_outage": max([t - 2 for t in last_stale if t >= 3], default=0),
            "healthy_context_preserved": healthy_ok, "fresh_recovery_ok": fresh_recovery_ok,
            "rejections": rejected, "messages_scheduled": len(messages)}


def experiment(state):
    validate_state(state)
    rows = [cohort(state, seed, size, strategy) for seed in SEEDS
            for size in (2, 4) for strategy in STRATEGIES]
    summary = {}
    for strategy in STRATEGIES:
        selected = [r for r in rows if r["strategy"] == strategy]
        summary[strategy] = {k: sum(r[k] for r in selected) for k in
            ("stale_action_mismatches", "missed_useful_actions", "messages_scheduled")}
        summary[strategy]["max_stale_ticks_from_outage"] = max(r["max_stale_ticks_from_outage"] for r in selected)
    checks = {
        "healthy_and_recovery": all(r["healthy_context_preserved"] and r["fresh_recovery_ok"] for r in rows),
        "short_bounds_stale_duration": summary["short"]["max_stale_ticks_from_outage"] <= 1,
        "long_bounds_stale_duration": summary["long"]["max_stale_ticks_from_outage"] <= 4,
        "short_reduces_stale_vs_unlimited": summary["short"]["stale_action_mismatches"] < summary["unlimited"]["stale_action_mismatches"]}
    return {"schema": "octocorpus.lease-probe.v1", "seeds": list(SEEDS),
            "input_state_hash": state.get("state_hash"), "rows": rows, "summary": summary,
            "checks": checks, "all_checks_pass": all(checks.values()), "energy_joules": None,
            "limits": ["trusted synchronized logical clocks and honest writer identity",
                "in-process schedule, no crash persistence or actual network",
                "synthetic action reference, not independent task-quality benchmark",
                "shared seeds and arm policies correlate observations",
                "no tuning; observed cohorts become regression data",
                "diversity is preset lease variation, not evolved life or N benefit"]}


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--state", required=True)
    p.add_argument("--output", required=True)
    args = p.parse_args()
    result = experiment(json.loads(Path(args.state).read_text()))
    with Path(args.output).open("x") as f:
        json.dump(result, f, indent=2, sort_keys=True)
        f.write("\n")
    print(json.dumps({"summary": result["summary"], "checks": result["checks"]}))
    if not result["all_checks_pass"]:
        raise SystemExit("lease contract failed")
