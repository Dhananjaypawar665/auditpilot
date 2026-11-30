
from copy import deepcopy

import pytest

from auditpilot.tools.risk_tools import (
    build_ranked_findings
)

from auditpilot.tools.review_tools import (
    verify_finding,
    review_findings
)


@pytest.fixture(scope="module")
def reference():

    return build_ranked_findings()["findings"]


def test_valid_finding(reference):

    finding = next(
        f for f in reference
        if f["category"] == "self_approval"
    )

    result = verify_finding(finding, reference)

    assert result["status"] == "confirmed"


def test_fabricated_entry(reference):

    finding = deepcopy(reference[0])

    finding["entry_ids"] = ["FAKE-999"]

    result = verify_finding(finding, reference)

    assert result["status"] == "dropped"


def test_fake_finding_id(reference):

    finding = deepcopy(reference[0])

    finding["id"] = "FIND-999"

    result = verify_finding(finding, reference)

    assert result["status"] == "dropped"


def test_modified_amount(reference):

    finding = deepcopy(reference[0])

    finding["amount_at_risk_inr"] += 1000000

    result = verify_finding(finding, reference)

    assert result["status"] == "dropped"


def test_modified_score(reference):

    finding = deepcopy(reference[0])

    finding["score"] = 1

    result = verify_finding(finding, reference)

    assert result["status"] == "dropped"


def test_modified_evidence(reference):

    finding = deepcopy(reference[0])

    finding["evidence"] = {
        "fabricated": True
    }

    result = verify_finding(finding, reference)

    assert result["status"] == "dropped"


def test_needs_evidence(reference):

    finding = next(
        f for f in reference
        if f["category"] == "split_payment"
    )

    result = verify_finding(finding, reference)

    assert result["status"] == "needs_evidence"


def test_review_loop(reference):

    result = review_findings(reference)

    assert 1 <= result["rounds"] <= 3


def test_review_counts(reference):

    result = review_findings(reference)

    assert result["total_findings"] == 12
    assert result["confirmed_count"] == 2
    assert result["needs_evidence_count"] == 10
    assert result["dropped_count"] == 0


def test_human_review_required(reference):

    result = review_findings(reference)

    assert result["human_review_required"] is True


def test_original_not_modified(reference):

    original = deepcopy(reference)

    review_findings(reference)

    assert reference == original


def test_dropped_appendix(reference):

    finding = deepcopy(reference[0])

    finding["entry_ids"] = ["FAKE-999"]

    result = review_findings([finding])

    assert result["dropped_count"] == 1
    assert len(result["dropped"]) == 1


def test_complete_coverage(reference):

    result = review_findings(reference)

    assert result["coverage_complete"] is True


def test_missing_finding(reference):

    result = review_findings(reference[:-1])

    assert result["coverage_complete"] is False


def test_duplicate_finding(reference):

    result = review_findings(
        reference + [reference[0]]
    )

    assert result["coverage_complete"] is False
