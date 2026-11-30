
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data"


def result(
    test: str,
    flagged_ids: list[str],
    stats: dict[str, Any],
    notes: str
) -> dict[str, Any]:
    """Return a standardized audit test result."""

    return {
        "test": test,
        "flagged_ids": sorted(set(flagged_ids)),
        "stats": stats,
        "notes": notes
    }


def _ledger() -> pd.DataFrame:
    """Read the synthetic financial ledger."""

    df = pd.read_csv(DATA / "ledger.csv")
    df["date"] = pd.to_datetime(df["date"])
    return df


# =====================================
# TOOL 1: Ledger Validation
# =====================================

def load_ledger() -> dict:
    """Validate ledger columns, dates, IDs and amounts."""

    required = {
        "entry_id",
        "date",
        "posted_by",
        "approved_by",
        "account_code",
        "account_name",
        "vendor_id",
        "amount_inr",
        "description"
    }

    df = pd.read_csv(DATA / "ledger.csv")
    missing = sorted(required - set(df.columns))

    if missing:
        return result(
            "load_ledger",
            [],
            {
                "status": "FAILED",
                "missing_columns": missing
            },
            "Required ledger columns are missing."
        )

    dates = pd.to_datetime(
        df["date"], errors="coerce"
    )

    amounts = pd.to_numeric(
        df["amount_inr"], errors="coerce"
    )

    invalid = (
        dates.isna()
        | (dates < pd.Timestamp("2025-04-01"))
        | (dates > pd.Timestamp("2026-03-31"))
        | amounts.isna()
        | ~np.isfinite(amounts)
        | (amounts <= 0)
        | df["entry_id"].duplicated(keep=False)
        | df[list(required)].isna().any(axis=1)
    )

    flagged = df.loc[
        invalid, "entry_id"
    ].astype(str).tolist()

    valid = len(flagged) == 0 and not df.empty

    return result(
        "load_ledger",
        flagged,
        {
            "status": "PASSED" if valid else "FAILED",
            "row_count": int(len(df)),
            "total_amount_inr": round(
                float(amounts.sum()), 2
            ),
            "start_date": str(dates.min()),
            "end_date": str(dates.max())
        },
        "Ledger validation completed."
    )


# =====================================
# TOOL 2: Trial Balance
# =====================================

def check_trial_balance() -> dict:
    """Compare trial balance debits and credits."""

    tb = pd.read_csv(DATA / "trial_balance.csv")
    ledger = _ledger()

    debit = round(float(tb["debit"].sum()), 2)
    credit = round(float(tb["credit"].sum()), 2)

    difference = round(debit - credit, 2)

    ledger_total = round(
        float(ledger["amount_inr"].sum()), 2
    )

    ledger_gap = round(ledger_total - debit, 2)

    balanced = difference == 0 and ledger_gap == 0

    return result(
        "check_trial_balance",
        ["TB-1001"] if difference != 0 else [],
        {
            "total_debit": debit,
            "total_credit": credit,
            "difference_inr": difference,
            "ledger_total_inr": ledger_total,
            "ledger_debit_gap_inr": ledger_gap,
            "status": "PASSED" if balanced else "FAILED"
        },
        "Nonzero differences require reconciliation."
    )


# =====================================
# TOOL 3: Benford's Law
# =====================================

def benford_test() -> dict:
    """Compare leading digits with Benford's distribution."""

    df = _ledger()

    amounts = df.loc[
        df["amount_inr"] > 0, "amount_inr"
    ]

    digits = amounts.map(
        lambda x: int(
            f"{float(x):.12e}"[0]
        )
    )

    actual = digits.value_counts(
        normalize=True
    ).reindex(range(1, 10), fill_value=0)

    expected = np.log10(
        1 + 1 / np.arange(1, 10)
    )

    mad = float(
        np.mean(
            np.abs(actual.to_numpy() - expected)
        )
    )

    distribution = [
        {
            "digit": int(d),
            "observed_pct": round(
                float(actual[d]) * 100, 2
            ),
            "expected_pct": round(
                float(expected[d - 1]) * 100, 2
            )
        }
        for d in range(1, 10)
    ]

    return result(
        "benford_test",
        [],
        {
            "sample_size": int(len(amounts)),
            "mean_absolute_deviation": round(mad, 6),
            "distribution": distribution
        },
        "Digit deviations are screening indicators, "
        "not proof of fraud."
    )


# =====================================
# TOOL 4: Duplicate Payments
# =====================================

def find_duplicates() -> dict:
    """Identify repeated vendor payments."""

    df = _ledger()

    columns = [
        "vendor_id",
        "date",
        "amount_inr",
        "account_code",
        "posted_by",
        "approved_by"
    ]

    flagged = df[
        df.duplicated(
            subset=columns,
            keep="first"
        )
    ]

    return result(
        "find_duplicates",
        flagged["entry_id"].tolist(),
        {
            "count": int(len(flagged)),
            "amount_at_risk_inr": round(
                float(flagged["amount_inr"].sum()),
                2
            )
        },
        "Repeated payments require invoice verification."
    )


# =====================================
# TOOL 5: Split Payments
# =====================================

