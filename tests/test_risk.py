
import pytest

from auditpilot.schemas import Finding

from auditpilot.tools.risk_tools import (
    calculate_exposure,
    calculate_impact,
    calculate_score,
    risk_level,
    build_ranked_findings,
)


def test_risk_score():
    assert calculate_score(5, 5) == 25


def test_invalid_likelihood():
    with pytest.raises(ValueError):
        calculate_score(6, 3)


def test_invalid_impact():
    with pytest.raises(ValueError):
        calculate_score(3, 0)


@pytest.mark.parametrize(
    "amount, expected",
    [
        (1000, 1),
        (25000, 2),
        (100000, 3),
        (500000, 4),
        (1000000, 5)
    ]
)
def test_impact(amount, expected):

    assert calculate_impact(amount) == expected


def test_fraud_indicator():
    assert calculate_impact(1000, True) == 5


@pytest.mark.parametrize(
    "score, expected",
    [
        (25, "CRITICAL"),
        (15, "HIGH"),
        (9, "MEDIUM"),
        (4, "LOW")
    ]
)
def test_risk_levels(score, expected):

    assert risk_level(score) == expected


def test_ranked_findings():

    output = build_ranked_findings()

    assert output["finding_count"] == 12


def test_sorted_findings():

    findings = build_ranked_findings()["findings"]

    scores = [
        finding["score"]
        for finding in findings
    ]

    assert scores == sorted(
        scores, reverse=True
    )


def test_finding_schema():

    findings = build_ranked_findings()["findings"]

    for finding in findings:

        validated = Finding.model_validate(
            finding
        )

        assert validated.entry_ids
        assert validated.status == "pending"


def test_all_scores_valid():

    findings = build_ranked_findings()["findings"]

    for finding in findings:

        assert finding["score"] == (
            finding["likelihood"]
            * finding["impact"]
        )


def test_trial_balance_exposure():

    findings = build_ranked_findings()["findings"]

    balance = next(
        f for f in findings
        if f["category"] == "trial_balance_gap"
    )

    assert balance["amount_at_risk_inr"] == 25000


def test_bank_overlap_critical():

    findings = build_ranked_findings()["findings"]

    overlap = next(
        f for f in findings
        if f["category"] == "shared_bank_account"
    )

    assert overlap["score"] == 25

    assert overlap["risk_level"] == "CRITICAL"


def test_unknown_entry():

    with pytest.raises(ValueError):

        calculate_exposure(["FAKE-999"])


def test_duplicate_exposure_prevention():

    single = calculate_exposure(
        ["TXN000001"]
    )

    repeated = calculate_exposure(
        ["TXN000001", "TXN000001"]
    )

    assert single == repeated


def test_deterministic_risk_results():

    assert (
        build_ranked_findings()
        == build_ranked_findings()
    )
