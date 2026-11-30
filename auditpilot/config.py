
import os

from google.adk.models.google_llm import Gemini
from google.genai import types


MODEL_NAME = os.getenv(
    "AUDITPILOT_MODEL",
    "gemini-3.8-flash"
)


def get_model():
    return Gemini(
        model=MODEL_NAME,
        retry_options=types.HttpRetryOptions(
            attempts=5,
            initial_delay=2,
            max_delay=30,
            exp_base=2,
            http_status_codes=[
                429,
                500,
                502,
                503,
                504
            ]
        )
    )
