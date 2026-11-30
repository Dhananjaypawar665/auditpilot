from google.adk.agents import LlmAgent

root_agent = LlmAgent(
    name="audit_lead",
    model="gemini-3.5-flash",
    description="AI-powered financial audit and risk copilot.",
    instruction="""
    You are AuditPilot, a financial audit assistant.

    Identify financial risks and suspicious transactions.
    Provide evidence-based findings.
    Never invent financial data.
    Never guess financial calculations.
    """
)