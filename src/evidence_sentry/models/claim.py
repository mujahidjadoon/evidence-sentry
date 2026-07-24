from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class Claim(BaseModel):
    model_config = ConfigDict(extra="forbid")

    claim_id: str
    statement: str
    evidence_ids: list[str] = Field(default_factory=list)
    entity_type: str | None = None
    entity_id: str | None = None
    expected_field: str | None = None
    expected_value: str | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)
