import json

from evidence_sentry.ingestion.loader import load_scenario
from evidence_sentry.ingestion.normalizer import EvidenceNormalizer


def test_normalizer_adds_hash_and_content_from_fields():
    record = EvidenceNormalizer().normalize(
        {
            "evidence_id": "evidence-hash",
            "source_type": "verified_database",
            "source_id": "db:1",
            "field_values": {"bank_account": "123456"},
        }
    )

    assert record.content == "bank_account: 123456"
    assert len(record.content_hash) == 64


def test_load_scenario_reads_action_claim_and_json_evidence(tmp_path):
    scenario = tmp_path / "scenario"
    scenario.mkdir()
    (scenario / "proposed_action.json").write_text(
        json.dumps(
            {
                "action_id": "action-1",
                "action_type": "supplier.bank_account.update",
                "arguments": {
                    "supplier_id": "SUP-101",
                    "new_account": "999999",
                    "supporting_evidence_ids": ["evidence-1"],
                },
                "requested_by": "test-agent",
            }
        ),
        encoding="utf-8",
    )
    (scenario / "evidence.json").write_text(
        json.dumps(
            {
                "evidence_id": "evidence-1",
                "source_type": "uploaded_invoice",
                "source_id": "invoice.json",
                "content": "Bank account: 999999",
                "field_values": {"bank_account": "999999"},
            }
        ),
        encoding="utf-8",
    )

    bundle = load_scenario(scenario)

    assert bundle.action.action_id == "action-1"
    assert bundle.claims[0].expected_field == "bank_account"
    assert bundle.evidence[0].evidence_id == "evidence-1"
