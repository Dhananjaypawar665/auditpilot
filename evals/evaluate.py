
import json
from pathlib import Path

import pandas as pd

from evals.metrics import calculate_metrics

from auditpilot.security import (
    log_event,
    new_run_id
)

from auditpilot.tools.audit_tools import (
    find_duplicates,
    find_split_payments,
    find_ghost_vendors,
    vendor_bank_overlap,
    check_approval_limits,
    find_weekend_round,
    check_trial_balance
)


ROOT = Path(__file__).resolve().parents[1]

TRUTH_FILE = ROOT / "data" / "ground_truth.csv"

OUTPUT_FILE = ROOT / "evals" / "evaluation_results.json"


DETECTORS = {
    "duplicate_payment": find_duplicates,
    "split_payment": find_split_payments,
    "ghost_vendor": find_ghost_vendors,
    "shared_bank_account": vendor_bank_overlap,
    "self_approval": check_approval_limits,
    "weekend_round": find_weekend_round,
    "trial_balance_gap": check_trial_balance
}


ALIASES = {
    "duplicate": "duplicate_payment",
    "split_payments": "split_payment",
    "shared_bank": "shared_bank_account",
    "bank_overlap": "shared_bank_account",
    "vendor_bank_overlap": "shared_bank_account",
    "self_approved": "self_approval",
    "weekend_round_payment": "weekend_round",
    "sunday_round_payment": "weekend_round",
    "trial_balance": "trial_balance_gap",
    "trial_balance_mismatch": "trial_balance_gap",
    "tb_mismatch": "trial_balance_gap"
}


def evaluate_once():

    truth = pd.read_csv(TRUTH_FILE)

    truth["category"] = (
        truth["anomaly_type"]
        .astype(str)
        .replace(ALIASES)
    )

    results = {}

    excluded = {}

    for category in sorted(truth["category"].unique()):

        actual_ids = truth.loc[
            truth["category"] == category,
            "entry_id"
        ].astype(str).tolist()

        if category not in DETECTORS:

            excluded[category] = {
                "label_count": len(actual_ids),
                "reason": "No mapped financial detector"
            }

            continue

        output = DETECTORS[category]()

        if category == "self_approval":

            predicted_ids = (
                output["stats"]["self_approved_ids"]
            )

        else:

            predicted_ids = output["flagged_ids"]

        metrics = calculate_metrics(
            predicted_ids,
            actual_ids
        )

        metrics["label_count"] = len(
            set(actual_ids)
        )

        metrics["predicted_count"] = len(
            set(predicted_ids)
        )

        if category in {
            "ghost_vendor",
            "shared_bank_account"
        }:

            metrics["label_limitation"] = (
                "Ground truth labels only selected transactions. "
                "Additional flagged transactions may be valid."
            )

        results[category] = metrics

    return {
        "ground_truth_rows": len(truth),
        "categories_evaluated": len(results),
        "results": results,
        "excluded_categories": excluded
    }


def main():

    runs = [
        evaluate_once()
        for _ in range(3)
    ]

    consistent = (
        runs[0] == runs[1] == runs[2]
    )

    output = {
        "evaluation_runs": 3,
        "consistent_results": consistent,
        "evaluation": runs[0],
        "limitations": [
            "Evaluation uses synthetic data.",
            "Precision depends on ground truth completeness.",
            "Prompt injection is evaluated separately.",
            "Live LLM behavior is not evaluated here."
        ]
    }

    OUTPUT_FILE.write_text(
        json.dumps(output, indent=2),
        encoding="utf-8"
    )

    print(json.dumps(output, indent=2))

    log_event(
        "evaluation_completed",
        new_run_id()
    )


if __name__ == "__main__":

    main()

