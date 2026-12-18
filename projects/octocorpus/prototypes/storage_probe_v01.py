"""Real child-process termination at fixed write boundaries, on temporary files."""
import argparse
import json
import os
from pathlib import Path
import random
import subprocess
import sys
import tempfile

from autonomy import validate_state
from context_overlay_v01 import Overlay, Rule
from shared_overlay_v01 import Transfer
from lease_overlay_v01 import Lease
from recovery_overlay_v01 import RecoverableArm, canonical, digest
from checkpoint_store_v01 import PHASES, commit, recover, sha, phase_stop, sync_dir
from transfer_probe_v01 import reference

SEEDS = tuple(range(107001, 107021))
STORE_SCRIPT = Path(__file__).with_name("checkpoint_store_v01.py")
THIS_SCRIPT = Path(__file__).resolve()


def pair_write(root, value, stop=None):
    root = Path(root)
    root.mkdir(exist_ok=True)
    data = canonical(value).encode()
    with (root / "state.json").open("wb") as f:
        n = len(data) // 2
        f.write(data[:n]); f.flush()
        phase_stop("data_half", stop)
        f.write(data[n:]); f.flush(); os.fsync(f.fileno())
    phase_stop("data_fsynced", stop)
    phase_stop("data_linked", stop)  # matching boundary, no link in this baseline
    sync_dir(root)
    phase_stop("data_dirsynced", stop)
    anchor = sha(data).encode()
    with (root / "anchor.txt").open("wb") as f:
        f.write(anchor[:32]); f.flush()
        phase_stop("manifest_half", stop)
        f.write(anchor[32:]); f.flush(); os.fsync(f.fileno())
    phase_stop("manifest_fsynced", stop)
    phase_stop("manifest_linked", stop)  # no link in this baseline
    sync_dir(root)
    phase_stop("manifest_dirsynced", stop)
    return sha(data)


def pair_read(root, expected, strict=True):
    root = Path(root)
    raw = (root / "state.json").read_bytes()
    if (root / "anchor.txt").read_text() != expected:
        raise ValueError("pair anchor mismatch")
    if strict and sha(raw) != expected:
        raise ValueError("pair payload mismatch")
    return json.loads(raw)


def bundle(state, seed, size, retired):
    kinds = ["C"] * 2 + ["Si"] * 2 + ["SiC_N"] * size
    arms = []
    for kind in kinds:
        base = Rule(tuple(state["policies"][kind]))
        source = Transfer.originate(Overlay("B", base.fingerprint(), Rule((0, 0, 0), 0)))
        arm = RecoverableArm(base)
        arm.observe(0)
        arm.install(Lease(source, 1, 0, 100))
        arm.observe(2)
        if retired:
            arm.retire_root(source.root)
        arms.append({"kind": kind, "snapshot": arm.snapshot()})
    return {"seed": seed, "arms": arms, "retired": retired}


def validate_replay(value, state, xs):
    for item in value["arms"]:
        base = Rule(tuple(state["policies"][item["kind"]]))
        snap = item["snapshot"]
        arm = RecoverableArm.restore(snap, digest(snap), base, 3)
        expected = [reference(state["policies"][item["kind"]], x) if value["retired"] else 1 for x in xs]
        if [arm.predict(x, "B") for x in xs] != expected:
            raise AssertionError("replayed arm differs from independent action contract")


def run_child(args):
    return subprocess.run([sys.executable, *map(str, args)], capture_output=True, text=True, timeout=15)


