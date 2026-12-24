"""Frozen transfer/retirement contract. No optimization or final-set fitting."""
import argparse
import hashlib
import json
from pathlib import Path
import random

from autonomy import validate_state
from context_overlay_v01 import Overlay, Rule
from shared_overlay_v01 import LineageArm, SharedNodule, Transfer

SEEDS = tuple(range(47001, 47021))
MODES = ("local_only", "propagated", "lineage_reset", "delivery_gap")


def observations(seed):
    rng = random.Random(seed)
    return [tuple(rng.uniform(-0.5, 1.5) for _ in range(3)) for _ in range(64)]


def reference(weights, observation):
    # Independent base-only oracle: does not call Rule or OverlayArm.
    return int(weights[0] * observation[0] + weights[1] * observation[1]
               + weights[2] * observation[2] >= 2)


def cohort(state, seed, sic_arms, mode):
    kinds = ["C"] * 2 + ["Si"] * 2 + ["SiC_N"] * sic_arms
    arms = [LineageArm(Rule(tuple(state["policies"][k]))) for k in kinds]
    nodule = SharedNodule()
    source = Transfer.originate(Overlay("B", arms[0].base.fingerprint(),
                                       Rule((-1, -2, -1), -1)))
    arms[0].install(source)
    nodule.publish(source)
    deliveries = 1  # source -> head publication
    payloads = []
    for arm in arms[1:]:
        transfer = nodule.transfer(source.root, arm.base)
        if mode == "lineage_reset":
            # Deliberately unsafe adapter: discards the original source.
            transfer = Transfer.originate(transfer.local)
        arm.install(transfer)
        payloads.append(transfer)
        deliveries += 1
    for arm in arms:
        arm.install(Transfer.originate(Overlay("A", arm.base.fingerprint(),
                                              Rule((0, 0, 0), 0))))
    xs = observations(seed)
    base_hashes = [arm.base.fingerprint() for arm in arms]
    before = [[arm.predict(x, "B") for x in xs] for arm in arms]
    arms[0].retire_root(source.root)
    if mode != "local_only":
        nodule.retire_root(source.root)
        deliveries += 1  # source -> head retirement
        for i, arm in enumerate(arms[1:], start=1):
            if mode != "delivery_gap" or i != 1:
                deliveries += nodule.synchronize(arm)

    def mismatches():
        return [sum(arm.predict(x, "B") != reference(state["policies"][k], x)
                    for x in xs) for arm, k in zip(arms, kinds)]

    after = mismatches()
    stale_accepted = 0
    for arm, payload in zip(arms[1:], payloads):
        try:
            arm.install(payload)
            stale_accepted += 1
        except ValueError:
            pass
    if mode == "delivery_gap":
        deliveries += nodule.synchronize(arms[1])
    recovered = mismatches()
    source_effect = sum(before[i][j] != reference(state["policies"][k], x)
                        for i, k in enumerate(kinds) for j, x in enumerate(xs))
    return {"seed": seed, "sic_arms": sic_arms, "arm_count": len(arms),
            "mode": mode, "observations": len(xs),
            "source_effect_mismatches": source_effect,
            "mismatches_after_retirement": after,
            "mismatches_after_recovery": recovered,
            "stale_deliveries_accepted": stale_accepted,
            "logical_protocol_deliveries": deliveries,
            "healthy_context_preserved": all(arm.predict(x, "A") == 1
                                               for arm in arms for x in xs),
            "base_hashes_unchanged": base_hashes == [a.base.fingerprint() for a in arms]}


def experiment(state):
    validate_state(state)
    rows = [cohort(state, seed, size, mode) for seed in SEEDS
            for size in (2, 4) for mode in MODES]
    summary = {}
    for mode in MODES:
        selected = [row for row in rows if row["mode"] == mode]
        summary[mode] = {
            "arm_observations": sum(r["arm_count"] * r["observations"] for r in selected),
            "mismatches_after_retirement": sum(sum(r["mismatches_after_retirement"]) for r in selected),
            "mismatches_after_recovery": sum(sum(r["mismatches_after_recovery"]) for r in selected),
            "stale_deliveries_accepted": sum(r["stale_deliveries_accepted"] for r in selected),
            "logical_protocol_deliveries": sum(r["logical_protocol_deliveries"] for r in selected)}
    checks = {
        "propagated_zero_mismatches": summary["propagated"]["mismatches_after_retirement"] == 0,
        "propagated_rejects_all_stale": summary["propagated"]["stale_deliveries_accepted"] == 0,
        "local_control_detects_residual_effect": all(sum(r["mismatches_after_retirement"]) > 0 for r in rows if r["mode"] == "local_only"),
        "lineage_ablation_detects_residual_effect": all(sum(r["mismatches_after_retirement"]) > 0 for r in rows if r["mode"] == "lineage_reset"),
        "gap_is_visible_and_recovers": all(sum(r["mismatches_after_retirement"]) > 0 and sum(r["mismatches_after_recovery"]) == 0 for r in rows if r["mode"] == "delivery_gap"),
        "healthy_and_base_preserved": all(r["healthy_context_preserved"] and r["base_hashes_unchanged"] for r in rows)}
    return {"schema": "octocorpus.transfer-probe.v1", "seeds": list(SEEDS),
            "input_state_hash": state.get("state_hash"), "rows": rows,
            "summary": summary, "checks": checks, "all_checks_pass": all(checks.values()),
            "energy_joules": None, "training_or_selection": False,
            "limitations": ["honest lineage; no authentication or crash durability",
                "one-hop exact rule copy; no derived learning or semantic equivalence detection",
                "synchronous in-process delivery; partition leaves residual effects until recovery",
                "head is single point for new propagation; no replication or TTL",
                "identical local payload from multiple roots is conservatively retired on either",
                "message counts exclude healthy-overlay setup and stale-replay test traffic",
                "behavioral rollback is not task quality, energy savings, or consciousness",
                "6/8 arm instances share policies; no independent tasks or causal N ablation",
                "observed final cohort becomes regression data"]}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--state", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    result = experiment(json.loads(Path(args.state).read_text()))
    with Path(args.output).open("x", encoding="utf-8") as stream:
        json.dump(result, stream, indent=2, sort_keys=True)
        stream.write("\n")
    print(json.dumps({"summary": result["summary"], "checks": result["checks"]}))
    if not result["all_checks_pass"]:
        raise SystemExit("transfer retirement contract failed")


if __name__ == "__main__":
    main()
