
from google.adk.agents import ParallelAgent

from auditpilot.agents.anomaly import anomaly_agent
from auditpilot.agents.vendor import vendor_agent
from auditpilot.agents.ratio import ratio_agent
from auditpilot.agents.policy import policy_agent


specialists = ParallelAgent(
    name="specialists",

    description=(
        "Runs independent financial audit specialists "
        "in parallel."
    ),

    sub_agents=[
        anomaly_agent,
        vendor_agent,
        ratio_agent,
        policy_agent,
    ]
)
