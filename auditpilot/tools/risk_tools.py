
from pathlib import Path

import pandas as pd

from auditpilot.schemas import Finding

from auditpilot.tools.audit_tools import (
    find_duplicates,
    find_split_payments,
    find_weekend_round,
    check_approval_limits,
    vendor_bank_overlap,
    find_ghost_vendors,
    check_trial_balance,
)


ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data"


def calculate_exposure(entry_ids: list[str]) -> float:
    """Calculate exposure using unique financial transaction IDs."""

    ledger = pd.read_csv(DATA / "ledger.csv")

    valid_ids = set(ledger["entry_id"])
    requested = set(entry_ids)

    if not requested.issubset(valid_ids):
        raise ValueError("Unknown transaction ID")

    selected = ledger[
        ledger["entry_id"].isin(requested)
    ]

    paise = (
        selected["amount_inr"] * 100
    ).round().astype("int64")

    return round(int(paise.sum()) / 100, 2)


def calculate_impact(
    amount: float,
    fraud_indicator: bool = False
) -> int:
    """Determine financial impact using a fixed risk rubric."""

    if fraud_indicator or amount >= 1000000:
        return 5

    if amount >= 500000:
        return 4

    if amount >= 100000:
        return 3

    if amount >= 25000:
        return 2

    return 1


def calculate_score(
    likelihood: int,
    impact: int
) -> int:
    """Calculate risk score from likelihood and impact."""

    if not 1 <= likelihood <= 5:
        raise ValueError("Invalid likelihood")

    if not 1 <= impact <= 5:
        raise ValueError("Invalid impact")

    return likelihood * impact


def risk_level(score: int) -> str:
    """Convert numerical risk score to risk classification."""

    if not 1 <= score <= 25:
        raise ValueError("Invalid risk score")

    if score >= 20:
        return "CRITICAL"

    if score >= 12:
        return "HIGH"

    if score >= 6:
        return "MEDIUM"

    return "LOW"


def build_ranked_findings() -> dict:
    """Build evidence-based ranked findings using audit tools."""

    findings = []

    def add_finding(
        category,
        title,
        entry_ids,
        evidence,
        likelihood,
        rationale,
        fraud_indicator=False,
        amount_override=None
    ):

        if not entry_ids:
            return

        ids = sorted(set(entry_ids))

        if amount_override is None:
            amount = calculate_exposure(ids)
        else:
            amount = round(
                abs(float(amount_override)), 2
            )

        impact = calculate_impact(
            amount,
            fraud_indicator
        )

        score = calculate_score(
            likelihood,
            impact
        )

        finding = Finding(
            id=f"FIND-{len(findings) + 1:03d}",
            category=category,
            title=title,
            entry_ids=ids,
            evidence=evidence,
            amount_at_risk_inr=amount,
            likelihood=likelihood,
            impact=impact,
            score=score,
            rationale=rationale,
            status="pending"
        )

        findings.append(
            finding.model_dump()
        )

    # 1. Duplicate payments

    duplicates = find_duplicates()

    add_finding(
        "duplicate_payment",
        "Potential duplicate payments",
        duplicates["flagged_ids"],
        duplicates["stats"],
        4,
        "Repeated payment attributes require verification."
    )

    # 2. Split payments

    splits = find_split_payments()

    for group in splits["stats"]["groups"]:

        add_finding(
            "split_payment",
            f"Potential split payments: {group['vendor_id']}",
            group["entry_ids"],
            group,
            4,
            "Grouped payments may bypass approval thresholds."
        )

    # 3. Unverified vendors

    ghosts = find_ghost_vendors()

    add_finding(
        "ghost_vendor",
        "Vendors missing verification documents",
        ghosts["flagged_ids"],
        ghosts["stats"],
        4,
        "Vendor identity documentation is incomplete."
    )

    # 4. Vendor bank account overlap

    overlap = vendor_bank_overlap()

    add_finding(
        "shared_bank_account",
        "Employee-vendor bank account conflict",
        overlap["flagged_ids"],
        overlap["stats"],
        5,
        "Shared bank accounts indicate a potential conflict.",
        fraud_indicator=True
    )

    # 5. Self-approved payments

    approvals = check_approval_limits()

    add_finding(
        "self_approval",
        "Self-approved financial transactions",
        approvals["stats"]["self_approved_ids"],
        {
            "count": approvals["stats"][
                "self_approval_count"
            ]
        },
        4,
        "Transactions violate segregation of duties."
    )

    # 6. Sunday round payments

    weekend = find_weekend_round()

    add_finding(
        "sunday_round_payment",
        "Suspicious Sunday round-amount payments",
        weekend["flagged_ids"],
        weekend["stats"],
        3,
        "Unusual payment timing requires additional review."
    )

    # 7. Trial balance discrepancy

    balance = check_trial_balance()

    add_finding(
        "trial_balance_gap",
        "Trial balance reconciliation discrepancy",
        balance["flagged_ids"],
        balance["stats"],
        5,
        "Accounting totals do not reconcile.",
        amount_override=balance["stats"][
            "difference_inr"
        ]
    )

    # Rank findings

    findings.sort(
        key=lambda f: (
            -f["score"],
            -f["amount_at_risk_inr"],
            f["id"]
        )
    )

    for finding in findings:

        finding["risk_level"] = risk_level(
            finding["score"]
        )

    # Avoid counting the same transaction twice.

    unique_ids = sorted({
        entry_id
        for finding in findings
        for entry_id in finding["entry_ids"]
        if not entry_id.startswith("TB-")
    })

    total_exposure = calculate_exposure(
        unique_ids
    )

    summary = {
        "CRITICAL": 0,
        "HIGH": 0,
        "MEDIUM": 0,
        "LOW": 0
    }

    for finding in findings:
        summary[finding["risk_level"]] += 1

    return {
        "test": "build_ranked_findings",
        "finding_count": len(findings),
        "unique_flagged_transactions": len(unique_ids),
        "total_flagged_transaction_value_inr": total_exposure,
        "reconciliation_difference_inr": (
            balance["stats"]["difference_inr"]
        ),
        "risk_summary": summary,
        "findings": findings
    }
