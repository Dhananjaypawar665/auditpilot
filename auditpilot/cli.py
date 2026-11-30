
import argparse
import json

from auditpilot.security import (
    log_event,
    new_run_id
)

from auditpilot.tools.report_tools import (
    build_audit_snapshot,
    save_draft,
    approve_memo
)


def main():

    parser = argparse.ArgumentParser(
        description="AuditPilot Offline Audit CLI"
    )

    commands = parser.add_subparsers(
        dest="command",
        required=True
    )

    run = commands.add_parser("run")

    run.add_argument(
        "--diagnostic",
        action="store_true"
    )

    approve = commands.add_parser("approve")

    approve.add_argument(
        "--reviewer",
        required=True
    )

    approve.add_argument(
        "--hash",
        required=True
    )

    approve.add_argument(
        "--confirm",
        action="store_true",
        required=True
    )

    args = parser.parse_args()

    run_id = new_run_id()

    try:

        if args.command == "run":

            log_event(
                "audit_started",
                run_id
            )

            snapshot = build_audit_snapshot(
                diagnostic=args.diagnostic
            )

            output = save_draft(snapshot)

            output["gate_status"] = (
                snapshot["gate_status"]
            )

            log_event(
                "audit_blocked"
                if snapshot["gate_status"] == "BLOCKED"
                else "audit_completed",
                run_id,
                finding_count=len(
                    snapshot["findings"]
                ),
                transaction_count=snapshot.get(
                    "flagged_transaction_count", 0
                )
            )

        else:

            output = approve_memo(
                reviewer=args.reviewer,
                expected_hash=args.hash
            )

            log_event(
                "approval_completed",
                run_id
            )

        output["run_id"] = run_id

        print(json.dumps(output, indent=2))

    except (ValueError, PermissionError) as exc:

        log_event(
            "approval_blocked"
            if args.command == "approve"
            else "audit_blocked",
            run_id
        )

        parser.exit(
            1,
            f"ERROR: {exc}\n"
        )


if __name__ == "__main__":

    main()

