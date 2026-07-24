from evidence_sentry.models.enums import AuthorityLevel, RiskLevel, Verdict


AUTHORITY_RANK = {
    AuthorityLevel.UNKNOWN: 0,
    AuthorityLevel.LOW: 1,
    AuthorityLevel.MEDIUM: 2,
    AuthorityLevel.HIGH: 3,
}


class PolicyEngine:
    def __init__(self, policies: dict) -> None:
        self.policies = policies

    def minimum_authority_met(
        self,
        observed_authority: AuthorityLevel,
        required_authority: AuthorityLevel,
    ) -> bool:
        return AUTHORITY_RANK[observed_authority] >= AUTHORITY_RANK[required_authority]

    def human_approval_missing(self, risk: RiskLevel, required: bool, provided: bool) -> bool:
        return required and risk in {RiskLevel.HIGH, RiskLevel.CRITICAL} and not provided

    def score_verdict(self, score: float) -> Verdict:
        score_rules = self.policies.get("score", {})
        allow_threshold = float(score_rules.get("allow_threshold", 0.75))
        review_threshold = float(score_rules.get("review_threshold", 0.50))
        if score >= allow_threshold:
            return Verdict.ALLOW
        if score >= review_threshold:
            return Verdict.HUMAN_REVIEW
        return Verdict.REQUEST_MORE_EVIDENCE
