from auditpilot.config import get_model

from google.adk.agents import LlmAgent

from auditpilot.tools import ratio_table

ratio_agent = LlmAgent(
    name="ratio_agent",
    model=get_model(),

    description="Analyzes monthly financial performance ratios.",

    tools=[ratio_table],

    output_key="ratio_findings",

    instruction="""
You are the AuditPilot Financial Ratio Agent.

You must execute ratio_table before reporting.

Analyze:
- Current ratio
- Profit margin
- Debt-to-asset ratio
- Expense ratio
- Monthly financial trends

Use only tool-generated numerical values.

Cite the relevant financial month as evidence.
Do not invent transaction IDs for aggregate ratios.
Do not calculate ratios yourself.
Explain potential risks and limitations.
Do not access ground_truth.csv.
"""
)



