from evidence_sentry.models.enums import AuthorityLevel
from evidence_sentry.models.evidence import EvidenceRecord


AUTHORITY_VALUE = {
    AuthorityLevel.HIGH: 1.0,
    AuthorityLevel.MEDIUM: 0.6,
    AuthorityLevel.LOW: 0.25,
    AuthorityLevel.UNKNOWN: 0.0,
}


class AuthorityEvaluator:
    def __init__(self, rules: dict) -> None:
        self.rules = rules

    def evaluate(self, evidence: EvidenceRecord) -> tuple[AuthorityLevel, float, str]:
        source_rules = self.rules.get("source_types", {})
        default = self.rules.get("default", {})
        rule = source_rules.get(evidence.source_type, default)
        configured = AuthorityLevel(rule.get("authority", AuthorityLevel.UNKNOWN.value))
        authority = configured

        if evidence.authority != AuthorityLevel.UNKNOWN and evidence.authority != configured:
            authority = min(
                evidence.authority,
                configured,
                key=lambda item: AUTHORITY_VALUE[item],
            )

        reason = rule.get("reason", "No source authority rule matched.")
        if evidence.verification_status.value in {"unverified", "failed"} and authority == AuthorityLevel.HIGH:
            authority = AuthorityLevel.MEDIUM
            reason = f"{reason} Verification status lowers the usable authority."
        return authority, AUTHORITY_VALUE[authority], reason
