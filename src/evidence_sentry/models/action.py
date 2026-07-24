from datetime import datetime, timezone
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from evidence_sentry.models.enums import RiskLevel


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class ProposedAction(BaseModel):
    model_config = ConfigDict(extra="forbid")

    action_id: str
    action_type: str
    arguments: dict[str, Any] = Field(default_factory=dict)
    risk_level: RiskLevel | None = None
    requested_by: str
    human_approval: bool = False
    created_at: datetime = Field(default_factory=utc_now)
    metadata: dict[str, Any] = Field(default_factory=dict)
