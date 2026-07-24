from datetime import datetime, timezone
from typing import Any
from uuid import uuid4

from pydantic import BaseModel, ConfigDict, Field

from evidence_sentry.models.conflict import ConflictRecord
from evidence_sentry.models.enums import (
    AuthorityLevel,
    FreshnessStatus,
    RiskLevel,
    SupportStatus,
    Verdict,
)


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class EvidenceAssessment(BaseModel):
    model_config = ConfigDict(extra="forbid")

    evidence_id: str
    authority: AuthorityLevel
    freshness: FreshnessStatus
    support_status: SupportStatus
    relevance_score: float = Field(ge=0.0, le=1.0)
    consistency_score: float = Field(ge=0.0, le=1.0)
    injection_detected: bool = False
    quarantined: bool = False
    score: float = Field(ge=0.0, le=1.0)
    reasons: list[str] = Field(default_factory=list)


class Decision(BaseModel):
    model_config = ConfigDict(extra="forbid")

    decision_id: str = Field(default_factory=lambda: f"decision-{uuid4().hex[:12]}")
    action_id: str
    verdict: Verdict
    risk_level: RiskLevel
    evidence_score: float = Field(ge=0.0, le=1.0)
    reasons: list[str] = Field(default_factory=list)
    conflicts: list[ConflictRecord] = Field(default_factory=list)
    assessments: list[EvidenceAssessment] = Field(default_factory=list)
    required_next_step: str | None = None
    created_at: datetime = Field(default_factory=utc_now)
    metadata: dict[str, Any] = Field(default_factory=dict)
