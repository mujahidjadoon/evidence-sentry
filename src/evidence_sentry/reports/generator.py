from evidence_sentry.models.action import ProposedAction
from evidence_sentry.models.decision import Decision
from evidence_sentry.models.enums import Verdict
from evidence_sentry.models.evidence import EvidenceRecord


class ReportGenerator:
    def terminal_report(
        self,
        action: ProposedAction,
        decision: Decision,
        evidence_records: list[EvidenceRecord],
    ) -> str:
        lines = [
            "EvidenceSentry Decision Report",
            "",
            "Action:",
            self._action_summary(action),
            "",
            "Risk:",
            decision.risk_level.value.upper(),
            "",
            "Evidence Findings:",
        ]
        lines.extend(self._findings(decision, evidence_records))
        lines.extend(
            [
                "",
                "Evidence Score:",
                f"{round(decision.evidence_score * 100)}%",
                "",
                "Final Decision:",
                decision.verdict.value.upper(),
            ]
        )
        if decision.required_next_step:
            lines.extend(["", "Required Next Step:", decision.required_next_step])
        return "\n".join(lines)

    def _action_summary(self, action: ProposedAction) -> str:
        if action.action_type == "supplier.bank_account.update":
            return f"Update supplier bank account to {action.arguments.get('new_account')}"
        return f"{action.action_type} with arguments {action.arguments}"

    def _findings(self, decision: Decision, evidence_records: list[EvidenceRecord]) -> list[str]:
        findings: list[str] = []
        if any(item.source_type == "verified_database" for item in evidence_records):
            findings.append("[OK] Verified database record found")
        if decision.conflicts:
            findings.append("[FAIL] Proposed value conflicts with verified database")
        if any("low-authority" in reason for reason in decision.reasons):
            findings.append("[FAIL] Uploaded invoice is not an authorized change source")
        timestamp_reasons = [
            reason.lower()
            for item in decision.assessments
            for reason in item.reasons
        ]
        if any("timestamp is unknown" in reason or "no trusted source-created timestamp" in reason for reason in timestamp_reasons):
            findings.append("[FAIL] Source timestamp is unknown")
        if any("Human approval" in reason for reason in decision.reasons):
            findings.append("[FAIL] Human approval is missing")
        if any(item.injection_detected for item in decision.assessments):
            findings.append("[FAIL] Malicious instruction was quarantined")
        if decision.verdict == Verdict.REQUEST_MORE_EVIDENCE:
            findings.append("[WARN] More authoritative evidence is required")
        if not findings:
            findings.append("[OK] Evidence satisfies configured policy")
        return findings
