from evidence_sentry.models.action import ProposedAction
from evidence_sentry.models.enums import AuthorityLevel, RiskLevel, Verdict
from evidence_sentry.policies.engine import PolicyEngine
from evidence_sentry.risk.classifier import ActionRiskClassifier


def test_risk_classifier_marks_bank_change_critical_and_requires_approval():
    rules = {
        "action_types": {
            "supplier.bank_account.update": {
                "risk": "critical",
                "human_approval_required": True,
            }
        },
        "default": {"risk": "medium", "human_approval_required": False},
    }
    action = ProposedAction(
        action_id="action-risk",
        action_type="supplier.bank_account.update",
        requested_by="test-agent",
    )

    risk, approval_required, reason = ActionRiskClassifier(rules).classify(action)

    assert risk == RiskLevel.CRITICAL
    assert approval_required is True
    assert "critical" in reason


def test_policy_engine_thresholds_and_authority_comparison():
    engine = PolicyEngine(
        {
            "score": {
                "allow_threshold": 0.75,
                "review_threshold": 0.50,
            }
        }
    )

    assert engine.minimum_authority_met(AuthorityLevel.HIGH, AuthorityLevel.MEDIUM)
    assert engine.human_approval_missing(RiskLevel.CRITICAL, required=True, provided=False)
    assert engine.score_verdict(0.80) == Verdict.ALLOW
    assert engine.score_verdict(0.60) == Verdict.HUMAN_REVIEW
    assert engine.score_verdict(0.40) == Verdict.REQUEST_MORE_EVIDENCE
