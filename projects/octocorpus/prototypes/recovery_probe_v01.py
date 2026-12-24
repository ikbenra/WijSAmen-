"""Frozen clock-skew and lossy/full restart controls; no policy fitting."""
import argparse
from dataclasses import asdict
import json
from pathlib import Path
import random

from autonomy import validate_state
from context_overlay_v01 import Overlay, Rule
from shared_overlay_v01 import Transfer
from lease_overlay_v01 import Lease, LeaseArm
from recovery_overlay_v01 import RecoverableArm, digest
from transfer_probe_v01 import reference

SEEDS = tuple(range(87001, 87021))


def transfer(base, context="B", rule=None):
    return Transfer.originate(Overlay(context, base.fingerprint(), rule or Rule((0, 0, 0), 0)))


def cohort(state, seed, size):
    rng = random.Random(seed)
    xs = [tuple(rng.uniform(-.5, 1.5) for _ in range(3)) for _ in range(32)]
    kinds = ["C"] * 2 + ["Si"] * 2 + ["SiC_N"] * size
    counts = {"naive_skew_late": 0, "bounded_skew_late": 0,
              "naive_missed_valid": 0, "bounded_missed_valid": 0,
              "lossy_restart_expired": 0, "anchored_restart_expired": 0,
              "lost_epoch_accepts": 0, "anchored_epoch_accepts": 0,
              "lost_retirement_accepts": 0, "anchored_retirement_accepts": 0,
              "healthy_context_failures": 0, "fresh_recovery_failures": 0}
    for kind in kinds:
        base = Rule(tuple(state["policies"][kind]))
        source = transfer(base, rule=Rule((-1, -2, -1), -1))
        expiry = Lease(source, 1, 0, 5)
        expected_base = [reference(state["policies"][kind], x) for x in xs]
        adapted = [source.source.rule.predict(x) for x in xs]
        for offset in (-1, 0, 1):
            naive = LeaseArm(base)
            naive.install(expiry)
            bounded = RecoverableArm(base)
            bounded.observe(0)
            bounded.install(expiry)
            for now in (4, 5, 6):
                naive.advance(now + offset)
                bounded.observe(now + offset)
                expected = expected_base if now >= 5 else adapted
                for label, arm in (("naive", naive), ("bounded", bounded)):
                    key = label + ("_skew_late" if now >= 5 else "_missed_valid")
                    counts[key] += sum(arm.predict(x, "B") != target for x, target in zip(xs, expected))
        durable = RecoverableArm(base)
        durable.observe(0)
        durable.install(expiry)
        healthy = Lease(transfer(base, "A"), 0, 0, 100)
        durable.install(healthy)
        snap = durable.snapshot()
        lossy = LeaseArm(base)
        lossy.install(expiry)
        restored = RecoverableArm.restore(snap, digest(snap), base, 5)  # real6, clock -1
        counts["lossy_restart_expired"] += sum(lossy.predict(x, "B") != b for x, b in zip(xs, expected_base))
        counts["anchored_restart_expired"] += sum(restored.predict(x, "B") != b for x, b in zip(xs, expected_base))
        counts["healthy_context_failures"] += sum(restored.predict(x, "A") != 1 for x in xs)
        restored.observe(10)
        fresh = Lease(source, 2, 8, 20)
        counts["fresh_recovery_failures"] += int(not restored.install(fresh))
        counts["fresh_recovery_failures"] += sum(restored.predict(x, "B") != a for x, a in zip(xs, adapted))
        # Isolate watermarks from expiry using two still-valid versions.
        current = RecoverableArm(base)
        current.observe(2)
        current.install(Lease(transfer(base, rule=base), 2, 0, 100))
        snapshot = current.snapshot()
        recovered = RecoverableArm.restore(snapshot, digest(snapshot), base, 6)
        old = Lease(source, 1, 0, 100)
        counts["anchored_epoch_accepts"] += int(recovered.install(old))
        ablation = LeaseArm(base)
        ablation.advance(7)  # clock restored but watermark omitted
        counts["lost_epoch_accepts"] += int(ablation.install(old))
        current.retire_root(source.root)
        snapshot = current.snapshot()
        recovered = RecoverableArm.restore(snapshot, digest(snapshot), base, 6)
        high_epoch = Lease(source, 3, 0, 100)
        counts["anchored_retirement_accepts"] += int(recovered.install(high_epoch))
        lost = LeaseArm(base)
        lost.advance(7)
        counts["lost_retirement_accepts"] += int(lost.install(high_epoch))
    return {"seed": seed, "arms": len(kinds), **counts}


def experiment(state):
    validate_state(state)
    rows = [cohort(state, seed, size) for seed in SEEDS for size in (2, 4)]
    summary = {k: sum(row[k] for row in rows) for k in rows[0] if k not in ("seed", "arms")}
    checks = {
        "no_late_bounded_actions": summary["bounded_skew_late"] == 0,
        "skew_control_detects_failure": summary["naive_skew_late"] > 0,
        "restart_control_detects_failure": summary["lossy_restart_expired"] > 0,
        "anchored_expiry_preserved": summary["anchored_restart_expired"] == 0,
        "epochs_and_retirement_preserved": summary["anchored_epoch_accepts"] == 0 and summary["anchored_retirement_accepts"] == 0,
        "loss_ablations_detected": summary["lost_epoch_accepts"] > 0 and summary["lost_retirement_accepts"] > 0,
        "healthy_and_fresh_preserved": summary["healthy_context_failures"] == 0 and summary["fresh_recovery_failures"] == 0}
    return {"schema": "octocorpus.recovery-probe.v1", "seeds": list(SEEDS),
            "input_state_hash": state.get("state_hash"), "summary": summary,
            "rows": rows, "checks": checks, "all_checks_pass": all(checks.values()),
            "energy_joules": None,
            "limits": ["trusted current digest and bounded fresh clock required",
                "in-memory process reconstruction, not OS crash or atomic disk transaction",
                "correlated toy inputs/arms; no external blind task benchmark",
                "conservative time bounds can reject useful leases early",
                "observed evaluation is now regression data; no tuning performed",
                "no authentication, real time authority, consciousness or life claim"]}


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--state", required=True)
    p.add_argument("--output", required=True)
    args = p.parse_args()
    r = experiment(json.loads(Path(args.state).read_text()))
    with Path(args.output).open("x") as f:
        json.dump(r, f, indent=2, sort_keys=True)
        f.write("\n")
    print(json.dumps({"summary": r["summary"], "checks": r["checks"]}))
    if not r["all_checks_pass"]:
        raise SystemExit("recovery contract failed")