def experiment(state):
    validate_state(state)
    counts = {mode: {"old_exact": 0, "refused": 0, "false_confirmation": 0}
              for mode in ("append_commit", "strict_pair", "no_payload_check")}
    rows = []
    clean_new = clean_old_refused = kills = 0
    for seed in SEEDS:
        rng = random.Random(seed)
        xs = [tuple(rng.uniform(-.5, 1.5) for _ in range(3)) for _ in range(16)]
        for size in (2, 4):
            old, new = bundle(state, seed, size, False), bundle(state, seed, size, True)
            for phase in PHASES:
                with tempfile.TemporaryDirectory() as temporary:
                    root = Path(temporary)
                    input_file = root / "new.json"
                    input_file.write_text(canonical(new))
                    appended, paired = root / "append", root / "pair"
                    receipt = commit(appended, old)
                    pair_receipt = pair_write(paired, old)
                    child = run_child([STORE_SCRIPT, "commit", "--root", appended,
                        "--input", input_file, "--receipt", receipt, "--stop", phase])
                    baseline = run_child([THIS_SCRIPT, "--pair-child", "--root", paired,
                        "--input", input_file, "--stop", phase])
                    if child.returncode != 79 or baseline.returncode != 79:
                        raise AssertionError((phase, child.stderr, baseline.stderr))
                    kills += 2
                    # The recovery reader is a fresh process, not the interrupted writer.
                    read = run_child([STORE_SCRIPT, "recover", "--root", appended, "--receipt", receipt])
                    outcomes = {}
                    for mode in counts:
                        try:
                            if mode == "append_commit":
                                if read.returncode:
                                    if "REFUSED:" not in read.stderr:
                                        raise AssertionError(read.stderr)
                                    raise ValueError("explicit child refusal")
                                value = json.loads(read.stdout)
                            else:
                                value = pair_read(paired, pair_receipt, strict=mode == "strict_pair")
                            outcome = "old_exact" if value == old else "false_confirmation"
                            if outcome == "old_exact":
                                validate_replay(value, state, xs)
                        except (ValueError, OSError):
                            outcome = "refused"
                        counts[mode][outcome] += 1
                        outcomes[mode] = outcome
                    rows.append({"seed": seed, "arms": size + 4, "phase": phase, "outcomes": outcomes})
            with tempfile.TemporaryDirectory() as temporary:
                root = Path(temporary)
                before = commit(root, old)
                after = commit(root, new, before)
                read = run_child([STORE_SCRIPT, "recover", "--root", root, "--receipt", after])
                if read.returncode or json.loads(read.stdout) != new:
                    raise AssertionError("clean committed state did not recover")
                validate_replay(json.loads(read.stdout), state, xs)
                clean_new += 1
                try:
                    recover(root, before)
                except ValueError:
                    clean_old_refused += 1
    checks = {
        "no_false_append_confirmation": counts["append_commit"]["false_confirmation"] == 0,
        "no_false_strict_pair_confirmation": counts["strict_pair"]["false_confirmation"] == 0,
        "availability_before_publication": all(r["outcomes"]["append_commit"] == "old_exact"
            for r in rows if r["phase"] not in ("manifest_linked", "manifest_dirsynced")),
        "unacknowledged_publication_refused": all(r["outcomes"]["append_commit"] == "refused"
            for r in rows if r["phase"] in ("manifest_linked", "manifest_dirsynced")),
        "negative_ablation_exposes_false_confirmation": counts["no_payload_check"]["false_confirmation"] > 0,
        "all_clean_commits_recover_and_old_receipts_refused": clean_new == 40 and clean_old_refused == 40}
    return {"schema": "octocorpus.storage-probe.v1", "seeds": list(SEEDS),
            "input_state_hash": state.get("state_hash"), "counts": counts, "rows": rows,
            "writer_processes_terminated": kills, "clean_new_recovered": clean_new,
            "clean_old_receipts_refused": clean_old_refused, "checks": checks,
            "all_checks_pass": all(checks.values()), "energy_joules": None,
            "limits": ["local POSIX process termination, not power-loss durability",
                "external current receipt remains a trust and availability dependency",
                "fresh reader process for append mode; pair reader is in the parent",
                "correlated toy arm bundles; no external blind task benchmark",
                "unacknowledged publication intentionally refuses instead of guessing completion",
                "trusted local filesystem; no signatures, multi-host consensus or cleanup",
                "observed fixed cohort becomes regression data; no fitting or tuning"]}


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--pair-child", action="store_true")
    p.add_argument("--root")
    p.add_argument("--input")
    p.add_argument("--stop")
    p.add_argument("--state")
    p.add_argument("--output")
    args = p.parse_args()
    if args.pair_child:
        print(pair_write(args.root, json.loads(Path(args.input).read_text()), args.stop))
    else:
        result = experiment(json.loads(Path(args.state).read_text()))
        with Path(args.output).open("x") as f:
            json.dump(result, f, indent=2, sort_keys=True); f.write("\n")
        print(json.dumps({k: result[k] for k in ("counts", "checks", "writer_processes_terminated")}))
        if not result["all_checks_pass"]:
            raise SystemExit("storage contract failed")
