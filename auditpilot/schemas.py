
from typing import Literal

from pydantic import BaseModel, Field, model_validator


class Finding(BaseModel):

    id: str

    category: str

    title: str

    entry_ids: list[str] = Field(min_length=1)

    evidence: dict

    amount_at_risk_inr: float = Field(ge=0)

    likelihood: int = Field(ge=1, le=5)

    impact: int = Field(ge=1, le=5)

    score: int = Field(ge=1, le=25)

    rationale: str

    status: Literal[
        "pending",
        "confirmed",
        "needs_evidence",
        "dropped"
    ] = "pending"

    @model_validator(mode="after")
    def validate_score(self):

        if self.score != self.likelihood * self.impact:
            raise ValueError("Invalid risk score")

        return self


class RiskReport(BaseModel):

    findings: list[Finding]
