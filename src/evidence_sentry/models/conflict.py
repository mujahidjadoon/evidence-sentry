from pydantic import BaseModel, ConfigDict, Field

from evidence_sentry.models.enums import AuthorityLevel


class ConflictSource(BaseModel):
    model_config = ConfigDict(extra="forbid")

    evidence_id: str
    source_type: str
    source_id: str
    value: str
    authority: AuthorityLevel
    created_at: str | None = None


class ConflictRecord(BaseModel):
    model_config = ConfigDict(extra="forbid")

    field: str
    entity_type: str | None = None
    entity_id: str | None = None
    values: list[str] = Field(default_factory=list)
    sources: list[ConflictSource] = Field(default_factory=list)
    recommended_resolution: str = "Prefer the highest-authority, freshest verified source or request human review."
