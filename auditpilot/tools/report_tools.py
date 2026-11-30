
import hashlib
from pathlib import Path

from auditpilot.tools.audit_tools import (
    load_ledger,
    check_trial_balance
)

from auditpilot.tools.risk_tools import (
    build_ranked_findings,
    calculate_exposure
)

from auditpilot.tools.review_tools import (
    review_findings
)


ROOT = Path(__file__).resolve().parents[2]

DOCS = ROOT / "docs"

DRAFT_FILE = DOCS / "audit_memo.md"

FINAL_FILE = DOCS / "audit_memo_final.md"


def format_inr(amount: float) -> str:

    return f"INR {amount:,.2f}"


def document_hash(content: str) -> str:

    return hashlib.sha256(
        content.encode("utf-8")
    ).hexdigest()


def build_audit_snapshot(
    diagnostic: bool = False,
    ranked_findings: list | None = None
) -> dict:

    ledger = load_ledger()
    balance = check_trial_balance()

    ledger_ok = (
        ledger["stats"]["status"] == "PASSED"
    )

    balance_ok = (
        balance["stats"]["status"] == "PASSED"
    )

    if ledger_ok and balance_ok:

        gate_status = "PASSED"

    elif (
        diagnostic
        and ledger_ok
        and balance["stats"]["status"] == "FAILED"
        and balance["stats"]["ledger_debit_gap_inr"] == 0
        and balance["stats"]["difference_inr"] != 0
    ):

        gate_status = "DIAGNOSTIC"

    else:

        gate_status = "BLOCKED"

    if gate_status == "BLOCKED":

        return {
            "gate_status": gate_status,
            "ledger": ledger["stats"],
            "balance": balance["stats"],
            "approval_eligible": False,
            "findings": [],
            "dropped": [],
            "flagged_transaction_value": 0,
            "coverage_complete": False
        }

    if ranked_findings is None:

        ranked_findings = (
            build_ranked_findings()["findings"]
        )

    review = review_findings(ranked_findings)

    active = (
        review["confirmed"]
        + review["needs_evidence"]
    )

    active.sort(
        key=lambda f: (
            -f["score"],
            -f["amount_at_risk_inr"],
            f["id"]
        )
    )

    entry_ids = sorted({
        entry_id
        for finding in active
        for entry_id in finding["entry_ids"]
        if not entry_id.startswith("TB-")
    })

    return {
        "gate_status": gate_status,
        "ledger": ledger["stats"],
        "balance": balance["stats"],
        "findings": active,
        "dropped": review["dropped"],
        "confirmed_count": review["confirmed_count"],
        "needs_evidence_count": (
            review["needs_evidence_count"]
        ),
        "coverage_complete": review["coverage_complete"],
        "review_rounds": review["rounds"],
        "flagged_transaction_count": len(entry_ids),
        "flagged_transaction_value": (
            calculate_exposure(entry_ids)
        ),
        "approval_eligible": (
            gate_status == "PASSED"
            and review["coverage_complete"]
            and review["dropped_count"] == 0
        )
    }


