"""Read-only receipt reconciliation; record discovery does not establish freshness."""
import argparse
import fcntl
import json
from pathlib import Path
import re

from checkpoint_store_v01 import scan, is_digest
from recovery_overlay_v01 import canonical


def request(operation_id, parent, payload):
    if (not isinstance(operation_id, str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,80}", operation_id)
            or parent is not None and not is_digest(parent) or not isinstance(payload, dict)):
        raise ValueError("invalid request")
    return json.loads(canonical({"schema": "octocorpus.request.v1", "operation_id": operation_id,
                                 "parent": parent, "payload": payload}))


def status(root, wanted, expected_end=None):
    if not isinstance(wanted, dict) or set(wanted) != {"schema", "operation_id", "parent", "payload"}:
        raise ValueError("invalid request schema")
    if canonical(wanted) != canonical(request(wanted["operation_id"], wanted["parent"], wanted["payload"])):
        raise ValueError("request contract mismatch")
    if expected_end is not None and not is_digest(expected_end):
        raise ValueError("invalid independent end marker")
    root = Path(root)
    # r+b: status must not create even a lock file.
    with (root / ".writer.lock").open("r+b") as lock:
        fcntl.flock(lock, fcntl.LOCK_SH)
        records = scan(root)
        observed_end = records[-1][0] if records else None
        if expected_end is not None and expected_end != observed_end:
            raise ValueError("incomplete or changed end; reconcile independent marker")
        matches = [(i, receipt, value) for i, (receipt, value) in enumerate(records)
                   if value.get("schema") == "octocorpus.request.v1"
                   and value.get("operation_id") == wanted["operation_id"]]
        if not matches:
            return {"status": "not_found_unconfirmed", "receipt": None,
                    "observed_end": observed_end, "authority_to_execute": False}
        if len(matches) != 1:
            raise ValueError("ambiguous duplicate operation ID")
        i, receipt, value = matches[0]
        actual_parent = records[i - 1][0] if i else None
        if canonical(value) != canonical(wanted) or wanted["parent"] != actual_parent:
            raise ValueError("operation payload or parent conflict")
        if receipt != observed_end:
            result = "recorded_superseded"
        else:
            result = "confirmed_current" if expected_end is not None else "recorded_unconfirmed"
        return {"status": result, "receipt": receipt, "observed_end": observed_end,
                "authority_to_execute": False}


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--root", required=True)
    p.add_argument("--request", required=True)
    p.add_argument("--expected-end")
    a = p.parse_args()
    try:
        print(canonical(status(a.root, json.loads(Path(a.request).read_text()), a.expected_end)))
    except (ValueError, OSError, TypeError, KeyError) as error:
        raise SystemExit("REFUSED: " + str(error))
