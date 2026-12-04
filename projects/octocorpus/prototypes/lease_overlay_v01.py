"""Logical-clock leases over honest, source-linked transfers. No authentication."""
from dataclasses import dataclass
from shared_overlay_v01 import LineageArm, Transfer


def tick(value):
    if type(value) is not int or value < 0:
        raise ValueError("nonnegative integer tick required")


@dataclass(frozen=True)
class Lease:
    transfer: Transfer
    writer_epoch: int
    issued_at: int
    lease_expires_at: int | None

    def __post_init__(self):
        if not isinstance(self.transfer, Transfer):
            raise ValueError("transfer required")
        tick(self.writer_epoch)
        tick(self.issued_at)
        if self.lease_expires_at is not None:
            tick(self.lease_expires_at)
            if self.lease_expires_at <= self.issued_at:
                raise ValueError("empty lease")


class LeaseArm:
    def __init__(self, base, enforce_epochs=True):
        self.arm = LineageArm(base)
        self.logical_clock = 0
        self.watermarks = {}
        self.active_leases = {}
        self.history = []
        self.rejection_reason = None
        self.enforce_epochs = enforce_epochs

    def advance(self, now):
        tick(now)
        if now < self.logical_clock:
            raise ValueError("clock regression")
        self.logical_clock = now

    def install(self, lease):
        now = self.logical_clock
        transfer = lease.transfer
        key = (transfer.source.parent, transfer.source.context)
        previous = self.watermarks.get(key)
        reason = None
        if transfer.root in self.arm.retired_roots:
            reason = "retired"
        elif lease.issued_at > now:
            reason = "future"
        elif lease.lease_expires_at is not None and now >= lease.lease_expires_at:
            reason = "expired"
        elif self.enforce_epochs and previous is not None:
            if lease.writer_epoch < previous.writer_epoch:
                reason = "stale_epoch"
            elif lease.writer_epoch == previous.writer_epoch and lease != previous:
                reason = "epoch_conflict"
        if reason:
            self.rejection_reason = reason
            return False
        self.arm.install(transfer)
        self.watermarks[key] = lease
        self.active_leases[transfer.local.context] = lease
        self.history.append(lease)
        self.rejection_reason = None
        return True

    def retire_root(self, root):
        self.arm.retire_root(root)

    def predict(self, observation, context):
        lease = self.active_leases.get(context)
        if lease is None or (lease.lease_expires_at is not None
                             and self.logical_clock >= lease.lease_expires_at):
            return self.arm.base.predict(observation)
        return self.arm.predict(observation, context)
