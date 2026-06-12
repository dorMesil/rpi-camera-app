"""Domain-specific exceptions for clearer error surfaces."""


class SnapshotCaptureError(Exception):
    """Raised when a snapshot cannot be obtained (local or remote camera)."""
