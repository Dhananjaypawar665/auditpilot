from auditpilot.config import get_model

from google.adk.agents import LlmAgent

from auditpilot.tools import (
    vendor_bank_overlap,
    find_ghost_vendors,
)

vendor_agent = LlmAgent(
    name="vendor_agent",
    model=get_model(),

    description="Investigates vendor verification and bank conflicts.",

    tools=[
        vendor_bank_overlap,
        find_ghost_vendors,
    ],

    output_key="vendor_findings",

    instruction="""
You are the AuditPilot Vendor Risk Agent.

MANDATORY:
1. Execute vendor_bank_overlap.
2. Execute find_ghost_vendors.

Report:
- Vendors sharing employee bank accounts.
- Vendors missing verification information.
- Associated transaction IDs.
- Financial exposure returned by tools.
- Recommended verification actions.

Preserve all flagged entry IDs.
Never reveal raw bank account numbers.
Never invent evidence.
Missing documents do not prove a vendor is fake.
Never calculate financial amounts yourself.
Do not access ground_truth.csv.
"""
)



