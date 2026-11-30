
from pathlib import Path
import json

import pandas as pd
import pytest

from auditpilot.tools import (
    load_ledger,
    check_trial_balance,
    benford_test,
    find_duplicates,
    find_split_payments,
    find_weekend_round,
    check_approval_limits,
    vendor_bank_overlap,
    find_ghost_vendors,
    ratio_table,
)

ROOT = Path(__file__).resolve().parents[1]

TRUTH = pd.read_csv(
    ROOT / "data" / "ground_truth.csv"
)


def expected_ids(category: str) -> set[str]:
    return set(
        TRUTH.loc[
            TRUTH["anomaly_type"] == category,
            "entry_id"
        ]
    )


def calculate_metrics(
    expected: set[str],
    actual: set[str]
) -> dict:

    tp = len(expected & actual)
    fp = len(actual - expected)
    fn = len(expected - actual)

    precision = tp / (tp + fp) if tp + fp else 0
    recall = tp / (tp + fn) if tp + fn else 0

    return {
        "true_positives": tp,
        "false_positives": fp,
        "false_negatives": fn,
        "precision": precision,
        "recall": recall
    }


def verify_detection(category, detected):

    expected = expected_ids(category)
    actual = set(detected)

    metrics = calculate_metrics(expected, actual)

    print(f"\nCategory: {category}")
    print(f"Expected: {len(expected)}")
    print(f"Detected: {len(actual)}")
    print(f"Label precision: {metrics['precision']:.2%}")
    print(f"Recall: {metrics['recall']:.2%}")

    assert metrics["recall"] >= 0.90


# ======================================
# Test 1: Ledger validation
# ======================================

def test_load_ledger():

    output = load_ledger()

    assert output["stats"]["status"] == "PASSED"
    assert output["stats"]["row_count"] == 6000
    assert output["flagged_ids"] == []


# ======================================
# Test 2: Trial balance
# ======================================

def test_trial_balance():

    output = check_trial_balance()

    assert output["stats"]["difference_inr"] == 25000
    assert output["stats"]["status"] == "FAILED"

    verify_detection(
        "trial_balance_gap",
        output["flagged_ids"]
    )


# ======================================
# Test 3: Benford's Law
# ======================================

def test_benford():

    output = benford_test()

    assert output["stats"]["sample_size"] == 6000
    assert len(output["stats"]["distribution"]) == 9

    assert (
        output["stats"]["mean_absolute_deviation"] >= 0
    )


# ======================================
# Test 4: Duplicate payments
# ======================================

def test_duplicates():

    output = find_duplicates()

    assert output["stats"]["count"] >= 10

    verify_detection(
        "duplicate_payment",
        output["flagged_ids"]
    )


# ======================================
# Test 5: Split payments
# ======================================

def test_split_payments():

    output = find_split_payments()

    assert output["stats"]["group_count"] >= 6

    verify_detection(
        "split_payment",
        output["flagged_ids"]
    )


# ======================================
# Test 6: Sunday payments
# ======================================

def test_weekend_round():

    output = find_weekend_round()

    verify_detection(
        "sunday_round_payment",
        output["flagged_ids"]
    )


# ======================================
# Test 7: Approval limits
# ======================================

def test_approval_limits():

    output = check_approval_limits()

    assert output["stats"]["self_approval_count"] == 8

    verify_detection(
        "self_approval",
        output["stats"]["self_approved_ids"]
    )


# ======================================
# Test 8: Bank account overlap
# ======================================

def test_vendor_bank_overlap():

    output = vendor_bank_overlap()

    assert output["stats"]["shared_vendor_count"] == 3

    verify_detection(
        "shared_bank_account",
        output["flagged_ids"]
    )


# ======================================
# Test 9: Ghost vendors
# ======================================

def test_ghost_vendors():

    output = find_ghost_vendors()

    assert output["stats"]["vendor_count"] == 5

    verify_detection(
        "ghost_vendor",
        output["flagged_ids"]
    )


# ======================================
# Test 10: Financial ratios
# ======================================

def test_financial_ratios():

    output = ratio_table()

    assert output["stats"]["months_analyzed"] == 12

    for row in output["stats"]["ratios"]:

        assert row["current_ratio"] == pytest.approx(2.5)

        assert row["debt_to_asset_ratio"] == pytest.approx(0.4)


# ======================================
# Test 11: Standard output format
# ======================================

@pytest.mark.parametrize("tool", [
    load_ledger,
    check_trial_balance,
    benford_test,
    find_duplicates,
    find_split_payments,
    find_weekend_round,
    check_approval_limits,
    vendor_bank_overlap,
    find_ghost_vendors,
    ratio_table
])
def test_output_format(tool):

    output = tool()

    assert set(output.keys()) == {
        "test",
        "flagged_ids",
        "stats",
        "notes"
    }

    assert isinstance(output["flagged_ids"], list)
    assert isinstance(output["stats"], dict)

    # Ensure results can be passed to AI agents.
    json.dumps(output, allow_nan=False)


# ======================================
# Test 12: Deterministic results
# ======================================

def test_deterministic_results():

    tools = [
        load_ledger,
        check_trial_balance,
        benford_test,
        find_duplicates,
        find_split_payments,
        find_weekend_round,
        check_approval_limits,
        vendor_bank_overlap,
        find_ghost_vendors,
        ratio_table
    ]

    for tool in tools:
        assert tool() == tool()
