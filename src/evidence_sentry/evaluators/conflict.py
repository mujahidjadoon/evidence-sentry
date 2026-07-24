from collections import defaultdict

from evidence_sentry.models.conflict import ConflictRecord, ConflictSource
from evidence_sentry.models.evidence import EvidenceRecord


class ConflictDetector:
    def detect(self, evidence_records: list[EvidenceRecord]) -> list[ConflictRecord]:
        grouped: dict[tuple[str | None, str | None, str], list[tuple[str, EvidenceRecord]]] = defaultdict(list)
        for evidence in evidence_records:
            for field, value in evidence.field_values.items():
                grouped[(evidence.entity_type, evidence.entity_id, field)].append((value, evidence))

        conflicts: list[ConflictRecord] = []
        for (entity_type, entity_id, field), values in grouped.items():
            distinct_values = sorted({value for value, _ in values})
            if len(distinct_values) <= 1:
                continue
            conflicts.append(
                ConflictRecord(
                    field=field,
                    entity_type=entity_type,
                    entity_id=entity_id,
                    values=distinct_values,
                    sources=[
                        ConflictSource(
                            evidence_id=evidence.evidence_id,
                            source_type=evidence.source_type,
                            source_id=evidence.source_id,
                            value=value,
                            authority=evidence.authority,
                            created_at=evidence.created_at.isoformat() if evidence.created_at else None,
                        )
                        for value, evidence in values
                    ],
                )
            )
        return conflicts
