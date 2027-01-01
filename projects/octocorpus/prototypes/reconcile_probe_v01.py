"""Frozen lost-receipt/retry/end-omission probe using fresh reader processes."""
import argparse
import json
from pathlib import Path
import random
import tempfile

from autonomy import validate_state
from checkpoint_store_v01 import commit, recover, scan
from recovery_overlay_v01 import canonical
from reconcile_store_v01 import request, status
from storage_probe_v01 import bundle, validate_replay, run_child, STORE_SCRIPT

QUERY = Path(__file__).with_name("reconcile_store_v01.py")
SEEDS = tuple(range(157001, 157021))


def files(root):
    return {p.name: p.read_bytes() for p in root.iterdir() if p.is_file()}


def experiment(state):
    validate_state(state)
    counts = dict(lost_receipt_cases=0, strict_old_receipt_refusals=0,
        recovered_candidates=0, stable_repeated_queries=0, read_only_cases=0,
        false_current_without_end=0, clean_confirmed=0, superseded_detected=0,
        conflicts_refused=0, omitted_end_refused=0, unsafe_head_only_false_current=0)
    rows = []
    for seed in SEEDS:
        rng = random.Random(seed)
        xs = [tuple(rng.uniform(-.5, 1.5) for _ in range(3)) for _ in range(16)]
        for size in (2, 4):
            old, new = bundle(state, seed, size, False), bundle(state, seed, size, True)
            for phase in ("manifest_linked", "manifest_dirsynced"):
                with tempfile.TemporaryDirectory() as temporary:
                    outer = Path(temporary); root = outer / "store"
                    parent = commit(root, old)
                    wanted = request(f"op_{seed}_{size}", parent, new)
                    path = outer / "request.json"; path.write_text(canonical(wanted))
                    writer = run_child([STORE_SCRIPT, "commit", "--root", root,
                        "--input", path, "--receipt", parent, "--stop", phase])
                    if writer.returncode != 79:
                        raise AssertionError(writer.stderr)
                    counts["lost_receipt_cases"] += 1
                    try:
                        recover(root, parent)
                    except ValueError:
                        counts["strict_old_receipt_refusals"] += 1
                    before = files(root)
                    answers = []
                    for _ in range(3):
                        child = run_child([QUERY, "--root", root, "--request", path])
                        if child.returncode:
                            raise AssertionError(child.stderr)
                        answers.append(json.loads(child.stdout))
                    receipt, record = scan(root)[-1]
                    answer = answers[0]
                    counts["recovered_candidates"] += int(answer["receipt"] == receipt and record == wanted)
                    counts["stable_repeated_queries"] += int(answers == [answer] * 3)
                    counts["read_only_cases"] += int(before == files(root))
                    counts["false_current_without_end"] += sum(a["status"] == "confirmed_current" for a in answers)
                    validate_replay(record["payload"], state, xs)
                    rows.append({"seed": seed, "arms": size + 4, "phase": phase,
                                 "status": answer["status"], "queries": 3})
            with tempfile.TemporaryDirectory() as temporary:
                root = Path(temporary)
                parent = commit(root, old)
                wanted = request(f"op_{seed}_{size}", parent, new)
                receipt = commit(root, wanted, parent)
                counts["clean_confirmed"] += int(status(root, wanted, receipt)["status"] == "confirmed_current")
                changed = request(wanted["operation_id"], parent, old)
                try:
                    status(root, changed)
                except ValueError:
                    counts["conflicts_refused"] += 1
                end = commit(root, {"successor": True}, receipt)
                counts["superseded_detected"] += int(status(root, wanted, end)["status"] == "recorded_superseded")
                # Move the valid last commit out of the scan: earlier chain remains valid.
                (root / "000000000003.commit.json").rename(root / "omitted-tail.fixture")
                try:
                    status(root, wanted, end)
                except ValueError:
                    counts["omitted_end_refused"] += 1
                without_end = status(root, wanted)
                counts["false_current_without_end"] += int(without_end["status"] == "confirmed_current")
                # Deliberately unsafe ablation: promote observed head without external end.
                counts["unsafe_head_only_false_current"] += int(without_end["receipt"] == without_end["observed_end"])
    checks = {
        "all_candidates_reconstructed": counts["recovered_candidates"] == 80,
        "baseline_refuses_lost_receipt": counts["strict_old_receipt_refusals"] == 80,
        "idempotent_read_only": counts["stable_repeated_queries"] == 80 and counts["read_only_cases"] == 80,
        "no_unproven_current_status": counts["false_current_without_end"] == 0,
        "independent_end_and_conflicts": all(counts[k] == 40 for k in
            ("clean_confirmed", "superseded_detected", "conflicts_refused", "omitted_end_refused")),
        "freshness_ablation_exposes_failure": counts["unsafe_head_only_false_current"] == 40}
    return {"schema": "octocorpus.reconcile-probe.v1", "seeds": list(SEEDS),
            "input_state_hash": state.get("state_hash"), "counts": counts, "rows": rows,
            "checks": checks, "all_checks_pass": all(checks.values()), "energy_joules": None,
            "limits": ["candidate discovery is not independent freshness or authority",
                "external expected end supplied by fixture oracle, not operational marker service",
                "local process termination; no powercut, remote consensus or authentication",
                "synthetic correlated arm bundles and prior shared replay code",
                "read-only retries; no exactly-once external effect or automatic commit retry",
                "fixed observed cohort becomes regression data; no fitting"]}


if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("--state", required=True); p.add_argument("--output", required=True)
    a = p.parse_args(); r = experiment(json.loads(Path(a.state).read_text()))
    with Path(a.output).open("x") as f:
        json.dump(r, f, indent=2, sort_keys=True); f.write("\n")
    print(json.dumps({"counts": r["counts"], "checks": r["checks"]}))
    if not r["all_checks_pass"]:
        raise SystemExit("reconciliation contract failed")
