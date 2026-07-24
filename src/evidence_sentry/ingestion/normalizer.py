import hashlib
import json
from typing import Any
from uuid import uuid4

from evidence_sentry.models.evidence import EvidenceRecord


class EvidenceNormalizer:
    """Normalize dictionaries from local inputs into EvidenceRecord objects."""

    def normalize(self, raw: dict[str, Any]) -> EvidenceRecord:
        payload = dict(raw)
        payload.setdefault("evidence_id", f"evidence-{uuid4().hex[:12]}")
        payload.setdefault("source_id", payload["evidence_id"])
        payload.setdefault("source_type", "unknown")

        field_values = payload.get("field_values") or {}
        if "content" not in payload:
            payload["content"] = self._content_from_fields(field_values)

        payload["content_hash"] = self.hash_content(payload)
        return EvidenceRecord.model_validate(payload)

    def hash_content(self, payload: dict[str, Any]) -> str:
        stable_payload = {
            "content": payload.get("content", ""),
            "source_type": payload.get("source_type", ""),
            "source_id": payload.get("source_id", ""),
            "field_values": payload.get("field_values") or {},
        }
        raw = json.dumps(stable_payload, sort_keys=True, default=str).encode("utf-8")
        return hashlib.sha256(raw).hexdigest()

    def _content_from_fields(self, field_values: dict[str, Any]) -> str:
        return "\n".join(f"{key}: {value}" for key, value in field_values.items())
