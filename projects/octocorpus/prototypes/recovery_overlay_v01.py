"""Anchored replay and bounded-clock wrapper. Caller supplies a trusted anchor."""
from dataclasses import asdict
import hashlib
import json

from context_overlay_v01 import Overlay, Rule
from shared_overlay_v01 import Transfer
from lease_overlay_v01 import Lease, LeaseArm, tick

INTENT = "octocorpus.digital-only.no-consciousness-claim.v1"


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def digest(snapshot):
    return hashlib.sha256(canonical(snapshot).encode()).hexdigest()


def decode_lease(data):
    def overlay(o):
        return Overlay(o["context"], o["parent"], Rule(tuple(o["rule"]["weights"]), o["rule"]["threshold"]))
    t = data["transfer"]
    return Lease(Transfer(overlay(t["source"]), overlay(t["local"])),
                 data["writer_epoch"], data["issued_at"], data["lease_expires_at"])


class RecoverableArm:
    def __init__(self, base, error_bound=1):
        tick(error_bound)
        self.arm = LeaseArm(base)
        self.error_bound = error_bound
        self.events = []
        self.lower_bound = None
        self.rejection_reason = None

    def observe(self, local_clock):
        tick(local_clock)
        self.lower_bound = max(0, local_clock - self.error_bound)
        upper = max(self.arm.logical_clock, local_clock + self.error_bound)
        self.arm.advance(upper)
        self.events.append(["clock", local_clock])

    def install(self, lease):
        if self.lower_bound is None:
            self.rejection_reason = "clock_required"
            return False
        if lease.issued_at > self.lower_bound:
            self.rejection_reason = "uncertain_future"
            return False
        ok = self.arm.install(lease)
        self.rejection_reason = self.arm.rejection_reason
        if ok:
            self.events.append(["install", asdict(lease)])
        return ok

    def retire_root(self, root):
        self.arm.retire_root(root)
        self.events.append(["retire", root])

    def predict(self, observation, context):
        if self.lower_bound is None:
            return self.arm.arm.base.predict(observation)
        return self.arm.predict(observation, context)

    def snapshot(self):
        return json.loads(canonical({"schema": "octocorpus.recovery.v1",
            "intent": INTENT, "base": asdict(self.arm.arm.base),
            "error_bound": self.error_bound, "events": self.events}))

    @classmethod
    def restore(cls, snapshot, expected_digest, expected_base, local_clock, error_bound=1):
        if not isinstance(expected_digest, str) or digest(snapshot) != expected_digest:
            raise ValueError("anchor mismatch or missing")
        keys = {"schema", "intent", "base", "error_bound", "events"}
        if (set(snapshot) != keys or snapshot["schema"] != "octocorpus.recovery.v1"
                or snapshot["intent"] != INTENT or snapshot["error_bound"] != error_bound
                or canonical(snapshot["base"]) != canonical(asdict(expected_base))):
            raise ValueError("checkpoint contract mismatch")
        candidate = cls(expected_base, error_bound)
        for event in snapshot["events"]:
            if not isinstance(event, list) or len(event) != 2:
                raise ValueError("invalid event")
            op, value = event
            if op == "clock":
                candidate.observe(value)
            elif op == "install":
                lease = decode_lease(value)
                if not candidate.install(lease):
                    raise ValueError("invalid accepted-lease replay")
            elif op == "retire":
                candidate.retire_root(value)
            else:
                raise ValueError("unknown event")
        candidate.events = json.loads(canonical(snapshot["events"]))
        # A fresh bounded clock reading is mandatory after offline time.
        candidate.observe(local_clock)
        return candidate
