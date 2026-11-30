
import pytest

from auditpilot.tools import report_tools as rt


@pytest.fixture(scope="module")
def snapshot():

    return rt.build_audit_snapshot(
        diagnostic=True
    )


@pytest.fixture(scope="module")
def memo(snapshot):

    return rt.render_audit_memo(snapshot)


def test_strict_validation_blocks():

    result = rt.build_audit_snapshot()

    assert result["gate_status"] == "BLOCKED"


def test_diagnostic_mode(snapshot):

    assert snapshot["gate_status"] == "DIAGNOSTIC"


def test_diagnostic_approval_blocked(snapshot):

    assert snapshot["approval_eligible"] is False


def test_finding_count(snapshot):

    assert len(snapshot["findings"]) == 12


def test_flagged_transactions(snapshot):

    assert snapshot["flagged_transaction_count"] == 305


def test_flagged_value(snapshot):

    assert snapshot[
        "flagged_transaction_value"
    ] == pytest.approx(7309277.92)


def test_reconciliation_difference(snapshot):

    assert snapshot["balance"][
        "difference_inr"
    ] == 25000


def test_draft_status(memo):

    assert "**Document status: DRAFT**" in memo


def test_diagnostic_warning(memo):

    assert "PROVISIONAL DIAGNOSTIC REPORT" in memo


def test_report_sections(memo):

    required = [
        "Executive Summary",
        "Financial Reconciliation",
        "Risk Register",
        "Detailed Findings and Evidence",
        "Recommended Actions",
        "Skeptic Review",
        "Limitations",
        "Human Sign-off",
        "Dropped Findings"
    ]

    for section in required:

        assert section in memo


def test_evidence_ids(snapshot, memo):

    for finding in snapshot["findings"]:

        for entry_id in finding["entry_ids"]:

            assert entry_id in memo


def test_document_hash(memo):

    assert len(rt.document_hash(memo)) == 64

    assert rt.document_hash(memo) != (
        rt.document_hash(memo + "modified")
    )


def test_save_draft(
    snapshot,
    tmp_path,
    monkeypatch
):

    target = tmp_path / "audit_memo.md"

    monkeypatch.setattr(
        rt, "DOCS", tmp_path
    )

    monkeypatch.setattr(
        rt, "DRAFT_FILE", target
    )

    output = rt.save_draft(snapshot)

    assert target.exists()
    assert output["status"] == "DRAFT"


def test_blocked_approval(
    snapshot,
    tmp_path,
    monkeypatch
):

    draft = tmp_path / "audit_memo.md"
    final = tmp_path / "audit_memo_final.md"

    monkeypatch.setattr(rt, "DOCS", tmp_path)
    monkeypatch.setattr(rt, "DRAFT_FILE", draft)
    monkeypatch.setattr(rt, "FINAL_FILE", final)

    output = rt.save_draft(snapshot)

    with pytest.raises(PermissionError):

        rt.approve_memo(
            "Test Auditor",
            output["sha256"]
        )

    assert not final.exists()


def test_successful_approval_mocked(
    snapshot,
    tmp_path,
    monkeypatch
):

    eligible = dict(snapshot)

    eligible["gate_status"] = "PASSED"
    eligible["approval_eligible"] = True

    draft = tmp_path / "audit_memo.md"
    final = tmp_path / "audit_memo_final.md"

    monkeypatch.setattr(rt, "DOCS", tmp_path)
    monkeypatch.setattr(rt, "DRAFT_FILE", draft)
    monkeypatch.setattr(rt, "FINAL_FILE", final)

    monkeypatch.setattr(
        rt,
        "build_audit_snapshot",
        lambda diagnostic=False: eligible
    )

    output = rt.save_draft(eligible)

    result = rt.approve_memo(
        "Test Auditor",
        output["sha256"]
    )

    assert result["status"] == "APPROVED"
    assert final.exists()

    assert "FINAL MEMORANDUM" in (
        final.read_text(encoding="utf-8")
    )


def test_tampered_draft_rejected(
    snapshot,
    tmp_path,
    monkeypatch
):

    eligible = dict(snapshot)

    eligible["gate_status"] = "PASSED"
    eligible["approval_eligible"] = True

    draft = tmp_path / "audit_memo.md"
    final = tmp_path / "audit_memo_final.md"

    monkeypatch.setattr(rt, "DOCS", tmp_path)
    monkeypatch.setattr(rt, "DRAFT_FILE", draft)
    monkeypatch.setattr(rt, "FINAL_FILE", final)

    monkeypatch.setattr(
        rt,
        "build_audit_snapshot",
        lambda diagnostic=False: eligible
    )

    output = rt.save_draft(eligible)

    draft.write_text(
        "Tampered report",
        encoding="utf-8"
    )

    with pytest.raises(PermissionError):

        rt.approve_memo(
            "Test Auditor",
            output["sha256"]
        )

    assert not final.exists()
