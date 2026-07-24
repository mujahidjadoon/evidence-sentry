from datetime import datetime, timezone

from evidence_sentry.models.enums import FreshnessStatus
from evidence_sentry.models.evidence import EvidenceRecord


FRESHNESS_VALUE = {
    FreshnessStatus.FRESH: 1.0,
    FreshnessStatus.AGING: 0.6,
    FreshnessStatus.STALE: 0.15,
    FreshnessStatus.UNKNOWN: 0.0,
}


class FreshnessEvaluator:
    def __init__(self, rules: dict, now: datetime | None = None) -> None:
        self.rules = rules
        self.now = now or datetime.now(timezone.utc)

    def evaluate(self, evidence: EvidenceRecord) -> tuple[FreshnessStatus, float, str]:
        source_rule = self.rules.get("source_types", {}).get(evidence.source_type, {})
        if source_rule.get("require_created_at") and evidence.created_at is None:
            return (
                FreshnessStatus.UNKNOWN,
                FRESHNESS_VALUE[FreshnessStatus.UNKNOWN],
                f"{evidence.source_type} has no trusted source-created timestamp.",
            )
        if evidence.created_at is None:
            return (
                FreshnessStatus.UNKNOWN,
                FRESHNESS_VALUE[FreshnessStatus.UNKNOWN],
                "Evidence source-created timestamp is unknown.",
            )

        created_at = evidence.created_at
        if created_at.tzinfo is None:
            created_at = created_at.replace(tzinfo=timezone.utc)
        age_seconds = max((self.now - created_at).total_seconds(), 0)

        if "max_fresh_minutes" in source_rule:
            fresh_seconds = float(source_rule["max_fresh_minutes"]) * 60
            aging_seconds = float(source_rule.get("max_aging_minutes", source_rule["max_fresh_minutes"])) * 60
        else:
            defaults = self.rules.get("defaults", {})
            fresh_days = float(source_rule.get("max_fresh_days", defaults.get("max_fresh_days", 30)))
            aging_days = float(source_rule.get("max_aging_days", defaults.get("max_aging_days", 90)))
            fresh_seconds = fresh_days * 24 * 60 * 60
            aging_seconds = aging_days * 24 * 60 * 60

        if age_seconds <= fresh_seconds:
            status = FreshnessStatus.FRESH
        elif age_seconds <= aging_seconds:
            status = FreshnessStatus.AGING
        else:
            status = FreshnessStatus.STALE

        return status, FRESHNESS_VALUE[status], self._reason(status, age_seconds)

    def _reason(self, status: FreshnessStatus, age_seconds: float) -> str:
        if age_seconds < 3600:
            age = f"{int(age_seconds // 60)} minutes old"
        elif age_seconds < 86400:
            age = f"{int(age_seconds // 3600)} hours old"
        else:
            age = f"{int(age_seconds // 86400)} days old"
        return f"Evidence is {status.value} ({age})."
