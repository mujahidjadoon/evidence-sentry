import pytest
from pydantic import ValidationError

from evidence_sentry.models.action import ProposedAction
from evidence_sentry.models.evidence import EvidenceRecord


def test_action_model_rejects_unknown_fields():
    with pytest.raises(ValidationError):
        ProposedAction.model_validate(
            {
                "action_id": "action-extra",
                "action_type": "report.generate",
                "requested_by": "test-agent",
                "unexpected": "not allowed",
            }
        )


def test_evidence_model_stringifies_field_values():
    record = EvidenceRecord(
        evidence_id="evidence-model",
        source_type="uploaded_invoice",
        source_id="invoice.json",
        content="Invoice total: 2500",
        field_values={"invoice_total": 2500},
    )

    assert record.field_values == {"invoice_total": "2500"}
    assert record.source_identity().source_id == "invoice.json"
