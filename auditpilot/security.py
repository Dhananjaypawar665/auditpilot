
import json

from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4


ROOT = Path(__file__).resolve().parents[1]

LOG_DIR = ROOT / "logs"

LOG_FILE = LOG_DIR / "audit_events.jsonl"


ALLOWED_EVENTS = {
    "audit_started",
    "audit_completed",
    "audit_blocked",
    "evaluation_completed",
    "approval_blocked",
    "approval_completed"
}


ALLOWED_FIELDS = {
    "finding_count",
    "transaction_count",
    "confirmed_count",
    "needs_evidence_count",
    "dropped_count"
}


def new_run_id() -> str:

    return uuid4().hex


def mask_identifier(value: str) -> str:

    if len(value) <= 4:
        return "****"

    return "*" * (len(value) - 4) + value[-4:]


def log_event(
    event: str,
    run_id: str,
    **details
) -> dict:

    if event not in ALLOWED_EVENTS:
        raise ValueError("Unsupported audit event")

    if len(run_id) != 32 or any(
        c not in "0123456789abcdef"
        for c in run_id
    ):
        raise ValueError("Invalid run ID")

    safe_details = {
        key: value
        for key, value in details.items()
        if key in ALLOWED_FIELDS
        and type(value) is int
        and value >= 0
    }

    record = {
        "timestamp": datetime.now(
            timezone.utc
        ).isoformat(),
        "event": event,
        "run_id": run_id,
        "details": safe_details
    }

    LOG_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    with LOG_FILE.open(
        "a",
        encoding="utf-8"
    ) as file:

        file.write(
            json.dumps(record) + "\n"
        )

    return record
