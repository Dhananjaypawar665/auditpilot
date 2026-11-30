
from copy import deepcopy

from auditpilot.schemas import Finding

from auditpilot.tools.risk_tools import (
    build_ranked_findings
)


EVIDENCE_REQUESTS = {
    "duplicate_payment": (
        "Verify original invoices and payment receipts."
    ),
    "split_payment": (
        "Obtain purchase orders and approval records."
    ),
    "ghost_vendor": (
        "Obtain GSTIN, PAN and vendor verification documents."
    ),
    "shared_bank_account": (
        "Verify account ownership and conflict declarations."
    ),
    "sunday_round_payment": (
        "Obtain business justification and additional approval."
    ),
}


def verify_finding(
    finding: dict,
    reference_findings: list[dict]
) -> dict:
    """Verify a finding against deterministic audit evidence."""

    result = deepcopy(finding)

    try:
        Finding.model_validate(finding)

    except Exception:

        result["status"] = "dropped"

        result["review_reason"] = (
            "Invalid finding schema."
        )

        return result

    reference = next(
        (
            item for item in reference_findings
            if item["id"] == finding["id"]
        ),
        None
    )

    if reference is None:

        result["status"] = "dropped"

        result["review_reason"] = (
            "Finding has no supporting audit evidence."
        )

        return result

    protected_fields = [
        "category",
        "title",
        "entry_ids",
        "evidence",
        "amount_at_risk_inr",
        "likelihood",
        "impact",
        "score",
        "risk_level",
        "rationale",
    ]

    for field in protected_fields:

        if finding.get(field) != reference.get(field):

            result["status"] = "dropped"

            result["review_reason"] = (
                f"Unsupported or modified field: {field}"
            )

            return result

    category = finding["category"]

    if category in EVIDENCE_REQUESTS:

        result["status"] = "needs_evidence"

        result["review_reason"] = (
            EVIDENCE_REQUESTS[category]
        )

    else:

        result["status"] = "confirmed"

        result["review_reason"] = (
            "Finding reproduced using deterministic audit tools. "
            "Human approval remains mandatory."
        )

    return result


def review_findings(findings: list[dict]) -> dict:
    """Run bounded evidence review for up to three rounds."""

    reference = build_ranked_findings()["findings"]

    reviewed = deepcopy(findings)

    history = []

    for round_number in range(1, 4):

        previous = deepcopy(reviewed)

        reviewed = [
            verify_finding(finding, reference)
            for finding in reviewed
        ]

        history.append({
            "round": round_number,
            "confirmed": sum(
                f["status"] == "confirmed"
                for f in reviewed
            ),
            "needs_evidence": sum(
                f["status"] == "needs_evidence"
                for f in reviewed
            ),
            "dropped": sum(
                f["status"] == "dropped"
                for f in reviewed
            )
        })

        if previous == reviewed:
            break

    confirmed = [
        f for f in reviewed
        if f["status"] == "confirmed"
    ]

    needs_evidence = [
        f for f in reviewed
        if f["status"] == "needs_evidence"
    ]

    dropped = [
        f for f in reviewed
        if f["status"] == "dropped"
    ]

    expected_ids = {
        f["id"] for f in reference
    }

    received_ids = [
        f.get("id") for f in findings
    ]

    coverage_complete = (
        set(received_ids) == expected_ids
        and len(received_ids) == len(expected_ids)
    )

    return {
        "test": "review_findings",
        "rounds": len(history),
        "history": history,
        "total_findings": len(reviewed),
        "confirmed_count": len(confirmed),
        "needs_evidence_count": len(needs_evidence),
        "dropped_count": len(dropped),
        "coverage_complete": coverage_complete,
        "confirmed": confirmed,
        "needs_evidence": needs_evidence,
        "dropped": dropped,
        "human_review_required": True
    }


