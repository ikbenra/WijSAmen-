"""Append-only POSIX checkpoint publication; caller owns the current receipt."""
import argparse
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import uuid

from recovery_overlay_v01 import canonical

PHASES = ("data_half", "data_fsynced", "data_linked", "data_dirsynced",
          "manifest_half", "manifest_fsynced", "manifest_linked", "manifest_dirsynced")


def sha(data):
    return hashlib.sha256(data).hexdigest()


def is_digest(value):
    return isinstance(value, str) and re.fullmatch(r"[0-9a-f]{64}", value) is not None


def sync_dir(root):
    fd = os.open(root, os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def phase_stop(phase, stop):
    if phase == stop:
        os._exit(79)


def publish(root, name, data, kind, stop):
    stage = root / (".stage-" + uuid.uuid4().hex)
    with stage.open("xb") as stream:
        middle = max(1, len(data) // 2)
        stream.write(data[:middle])
        stream.flush()
        phase_stop(kind + "_half", stop)
        stream.write(data[middle:])
        stream.flush()
        os.fsync(stream.fileno())
        phase_stop(kind + "_fsynced", stop)
    target = root / name
    try:
        os.link(stage, target)  # publication never overwrites existing history
    except FileExistsError:
        if kind != "data" or target.read_bytes() != data:
            raise ValueError("publication collision")
    phase_stop(kind + "_linked", stop)
    sync_dir(root)
    phase_stop(kind + "_dirsynced", stop)


def scan(root):
    paths = sorted(root.glob("*.commit.json"))
    parent = None
    result = []
    for generation, path in enumerate(paths, start=1):
        if path.name != f"{generation:012d}.commit.json":
            raise ValueError("generation gap or invalid name")
        raw = path.read_bytes()
        manifest = json.loads(raw)
        if (set(manifest) != {"schema", "generation", "parent", "snapshot"}
                or manifest["schema"] != "octocorpus.store.v1"
                or type(manifest["generation"]) is not int
                or manifest["generation"] != generation
                or manifest["parent"] != parent or not is_digest(manifest["snapshot"])
                or raw != canonical(manifest).encode()):
            raise ValueError("invalid commit chain")
        payload = (root / (manifest["snapshot"] + ".snapshot.json")).read_bytes()
        if sha(payload) != manifest["snapshot"]:
            raise ValueError("snapshot hash mismatch")
        snapshot = json.loads(payload)
        if not isinstance(snapshot, dict):
            raise ValueError("snapshot object required")
        parent = sha(raw)
        result.append((parent, snapshot))
    return result


def recover(root, expected_receipt):
    root = Path(root)
    if not is_digest(expected_receipt):
        raise ValueError("trusted current receipt required")
    with (root / ".writer.lock").open("a+b") as lock:
        fcntl.flock(lock, fcntl.LOCK_SH)
        records = scan(root)
        if not records or records[-1][0] != expected_receipt:
            raise ValueError("current receipt mismatch; reconcile before continuing")
        return records[-1][1]


def commit(root, snapshot, expected_receipt=None, stop=None):
    if not isinstance(snapshot, dict) or stop is not None and stop not in PHASES:
        raise ValueError("invalid checkpoint or stop point")
    root = Path(root)
    root.mkdir(parents=True, exist_ok=True)
    with (root / ".writer.lock").open("a+b") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        records = scan(root)
        parent = records[-1][0] if records else None
        if parent != expected_receipt:
            raise ValueError("stale writer receipt")
        payload = canonical(snapshot).encode()
        object_digest = sha(payload)
        publish(root, object_digest + ".snapshot.json", payload, "data", stop)
        generation = len(records) + 1
        manifest = canonical({"schema": "octocorpus.store.v1", "generation": generation,
                              "parent": parent, "snapshot": object_digest}).encode()
        publish(root, f"{generation:012d}.commit.json", manifest, "manifest", stop)
        return sha(manifest)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("action", choices=("commit", "recover"))
    p.add_argument("--root", required=True)
    p.add_argument("--input")
    p.add_argument("--receipt")
    p.add_argument("--stop", choices=PHASES)
    args = p.parse_args()
    try:
        if args.action == "commit":
            print(commit(args.root, json.loads(Path(args.input).read_text()), args.receipt, args.stop))
        else:
            print(canonical(recover(args.root, args.receipt)))
    except (ValueError, OSError, TypeError, KeyError) as error:
        raise SystemExit("REFUSED: " + str(error))
