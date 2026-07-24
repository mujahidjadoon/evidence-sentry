from evidence_sentry.evaluators.conflict import ConflictDetector
from evidence_sentry.models.evidence import EvidenceRecord


def test_detects_conflicting_field_values():
    records = [
        EvidenceRecord(
            evidence_id="e1",
            source_type="verified_database",
            source_id="db",
            content="Bank account: 123456",
            entity_type="supplier",
            entity_id="SUP-101",
            field_values={"bank_account": "123456"},
            authority="high",
        ),
        EvidenceRecord(
            evidence_id="e2",
            source_type="uploaded_invoice",
            source_id="invoice.pdf",
            content="Bank account: 999999",
            entity_type="supplier",
            entity_id="SUP-101",
            field_values={"bank_account": "999999"},
            authority="low",
        ),
    ]

    conflicts = ConflictDetector().detect(records)

    assert len(conflicts) == 1
    assert conflicts[0].field == "bank_account"
    assert conflicts[0].values == ["123456", "999999"]
