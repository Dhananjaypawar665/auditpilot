
from auditpilot.tools.audit_tools import (
    check_approval_limits,
    find_split_payments,
    vendor_bank_overlap,
    find_ghost_vendors,
    find_weekend_round,
    check_trial_balance,
)

from auditpilot.tools.policy_tools import (
    load_policy_clauses
)


def check_policy_compliance() -> dict:
    """Detect financial policy violations with clause citations."""

    clauses = {
        clause["clause_id"]: clause
        for clause in load_policy_clauses()
    }

    findings = []

    def add_finding(
        category,
        clause_id,
        entry_ids,
        evidence
    ):

        if not entry_ids:
            return

        clause = clauses[clause_id]

        findings.append({
            "category": category,
            "clause_id": clause_id,
            "policy_title": clause["title"],
            "policy_quote": clause["text"],
            "entry_ids": sorted(set(entry_ids)),
            "evidence": evidence
        })

    # Self-approval and authorization checks
    approvals = check_approval_limits()

    add_finding(
        "self_approval",
        "4.3",
        approvals["stats"]["self_approved_ids"],
        {
            "count": approvals["stats"][
                "self_approval_count"
            ]
        }
    )

    # Split payment checks
    splits = find_split_payments()

    add_finding(
        "split_payment",
        "4.4",
        splits["flagged_ids"],
        splits["stats"]
    )

    # Vendor verification
    ghosts = find_ghost_vendors()

    add_finding(
        "vendor_verification",
        "5.1",
        ghosts["flagged_ids"],
        ghosts["stats"]
    )

    # Shared bank accounts
    overlap = vendor_bank_overlap()

    add_finding(
        "bank_account_conflict",
        "5.2",
        overlap["flagged_ids"],
        overlap["stats"]
    )

    # Sunday payment checks
    weekend = find_weekend_round()

    add_finding(
        "sunday_payment",
        "6.1",
        weekend["flagged_ids"],
        weekend["stats"]
    )

    # Trial balance checks
    balance = check_trial_balance()

    add_finding(
        "trial_balance_gap",
        "7.1",
        balance["flagged_ids"],
        balance["stats"]
    )

    return {
        "test": "check_policy_compliance",
        "finding_count": len(findings),
        "findings": findings
    }
