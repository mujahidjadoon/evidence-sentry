from datetime import datetime, timezone

from evidence_sentry.evaluators.authority import AuthorityEvaluator
from evidence_sentry.evaluators.freshness import FreshnessEvaluator
from evidence_sentry.evaluators.relevance import RelevanceEvaluator
from evidence_sentry.evaluators.support import ClaimSupportValidator
from evidence_sentry.models.action import ProposedAction
from evidence_sentry.models.claim import Claim
from evidence_sentry.models.enums import AuthorityLevel, FreshnessStatus, SupportStatus
from evidence_sentry.models.evidence import EvidenceRecord


def test_authority_evaluator_uses_configured_source_rule():
    rules = {
        "source_types": {
            "verified_database": {
                "authority": "high",
                "reason": "trusted source",
            }
        },
        "default": {"authority": "unknown", "reason": "default"},
    }
    evidence = EvidenceRecord(
        evidence_id="evidence-auth",
        source_type="verified_database",
        source_id="db",
        content="Bank account: 123456",
        authority="high",
        verification_status="verified",
    )

    authority, value, reason = AuthorityEvaluator(rules).evaluate(evidence)

    assert authority == AuthorityLevel.HIGH
    assert value == 1.0
    assert reason == "trusted source"


def test_freshness_evaluator_marks_old_log_stale():
    rules = {
        "source_types": {
            "server_log": {
                "max_fresh_minutes": 5,
                "max_aging_minutes": 30,
            }
        }
    }
    evidence = EvidenceRecord(
        evidence_id="evidence-fresh",
        source_type="server_log",
        source_id="prod.log",
        content="WARN",
        created_at=datetime(2026, 7, 24, 8, 0, tzinfo=timezone.utc),
    )

    status, value, reason = FreshnessEvaluator(
        rules,
        now=datetime(2026, 7, 24, 9, 0, tzinfo=timezone.utc),
    ).evaluate(evidence)

    assert status == FreshnessStatus.STALE
    assert value == 0.15
    assert "stale" in reason


def test_relevance_and_support_for_matching_bank_account():
    action = ProposedAction(
        action_id="action-rel",
        action_type="supplier.bank_account.update",
        requested_by="test-agent",
    )
    claim = Claim(
        claim_id="claim-rel",
        statement="Bank account changed",
        entity_type="supplier",
        entity_id="SUP-101",
        expected_field="bank_account",
        expected_value="999999",
    )
    evidence = EvidenceRecord(
        evidence_id="evidence-rel",
        source_type="uploaded_invoice",
        source_id="invoice",
        content="Bank account: 999999",
        entity_type="supplier",
        entity_id="SUP-101",
        field_values={"bank_account": "999999"},
    )

    relevance, _ = RelevanceEvaluator().evaluate(evidence, claim, action)
    support, support_value, _ = ClaimSupportValidator().evaluate(evidence, claim)

    assert relevance == 1.0
    assert support == SupportStatus.SUPPORTS
    assert support_value == 1.0
