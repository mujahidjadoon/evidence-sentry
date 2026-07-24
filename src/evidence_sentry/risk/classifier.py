from evidence_sentry.models.action import ProposedAction
from evidence_sentry.models.enums import RiskLevel


RISK_VALUE = {
    RiskLevel.LOW: 1,
    RiskLevel.MEDIUM: 2,
    RiskLevel.HIGH: 3,
    RiskLevel.CRITICAL: 4,
}


class ActionRiskClassifier:
    def __init__(self, rules: dict) -> None:
        self.rules = rules

    def classify(self, action: ProposedAction) -> tuple[RiskLevel, bool, str]:
        action_rules = self.rules.get("action_types", {})
        default = self.rules.get("default", {})
        rule = action_rules.get(action.action_type, default)
        configured = RiskLevel(rule.get("risk", RiskLevel.MEDIUM.value))
        risk = action.risk_level or configured
        if action.risk_level and RISK_VALUE[action.risk_level] > RISK_VALUE[configured]:
            risk = action.risk_level
        return (
            risk,
            bool(rule.get("human_approval_required", risk in {RiskLevel.HIGH, RiskLevel.CRITICAL})),
            f"Action type {action.action_type} is classified as {risk.value}.",
        )
