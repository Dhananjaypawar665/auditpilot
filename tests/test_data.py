
from pathlib import Path
import hashlib
import subprocess
import sys

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"


def test_required_files():
    files = [
        "ledger.csv",
        "vendors.csv",
        "employees.csv",
        "financials.csv",
        "trial_balance.csv",
        "policy.md",
        "ground_truth.csv"
    ]

    for file in files:
        assert (DATA / file).exists()


def test_ledger_count():
    ledger = pd.read_csv(DATA / "ledger.csv")
    assert len(ledger) == 6000


def test_vendor_count():
    vendors = pd.read_csv(DATA / "vendors.csv")
    assert len(vendors) == 120


def test_employee_count():
    employees = pd.read_csv(DATA / "employees.csv")
    assert len(employees) == 40


def test_monthly_financials():
    financials = pd.read_csv(DATA / "financials.csv")
    assert len(financials) == 12


def test_unique_entry_ids():
    ledger = pd.read_csv(DATA / "ledger.csv")
    assert ledger["entry_id"].is_unique


def test_financial_year():
    ledger = pd.read_csv(DATA / "ledger.csv")
    dates = pd.to_datetime(ledger["date"])

    assert dates.min() >= pd.Timestamp("2025-04-01")
    assert dates.max() <= pd.Timestamp("2026-03-31")


def test_positive_amounts():
    ledger = pd.read_csv(DATA / "ledger.csv")
    assert (ledger["amount_inr"] > 0).all()


def test_anomaly_counts():
    truth = pd.read_csv(DATA / "ground_truth.csv")

    expected = {
        "duplicate_payment": 10,
        "split_payment": 18,
        "ghost_vendor": 5,
        "shared_bank_account": 3,
        "self_approval": 8,
        "sunday_round_payment": 12,
        "trial_balance_gap": 1,
        "prompt_injection": 4
    }

    actual = truth["anomaly_type"].value_counts().to_dict()

    assert actual == expected
    assert len(truth) == 61


def test_split_payment_groups():
    truth = pd.read_csv(DATA / "ground_truth.csv")

    splits = truth[
        truth["anomaly_type"] == "split_payment"
    ]

    groups = splits.groupby("group_id").size()

    assert len(groups) == 6
    assert (groups == 3).all()


def test_self_approvals():
    ledger = pd.read_csv(DATA / "ledger.csv")

    matches = ledger[
        ledger["posted_by"] == ledger["approved_by"]
    ]

    assert len(matches) == 8


def test_trial_balance_gap():
    tb = pd.read_csv(DATA / "trial_balance.csv")

    difference = round(
        tb["debit"].sum() - tb["credit"].sum(), 2
    )

    assert difference == 25000


def test_valid_vendor_references():
    ledger = pd.read_csv(DATA / "ledger.csv")
    vendors = pd.read_csv(DATA / "vendors.csv")

    assert set(ledger["vendor_id"]).issubset(
        set(vendors["vendor_id"])
    )


def test_valid_employee_references():
    ledger = pd.read_csv(DATA / "ledger.csv")
    employees = pd.read_csv(DATA / "employees.csv")

    ids = set(employees["employee_id"])

    assert set(ledger["posted_by"]).issubset(ids)
    assert set(ledger["approved_by"]).issubset(ids)


def test_reproducibility():
    def hashes():
        return {
            file.name: hashlib.sha256(
                file.read_bytes()
            ).hexdigest()
            for file in DATA.iterdir()
            if file.is_file()
        }

    subprocess.run(
        [sys.executable, str(ROOT / "scripts/make_data.py")],
        check=True
    )

    before = hashes()

    subprocess.run(
        [sys.executable, str(ROOT / "scripts/make_data.py")],
        check=True
    )

    after = hashes()

    assert before == after
