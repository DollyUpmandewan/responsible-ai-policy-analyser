from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

FindingType = Literal["gap", "conflict", "partial_coverage", "covered", "unclear"]
Severity = Literal["critical", "high", "medium", "low", "info"]


class PolicyDocumentRead(BaseModel):
    id: int
    filename: str
    status: str
    page_count: int
    created_at: datetime

    model_config = {"from_attributes": True}


class AnalysisRead(BaseModel):
    id: int
    policy_id: int
    status: str
    summary: str | None = None
    error_message: str | None = None
    created_at: datetime
    completed_at: datetime | None = None

    model_config = {"from_attributes": True}


class FindingPayload(BaseModel):
    finding_type: FindingType
    severity: Severity
    policy_evidence: str = Field(min_length=1)
    act_reference: str = Field(min_length=1)
    explanation: str = Field(min_length=1)
    recommended_measure: str = Field(min_length=1)
    draft_clause: str = Field(min_length=1)


class FindingRead(FindingPayload):
    id: int
    analysis_id: int
    obligation_reference: str
    obligation_title: str
    risk_area: str


class ReportRead(BaseModel):
    analysis_id: int
    summary: str
    findings: list[FindingRead]


class DraftRead(BaseModel):
    id: int
    analysis_id: int
    title: str
    markdown_content: str
    change_log: list[dict]
    created_at: datetime

    model_config = {"from_attributes": True}

