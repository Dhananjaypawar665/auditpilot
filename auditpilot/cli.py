
import argparse
import json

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

    run = commands.add_parser(
        "run",
        help="Generate an audit draft"
    )

    run.add_argument(
        "--diagnostic",
        action="store_true",
        help="Allow provisional diagnostic analysis"
    )

    approve = commands.add_parser(
        "approve",
        help="Approve an eligible audit memorandum"
    )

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

    try:

        if args.command == "run":

            snapshot = build_audit_snapshot(
                diagnostic=args.diagnostic
            )

            output = save_draft(snapshot)

            output["gate_status"] = (
                snapshot["gate_status"]
            )

        else:

            output = approve_memo(
                reviewer=args.reviewer,
                expected_hash=args.hash
            )

        print(
            json.dumps(output, indent=2)
        )

    except (ValueError, PermissionError) as exc:

        parser.exit(
            1,
            f"ERROR: {exc}\n"
        )


if __name__ == "__main__":

    main()
