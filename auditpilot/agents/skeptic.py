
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

from auditpilot.tools.review_tools import (
    review_findings
)


class SkepticAgent(BaseAgent):

    async def _run_async_impl(
        self,
        ctx: InvocationContext
    ) -> AsyncGenerator[Event, None]:

        findings = ctx.session.state.get(
            "ranked_findings", []
        )

        if not findings:

            yield Event(
                author=self.name,
                content=types.Content(
                    role="model",
                    parts=[
                        types.Part(
                            text="Review blocked: ranked findings unavailable."
                        )
                    ]
                ),
                actions=EventActions(
                    state_delta={
                        "review_status": "BLOCKED",
                        "reviewed_findings": [],
                        "dropped_findings": [],
                        "finalization_allowed": False
                    }
                )
            )

            return

        result = review_findings(findings)

        active_findings = (
            result["confirmed"]
            + result["needs_evidence"]
        )

        summary = {
            "rounds": result["rounds"],
            "confirmed": result["confirmed_count"],
            "needs_evidence": result["needs_evidence_count"],
            "dropped": result["dropped_count"],
            "coverage_complete": result["coverage_complete"]
        }

        message = (
            "Skeptic review completed.\n"
            f"Review rounds: {result['rounds']}\n"
            f"Confirmed: {result['confirmed_count']}\n"
            f"Needs evidence: {result['needs_evidence_count']}\n"
            f"Dropped: {result['dropped_count']}\n"
            "Human review remains mandatory."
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
                    "review_status": (
                        "COMPLETED"
                        if result["coverage_complete"]
                        else "INCOMPLETE"
                    ),
                    "reviewed_findings": active_findings,
                    "dropped_findings": result["dropped"],
                    "review_summary": summary,
                    "review_history": result["history"],
                    "human_review_required": True,
                    "finalization_allowed": False
                }
            )
        )


skeptic_agent = SkepticAgent(
    name="skeptic_agent",

    description=(
        "Independently verifies audit findings and "
        "rejects unsupported evidence."
    )
)
