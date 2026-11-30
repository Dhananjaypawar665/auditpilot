
from auditpilot.agents.gate import decide_gate


def test_missing_validation():
    assert decide_gate({}) == "BLOCKED"


def test_invalid_ledger():
    state = {
        "ledger_validation": {
            "stats": {"status": "FAILED"}
        }
    }

    assert decide_gate(state, True) == "BLOCKED"


def test_balanced_financial_data():
    state = {
        "intake_status": "PASSED",
        "ledger_validation": {
            "stats": {"status": "PASSED"}
        },
        "trial_balance_validation": {
            "stats": {
                "status": "PASSED",
                "difference_inr": 0,
                "ledger_debit_gap_inr": 0
            }
        }
    }

    assert decide_gate(state) == "PASSED"


def discrepancy_state():
    return {
        "intake_status": "FAILED",
        "ledger_validation": {
            "stats": {"status": "PASSED"}
        },
        "trial_balance_validation": {
            "stats": {
                "status": "FAILED",
                "difference_inr": 25000,
                "ledger_debit_gap_inr": 0
            }
        }
    }


def test_strict_mode():
    assert decide_gate(
        discrepancy_state()
    ) == "BLOCKED"


def test_diagnostic_mode():
    assert decide_gate(
        discrepancy_state(), True
    ) == "DIAGNOSTIC"


def test_ledger_debit_mismatch():
    state = discrepancy_state()

    state["trial_balance_validation"]["stats"][
        "ledger_debit_gap_inr"
    ] = 10000

    assert decide_gate(state, True) == "BLOCKED"
