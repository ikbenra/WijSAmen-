"""One-hop, honest-lineage transfer. In-process simulation, not authentication."""
from dataclasses import dataclass
import re

from context_overlay_v01 import Overlay, OverlayArm


def validate_root(root):
    if not isinstance(root, str) or not re.fullmatch(r"[0-9a-f]{64}", root):
        raise ValueError("source version must be a sha256 digest")


@dataclass(frozen=True)
class Transfer:
    source: Overlay
    local: Overlay

    def __post_init__(self):
        if (not self.source.context or self.source.context != self.local.context
                or self.source.rule != self.local.rule):
            raise ValueError("transfer must preserve source context and rule")
        validate_root(self.source.parent)
        validate_root(self.local.parent)

    @property
    def root(self):
        return self.source.version()

    @classmethod
    def originate(cls, overlay):
        return cls(overlay, overlay)

    def rebase(self, base):
        return Transfer(self.source, Overlay(self.source.context,
                                            base.fingerprint(), self.source.rule))


class LineageArm:
    def __init__(self, base):
        self.arm = OverlayArm(base)
        self.lineage = {}  # local version -> immutable original source version
        self.retired_roots = set()

    @property
    def base(self):
        return self.arm.base

    def install(self, transfer):
        if not isinstance(transfer, Transfer):
            raise ValueError("source-bearing transfer required")
        if transfer.root in self.retired_roots:
            raise ValueError("retired source cannot be reactivated")
        version = self.arm.install(transfer.local)
        # Identical local payloads can have different legitimate origins.
        # Depend on their union: revoking either is deliberately conservative.
        self.lineage.setdefault(version, set()).add(transfer.root)
        return version

    def retire_root(self, root):
        validate_root(root)
        self.retired_roots.add(root)  # allowed before any payload arrives
        for version, ancestors in self.lineage.items():
            if root in ancestors:
                self.arm.retire(version)

    def predict(self, observation, context):
        return self.arm.predict(observation, context)


class SharedNodule:
    """Append-only payload history and monotonic tombstones; no transport."""
    def __init__(self):
        self.history = {}
        self.retired_roots = set()

    def publish(self, transfer):
        if not isinstance(transfer, Transfer):
            raise ValueError("source-bearing transfer required")
        if transfer.root in self.retired_roots:
            raise ValueError("retired source cannot be published")
        self.history[transfer.root] = transfer

    def transfer(self, root, base):
        if root in self.retired_roots:
            raise ValueError("retired source cannot be transferred")
        return self.history[root].rebase(base)

    def retire_root(self, root):
        validate_root(root)
        self.retired_roots.add(root)

    def synchronize(self, arm):
        for root in sorted(self.retired_roots):
            arm.retire_root(root)
        return len(self.retired_roots)  # logical deliveries, not joules or bytes