def render_audit_memo(snapshot: dict) -> str:

    lines = [
        "# AuditPilot - Financial Audit Memorandum",
        "",
        "**Document status: DRAFT**",
        "",
        "**Dataset: Synthetic financial records**",
        "",
        f"**Validation status: {snapshot['gate_status']}**",
        "",
        "## 1. Executive Summary",
        "",
    ]

    if snapshot["gate_status"] == "BLOCKED":

        lines.extend([
            "Audit stopped because validation failed.",
            "",
            "No final audit approval is permitted.",
        ])

        return "\n".join(lines) + "\n"

    ledger = snapshot["ledger"]
    balance = snapshot["balance"]
    findings = snapshot["findings"]

    if snapshot["gate_status"] == "DIAGNOSTIC":

        lines.extend([
            "**WARNING: PROVISIONAL DIAGNOSTIC REPORT**",
            "",
            "Financial reconciliation has failed.",
            "Final approval is prohibited.",
            "",
        ])

    lines.extend([
        f"- Ledger transactions: {ledger['row_count']}",
        f"- Ledger value: {format_inr(ledger['total_amount_inr'])}",
        f"- Active findings: {len(findings)}",
        f"- Confirmed observations: {snapshot['confirmed_count']}",
        f"- Needs evidence: {snapshot['needs_evidence_count']}",
        f"- Unique flagged transactions: {snapshot['flagged_transaction_count']}",
        f"- Flagged transaction value: {format_inr(snapshot['flagged_transaction_value'])}",
        f"- Reconciliation difference: {format_inr(balance['difference_inr'])}",
        "",
        "Flagged transaction value is not confirmed financial loss.",
        "",
        "## 2. Financial Reconciliation",
        "",
        f"- Total debit: {format_inr(balance['total_debit'])}",
        f"- Total credit: {format_inr(balance['total_credit'])}",
        f"- Difference: {format_inr(balance['difference_inr'])}",
        "",
        "## 3. Risk Register",
        "",
        "| Finding | Category | Amount (INR) | Score | Risk | Status |",
        "|---|---|---:|---:|---|---|",
    ])

    for finding in findings:

        lines.append(
            f"| {finding['id']} "
            f"| {finding['category']} "
            f"| {finding['amount_at_risk_inr']:,.2f} "
            f"| {finding['score']} "
            f"| {finding['risk_level']} "
            f"| {finding['status']} |"
        )

    lines.extend([
        "",
        "## 4. Detailed Findings and Evidence",
        "",
    ])

    for finding in findings:

        lines.extend([
            f"### {finding['id']} - {finding['title']}",
            "",
            f"- Risk level: {finding['risk_level']}",
            f"- Likelihood: {finding['likelihood']}/5",
            f"- Impact: {finding['impact']}/5",
            f"- Risk score: {finding['score']}/25",
            f"- Flagged value: {format_inr(finding['amount_at_risk_inr'])}",
            f"- Status: {finding['status']}",
            f"- Rationale: {finding['rationale']}",
            f"- Review: {finding['review_reason']}",
            "",
            "**Evidence IDs:**",
            "",
            ", ".join(finding["entry_ids"]),
            "",
        ])

    lines.extend([
        "## 5. Recommended Actions",
        "",
        "- Investigate critical findings first.",
        "- Verify vendor registration documents.",
        "- Review potential duplicate and split payments.",
        "- Enforce segregation of duties.",
        "- Resolve accounting reconciliation differences.",
        "- Obtain outstanding supporting documents.",
        "",
        "## 6. Skeptic Review",
        "",
        f"- Review rounds: {snapshot['review_rounds']}",
        f"- Finding coverage complete: {snapshot['coverage_complete']}",
        f"- Dropped findings: {len(snapshot['dropped'])}",
        "",
        "## 7. Limitations",
        "",
        "- Synthetic financial dataset.",
        "- Risk scores use demonstration thresholds.",
        "- Flagged values are not confirmed losses.",
        "- Suspicious activity does not establish fraud.",
        "- Human review remains mandatory.",
        "- This is not a statutory audit opinion.",
        "",
        "## 8. Human Sign-off",
        "",
        "Reviewer: Pending",
        "",
        "Decision: Pending",
        "",
        f"Approval eligible: {snapshot['approval_eligible']}",
        "",
        "## Appendix A - Dropped Findings",
        "",
    ])

    if not snapshot["dropped"]:

        lines.append("No findings were dropped.")

    else:

        for finding in snapshot["dropped"]:

            lines.append(
                f"- {finding.get('id', 'UNKNOWN')}: "
                f"{finding['review_reason']}"
            )

    return "\n".join(lines) + "\n"


def save_draft(snapshot: dict) -> dict:

    DOCS.mkdir(parents=True, exist_ok=True)

    content = render_audit_memo(snapshot)

    DRAFT_FILE.write_text(
        content,
        encoding="utf-8"
    )

    return {
        "path": str(DRAFT_FILE),
        "status": "DRAFT",
        "sha256": document_hash(content),
        "approval_eligible": snapshot["approval_eligible"]
    }


def approve_memo(
    reviewer: str,
    expected_hash: str
) -> dict:

    if not reviewer.strip():

        raise ValueError("Reviewer name is required.")

    if "\n" in reviewer or "\r" in reviewer:

        raise ValueError("Invalid reviewer name.")

    if not DRAFT_FILE.exists():

        raise ValueError("Draft report not found.")

    snapshot = build_audit_snapshot(
        diagnostic=False
    )

    if not snapshot["approval_eligible"]:

        raise PermissionError(
            "Final approval blocked by audit validation."
        )

    draft = DRAFT_FILE.read_text(
        encoding="utf-8"
    )

    current = render_audit_memo(snapshot)

    if document_hash(draft) != expected_hash:

        raise PermissionError(
            "Draft hash does not match."
        )

    if draft != current:

        raise PermissionError(
            "Draft is outdated. Generate a new report."
        )

    final = draft.replace(
        "**Document status: DRAFT**",
        "**Document status: FINAL MEMORANDUM**",
        1
    ).replace(
        "Reviewer: Pending",
        f"Reviewer: {reviewer.strip()}",
        1
    ).replace(
        "Decision: Pending",
        "Decision: Memorandum approved for release",
        1
    )

    final += (
        "\nOutstanding findings are not waived "
        "by memorandum approval.\n"
        f"\nApproved draft SHA-256: {expected_hash}\n"
    )

    FINAL_FILE.write_text(
        final,
        encoding="utf-8"
    )

    return {
        "status": "APPROVED",
        "reviewer": reviewer.strip(),
        "path": str(FINAL_FILE),
        "sha256": document_hash(final)
    }
