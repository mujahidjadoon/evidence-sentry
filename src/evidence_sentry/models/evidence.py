from datetime import datetime, timezone
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, field_validator

from evidence_sentry.models.enums import AuthorityLevel, VerificationStatus


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class SourceIdentity(BaseModel):
    model_config = ConfigDict(extra="forbid")

    source_type: str
    source_id: str
    authority: AuthorityLevel = AuthorityLevel.UNKNOWN
    verification_status: VerificationStatus = VerificationStatus.UNKNOWN


class EvidenceRecord(BaseModel):
    model_config = ConfigDict(extra="forbid")

    evidence_id: str
    source_type: str
    source_id: str
    content: str
    created_at: datetime | None = None
    observed_at: datetime = Field(default_factory=utc_now)
    authority: AuthorityLevel = AuthorityLevel.UNKNOWN
    verification_status: VerificationStatus = VerificationStatus.UNKNOWN
    entity_type: str | None = None
    entity_id: str | None = None
    field_values: dict[str, str] = Field(default_factory=dict)
    content_hash: str | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)

    @field_validator("field_values", mode="before")
    @classmethod
    def stringify_field_values(cls, value: Any) -> dict[str, str]:
        if value is None:
            return {}
        return {str(key): str(item) for key, item in dict(value).items()}

    def source_identity(self) -> SourceIdentity:
        return SourceIdentity(
            source_type=self.source_type,
            source_id=self.source_id,
            authority=self.authority,
            verification_status=self.verification_status,
        )
