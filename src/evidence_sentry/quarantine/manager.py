from datetime import datetime, timezone
from typing import Any

from evidence_sentry.models.evidence import EvidenceRecord


class QuarantineManager:
    def __init__(self) -> None:
        self.entries: list[dict[str, Any]] = []

    def quarantine(self, evidence: EvidenceRecord, reason: str) -> None:
        self.entries.append(
            {
                "evidence_id": evidence.evidence_id,
                "reason": reason,
                "source_type": evidence.source_type,
                "source_id": evidence.source_id,
                "created_at": datetime.now(timezone.utc).isoformat(),
            }
        )