def find_split_payments() -> dict:
    """Detect groups of payments below approval limits."""

    df = _ledger()

    candidates = df[
        (df["amount_inr"] >= 40000)
        & (df["amount_inr"] < 50000)
    ]

    flagged_ids = []
    groups = []

    for (vendor, date), group in candidates.groupby(
        ["vendor_id", "date"]
    ):

        total = float(group["amount_inr"].sum())

        if len(group) >= 3 and total >= 50000:
            ids = group["entry_id"].tolist()
            flagged_ids.extend(ids)

            groups.append({
                "vendor_id": vendor,
                "date": str(date.date()),
                "entry_ids": ids,
                "total_amount_inr": round(total, 2)
            })

    return result(
        "find_split_payments",
        flagged_ids,
        {
            "group_count": len(groups),
            "entry_count": len(set(flagged_ids)),
            "groups": groups
        },
        "Potential attempts to bypass the INR 50,000 "
        "approval threshold."
    )


# =====================================
# TOOL 6: Sunday Payments
# =====================================

def find_weekend_round() -> dict:
    """Detect Sunday payments in multiples of INR 1,000."""

    df = _ledger()

    paise = (
        df["amount_inr"] * 100
    ).round().astype("int64")

    flagged = df[
        (df["date"].dt.day_of_week == 6)
        & (df["amount_inr"] >= 10000)
        & (paise % 100000 == 0)
    ]

    return result(
        "find_weekend_round",
        flagged["entry_id"].tolist(),
        {
            "count": int(len(flagged)),
            "total_amount_inr": round(
                float(flagged["amount_inr"].sum()), 2
            )
        },
        "Sunday round-amount payments require review."
    )


# =====================================
# TOOL 7: Approval Limits
# =====================================

def check_approval_limits() -> dict:
    """Identify self-approvals and unauthorized approvals."""

    df = _ledger()
    employees = pd.read_csv(DATA / "employees.csv")

    roles = employees.set_index(
        "employee_id"
    )["role"].to_dict()

    approver_roles = df["approved_by"].map(roles)

    self_approved = (
        df["posted_by"] == df["approved_by"]
    )

    unauthorized = (
        (
            (df["amount_inr"] >= 50000)
            & (approver_roles != "Finance Head")
        )
        |
        (
            (df["amount_inr"] < 50000)
            & ~approver_roles.isin(
                ["Manager", "Finance Head"]
            )
        )
    )

    flagged = df[self_approved | unauthorized]

    return result(
        "check_approval_limits",
        flagged["entry_id"].tolist(),
        {
            "self_approval_count": int(
                self_approved.sum()
            ),
            "unauthorized_count": int(
                unauthorized.sum()
            ),
            "self_approved_ids": df.loc[
                self_approved, "entry_id"
            ].tolist(),
            "count": int(len(flagged))
        },
        "Potential violations of clauses 4.1, 4.2 "
        "and 4.3. Finance Heads are allowed to approve "
        "lower-value payments."
    )


# =====================================
# TOOL 8: Vendor Bank Overlap
# =====================================

def vendor_bank_overlap() -> dict:
    """Identify vendors sharing employee bank accounts."""

    df = _ledger()

    vendors = pd.read_csv(DATA / "vendors.csv")
    employees = pd.read_csv(DATA / "employees.csv")

    shared = vendors.merge(
        employees,
        on="bank_account",
        suffixes=("_vendor", "_employee")
    )

    vendor_ids = shared["vendor_id"].unique().tolist()

    flagged = df[
        df["vendor_id"].isin(vendor_ids)
    ]

    return result(
        "vendor_bank_overlap",
        flagged["entry_id"].tolist(),
        {
            "shared_vendor_count": len(vendor_ids),
            "vendor_ids": vendor_ids,
            "transaction_count": int(len(flagged))
        },
        "Shared accounts may indicate conflicts of "
        "interest. Bank account values are withheld."
    )


# =====================================
# TOOL 9: Ghost Vendors
# =====================================

def find_ghost_vendors() -> dict:
    """Identify vendors missing verification details."""

    df = _ledger()
    vendors = pd.read_csv(DATA / "vendors.csv")

    missing = (
        vendors["gstin"].fillna("").str.strip().eq("")
        |
        vendors["pan"].fillna("").str.strip().eq("")
    )

    suspicious = vendors[missing]

    ids = suspicious["vendor_id"].tolist()

    flagged = df[
        df["vendor_id"].isin(ids)
    ]

    return result(
        "find_ghost_vendors",
        flagged["entry_id"].tolist(),
        {
            "vendor_count": len(ids),
            "vendor_ids": ids,
            "transaction_count": int(len(flagged)),
            "total_amount_inr": round(
                float(flagged["amount_inr"].sum()), 2
            )
        },
        "Missing GSTIN or PAN details require "
        "vendor verification."
    )


# =====================================
# TOOL 10: Financial Ratios
# =====================================

def ratio_table() -> dict:
    """Calculate monthly financial performance ratios."""

    df = pd.read_csv(DATA / "financials.csv")

    def safe_divide(a, b):
        return round(float(a / b), 4) if b else None

    ratios = []

    for _, row in df.iterrows():

        ratios.append({
            "month": row["month"],

            "current_ratio": safe_divide(
                row["current_assets"],
                row["current_liabilities"]
            ),

            "profit_margin_pct": safe_divide(
                row["profit"] * 100,
                row["revenue"]
            ),

            "debt_to_asset_ratio": safe_divide(
                row["total_liabilities"],
                row["total_assets"]
            ),

            "expense_ratio_pct": safe_divide(
                row["expenses"] * 100,
                row["revenue"]
            )
        })

    return result(
        "ratio_table",
        [],
        {
            "months_analyzed": len(ratios),
            "ratios": ratios
        },
        "Financial ratios are computed from monthly "
        "synthetic financial statements."
    )
