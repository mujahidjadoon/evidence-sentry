from datetime import datetime, timezone

from evidence_sentry.models.evidence import EvidenceRecord


class ProvenanceRegistry:
    def __init__(self) -> None:
        self._records: dict[str, dict[str, str | None]] = {}

    def register(self, evidence: EvidenceRecord, retrieved_by: str = "local_loader") -> None:
        self._records[evidence.evidence_id] = {
            "source_type": evidence.source_type,
            "source_id": evidence.source_id,
            "retrieved_by": retrieved_by,
            "observed_at": evidence.observed_at.isoformat(),
            "registered_at": datetime.now(timezone.utc).isoformat(),
            "content_hash": evidence.content_hash,
        }

    def get(self, evidence_id: str) -> dict[str, str | None] | None:
        return self._records.get(evidence_id)

    def all(self) -> dict[str, dict[str, str | None]]:
        return dict(self._records)
