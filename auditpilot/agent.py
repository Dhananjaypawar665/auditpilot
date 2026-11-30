
from google.adk.agents import SequentialAgent

from auditpilot.agents.intake import intake_agent
from auditpilot.agents.specialists import specialists
from auditpilot.agents.gate import ValidationGate
from auditpilot.agents.risk import risk_agent
from auditpilot.agents.skeptic import skeptic_agent
from auditpilot.agents.report import report_agent


validation_gate = ValidationGate(
    name="validation_gate",

    description=(
        "Controls whether financial analysis can proceed."
    ),

    sub_agents=[
        specialists,
        risk_agent,
        skeptic_agent,
        report_agent
    ]
)


root_agent = SequentialAgent(
    name="audit_lead",

    description=(
        "AuditPilot multi-agent financial audit copilot."
    ),

    sub_agents=[
        intake_agent,
        validation_gate
    ]
)
