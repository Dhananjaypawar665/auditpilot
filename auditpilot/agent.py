from google.adk.agents import SequentialAgent

from auditpilot.agents.intake import intake_agent


root_agent = SequentialAgent(
    name="audit_lead",

    description=(
        "AuditPilot multi-agent financial audit "
        "and risk copilot."
    ),

    sub_agents=[
        intake_agent
    ]
)