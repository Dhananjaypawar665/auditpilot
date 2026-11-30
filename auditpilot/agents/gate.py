
import os
from typing import AsyncGenerator

from google.adk.agents import BaseAgent
from google.adk.agents.invocation_context import InvocationContext
from google.adk.events import Event, EventActions
from google.genai import types


def decide_gate(
    state: dict,
    diagnostic: bool = False
) -> str:

    ledger = state.get(
        "ledger_validation", {}
    ).get("stats", {})

    balance = state.get(
        "trial_balance_validation", {}
    ).get("stats", {})

    if ledger.get("status") != "PASSED":
        return "BLOCKED"

    if (
        balance.get("status") == "PASSED"
        and state.get("intake_status") == "PASSED"
    ):
        return "PASSED"

    if (
        diagnostic
        and balance.get("status") == "FAILED"
        and balance.get("ledger_debit_gap_inr") == 0
        and isinstance(
            balance.get("difference_inr"), (int, float)
        )
        and balance["difference_inr"] != 0
        and state.get("intake_status") == "FAILED"
    ):
        return "DIAGNOSTIC"

    return "BLOCKED"


class ValidationGate(BaseAgent):

    async def _run_async_impl(
        self,
        ctx: InvocationContext
    ) -> AsyncGenerator[Event, None]:

        state = ctx.session.state

        diagnostic = (
            os.getenv(
                "AUDITPILOT_DIAGNOSTIC", "0"
            ) == "1"
        )

        status = decide_gate(state, diagnostic)

        messages = {
            "BLOCKED": (
                "Audit stopped: financial validation failed."
            ),
            "PASSED": (
                "Validation passed. Running specialist agents."
            ),
            "DIAGNOSTIC": (
                "Diagnostic mode: reconciliation failed. "
                "Specialist analysis is provisional. "
                "Final audit approval is prohibited."
            )
        }

        yield Event(
            author=self.name,

            content=types.Content(
                role="model",
                parts=[
                    types.Part(text=messages[status])
                ]
            ),

            actions=EventActions(
                state_delta={
                    "gate_status": status,
                    "finalization_allowed": status == "PASSED",
                    "anomaly_findings": "",
                    "vendor_findings": "",
                    "ratio_findings": "",
		    "policy_findings": "",
		    "ranked_findings": [],
    		    "risk_summary": {},
		    "risk_report": "",
		    "reviewed_findings": [],
     	 	    "dropped_findings": [],
		    "review_summary": {},
   	 	    "review_history": [],
		    "review_status": "PENDING",
		    "human_review_required": True,
		    "report_status": "PENDING",
		    "report_path": "",
		    "report_hash": "",
		    "approval_eligible": False,
                }
            )
        )

        if status == "BLOCKED":
            return

        for agent in self.sub_agents:
            async for event in agent.run_async(ctx):
                yield event


