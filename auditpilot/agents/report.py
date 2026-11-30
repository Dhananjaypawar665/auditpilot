
from typing import AsyncGenerator

from google.adk.agents import BaseAgent

from google.adk.agents.invocation_context import (
    InvocationContext
)

from google.adk.events import (
    Event,
    EventActions
)

from google.genai import types

from auditpilot.tools.report_tools import (
    build_audit_snapshot,
    save_draft
)


class ReportAgent(BaseAgent):

    async def _run_async_impl(
        self,
        ctx: InvocationContext
    ) -> AsyncGenerator[Event, None]:

        state = ctx.session.state

        if state.get("review_status") != "COMPLETED":

            yield Event(
                author=self.name,
                content=types.Content(
                    role="model",
                    parts=[
                        types.Part(
                            text="Report blocked: review incomplete."
                        )
                    ]
                ),
                actions=EventActions(
                    state_delta={
                        "report_status": "BLOCKED",
                        "finalization_allowed": False
                    }
                )
            )

            return

        snapshot = build_audit_snapshot(
            diagnostic=(
                state.get("gate_status") == "DIAGNOSTIC"
            ),
            ranked_findings=state.get(
                "ranked_findings", []
            )
        )

        output = save_draft(snapshot)

        message = (
            "Draft audit memorandum generated.\n"
            f"Path: {output['path']}\n"
            f"SHA-256: {output['sha256']}\n"
            "Human sign-off is required.\n"
            f"Approval eligible: {output['approval_eligible']}"
        )

        yield Event(
            author=self.name,
            content=types.Content(
                role="model",
                parts=[
                    types.Part(text=message)
                ]
            ),
            actions=EventActions(
                state_delta={
                    "report_status": "DRAFT",
                    "report_path": output["path"],
                    "report_hash": output["sha256"],
                    "approval_eligible": (
                        output["approval_eligible"]
                    ),
                    "human_review_required": True,
                    "finalization_allowed": False
                }
            )
        )


report_agent = ReportAgent(
    name="report_agent",
    description=(
        "Generates evidence-based audit memoranda "
        "for human review."
    )
)
