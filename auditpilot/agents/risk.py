
from google.adk.agents import LlmAgent
from google.adk.tools import ToolContext

from auditpilot.config import get_model

from auditpilot.tools.risk_tools import (
    build_ranked_findings
)


def generate_risk_profile(
    tool_context: ToolContext
) -> dict:
    """Calculate and store the authoritative ranked findings."""

    output = build_ranked_findings()

    tool_context.state["ranked_findings"] = (
        output["findings"]
    )

    tool_context.state["risk_summary"] = {
        key: value
        for key, value in output.items()
        if key != "findings"
    }

    return output


risk_agent = LlmAgent(
    name="risk_agent",

    model=get_model(),

    description=(
        "Ranks financial audit findings according "
        "to likelihood and financial impact."
    ),

    tools=[generate_risk_profile],

    output_key="risk_report",

    instruction="""
You are the AuditPilot Risk Scoring Agent.

You must call generate_risk_profile before
producing any risk report.

Review the specialist reports:

Anomaly findings:
{anomaly_findings?}

Vendor findings:
{vendor_findings?}

Ratio findings:
{ratio_findings?}

Policy findings:
{policy_findings?}

Use the deterministic risk profile as the
authoritative source of financial amounts,
entry IDs, likelihood, impact and risk scores.

OUTPUT:

1. Executive risk summary
2. Critical findings
3. High-risk findings
4. Medium-risk findings
5. Low-risk findings
6. Recommended mitigation actions
7. Limitations

STRICT RULES:

- Never invent entry IDs.
- Never calculate risk scores yourself.
- Never modify tool-generated amounts.
- Never treat overlapping exposures as separate losses.
- Flagged transaction value is not confirmed loss.
- Never disclose bank account numbers.
- Never access ground_truth.csv.
- All findings remain pending human review.
- Diagnostic results cannot receive final approval.
"""
)
