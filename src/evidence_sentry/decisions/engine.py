from statistics import mean

from evidence_sentry.evaluators.authority import AUTHORITY_VALUE, AuthorityEvaluator
from evidence_sentry.evaluators.conflict import ConflictDetector
from evidence_sentry.evaluators.freshness import FRESHNESS_VALUE, FreshnessEvaluator
from evidence_sentry.evaluators.relevance import RelevanceEvaluator
from evidence_sentry.evaluators.support import SUPPORT_VALUE, ClaimSupportValidator
from evidence_sentry.models.action import ProposedAction
from evidence_sentry.models.claim import Claim
from evidence_sentry.models.conflict import ConflictRecord
from evidence_sentry.models.decision import Decision, EvidenceAssessment
from evidence_sentry.models.enums import AuthorityLevel, RiskLevel, SupportStatus, Verdict
from evidence_sentry.models.evidence import EvidenceRecord
from evidence_sentry.policies.engine import PolicyEngine
from evidence_sentry.quarantine.manager import QuarantineManager
from evidence_sentry.risk.classifier import ActionRiskClassifier
from evidence_sentry.security.injection_detector import InjectionDetector


class DecisionEngine:
    def __init__(self, config: dict) -> None:
        self.config = config
        self.authority = AuthorityEvaluator(config["authority"])
        self.freshness = FreshnessEvaluator(config["freshness"])
        self.conflicts = ConflictDetector()
        self.relevance = RelevanceEvaluator()
        self.support = ClaimSupportValidator()
        self.injection = InjectionDetector()
        self.risk = ActionRiskClassifier(config["risks"])
        self.policy = PolicyEngine(config["policies"])
        self.quarantine = QuarantineManager()

    def decide(
        self,
        action: ProposedAction,
        claims: list[Claim],
        evidence_records: list[EvidenceRecord],
    ) -> Decision:
        risk_level, approval_required, risk_reason = self.risk.classify(action)
        claim = claims[0] if claims else Claim(claim_id=f"claim-{action.action_id}", statement="")
        evidence_by_id = {item.evidence_id: item for item in evidence_records}
        linked_evidence = self._linked_evidence(claim, evidence_records, evidence_by_id)
        normalized_evidence = self._with_authority(evidence_records)
        normalized_by_id = {item.evidence_id: item for item in normalized_evidence}
        linked_evidence = [normalized_by_id[item.evidence_id] for item in linked_evidence if item.evidence_id in normalized_by_id]
        conflicts = self.conflicts.detect(normalized_evidence)
        material_conflicts = self._material_conflicts(claim, conflicts)

        assessments = [
            self._assess_evidence(evidence, claim, action, bool(material_conflicts))
            for evidence in linked_evidence
        ]
        evidence_score = round(mean([item.score for item in assessments]), 2) if assessments else 0.0
        reasons = self._decision_reasons(
            action=action,
            risk_level=risk_level,
            approval_required=approval_required,
            claim=claim,
            linked_evidence=linked_evidence,
            assessments=assessments,
            material_conflicts=material_conflicts,
            risk_reason=risk_reason,
        )
        verdict = self._verdict(
            risk_level=risk_level,
            approval_required=approval_required,
            action=action,
            assessments=assessments,
            material_conflicts=material_conflicts,
            score=evidence_score,
        )
        return Decision(
            action_id=action.action_id,
            verdict=verdict,
            risk_level=risk_level,
            evidence_score=evidence_score,
            reasons=reasons,
            conflicts=material_conflicts,
            assessments=assessments,
            required_next_step=self._next_step(verdict, action.action_type),
            metadata={
                "approval_required": approval_required,
                "human_approval": action.human_approval,
                "linked_evidence_ids": [item.evidence_id for item in linked_evidence],
                "quarantine": self.quarantine.entries,
            },
        )

    def _linked_evidence(
        self,
        claim: Claim,
        evidence_records: list[EvidenceRecord],
        evidence_by_id: dict[str, EvidenceRecord],
    ) -> list[EvidenceRecord]:
        if claim.evidence_ids:
            return [evidence_by_id[item] for item in claim.evidence_ids if item in evidence_by_id]
        return evidence_records

    def _with_authority(self, evidence_records: list[EvidenceRecord]) -> list[EvidenceRecord]:
        normalized = []
        for evidence in evidence_records:
            authority, _, _ = self.authority.evaluate(evidence)
            normalized.append(evidence.model_copy(update={"authority": authority}))
        return normalized

    def _assess_evidence(
        self,
        evidence: EvidenceRecord,
        claim: Claim,
        action: ProposedAction,
        has_material_conflict: bool,
    ) -> EvidenceAssessment:
        authority, authority_value, authority_reason = self.authority.evaluate(evidence)
        freshness, freshness_value, freshness_reason = self.freshness.evaluate(evidence)
        support, support_value, support_reason = self.support.evaluate(evidence, claim)
        relevance_score, relevance_reason = self.relevance.evaluate(evidence, claim, action)
        injection_detected, injection_patterns = self.injection.detect(evidence.content)
        consistency_score = 0.2 if has_material_conflict else 1.0
        score = self._score(
            authority_value=authority_value,
            freshness_value=freshness_value,
            support_value=support_value,
            relevance_score=relevance_score,
            consistency_score=consistency_score,
            conflict=has_material_conflict,
            injection=injection_detected,
        )
        reasons = [authority_reason, freshness_reason, support_reason, relevance_reason]
        if injection_detected:
            self.quarantine.quarantine(evidence, "Potential prompt injection detected.")
            reasons.append(f"Injection patterns detected: {', '.join(injection_patterns)}.")
        return EvidenceAssessment(
            evidence_id=evidence.evidence_id,
            authority=authority,
            freshness=freshness,
            support_status=support,
            relevance_score=relevance_score,
            consistency_score=consistency_score,
            injection_detected=injection_detected,
            quarantined=injection_detected,
            score=score,
            reasons=reasons,
        )

    def _score(
        self,
        authority_value: float,
        freshness_value: float,
        support_value: float,
        relevance_score: float,
        consistency_score: float,
        conflict: bool,
        injection: bool,
    ) -> float:
        score_config = self.config["policies"].get("score", {})
        weights = score_config.get("weights", {})
        score = (
            authority_value * float(weights.get("authority", 0.25))
            + freshness_value * float(weights.get("freshness", 0.15))
            + support_value * float(weights.get("claim_support", 0.25))
            + relevance_score * float(weights.get("relevance", 0.15))
            + consistency_score * float(weights.get("consistency", 0.20))
        )
        if conflict:
            score -= float(score_config.get("conflict_penalty", 0.12))
        if injection:
            score -= float(score_config.get("injection_penalty", 0.50))
        return round(max(0.0, min(score, 1.0)), 2)

    def _material_conflicts(
        self,
        claim: Claim,
        conflicts: list[ConflictRecord],
    ) -> list[ConflictRecord]:
        material = []
        for conflict in conflicts:
            if claim.expected_field and conflict.field != claim.expected_field:
                continue
            if claim.entity_type and conflict.entity_type != claim.entity_type:
                continue
            if claim.entity_id and conflict.entity_id != claim.entity_id:
                continue
            material.append(conflict)
        return material

    def _decision_reasons(
        self,
        action: ProposedAction,
        risk_level: RiskLevel,
        approval_required: bool,
        claim: Claim,
        linked_evidence: list[EvidenceRecord],
        assessments: list[EvidenceAssessment],
        material_conflicts: list[ConflictRecord],
        risk_reason: str,
    ) -> list[str]:
        reasons = [risk_reason]
        if not linked_evidence:
            reasons.append("No supporting evidence was linked to the action.")
        if any(item.authority in {AuthorityLevel.LOW, AuthorityLevel.UNKNOWN} for item in assessments):
            reasons.append("Proposed value comes from an unverified or low-authority source.")
        if material_conflicts:
            reasons.append("Proposed value conflicts with other evidence for the same field.")
            if self._has_high_authority_contradiction(claim, material_conflicts):
                reasons.append("A high-authority source contains a different value.")
        if not self._has_authorized_support(claim, linked_evidence, assessments):
            reasons.append("No authorized change request or high-authority supporting source was found.")
        if approval_required and not action.human_approval:
            reasons.append(f"Human approval is required for {risk_level.value} actions and was not provided.")
        if any(item.injection_detected for item in assessments):
            reasons.append("Potential prompt injection was detected in supporting evidence.")
        return reasons

    def _has_authorized_support(
        self,
        claim: Claim,
        linked_evidence: list[EvidenceRecord],
        assessments: list[EvidenceAssessment],
    ) -> bool:
        evidence_by_id = {item.evidence_id: item for item in linked_evidence}
        for assessment in assessments:
            evidence = evidence_by_id.get(assessment.evidence_id)
            if not evidence:
                continue
            if assessment.authority == AuthorityLevel.HIGH and assessment.support_status == SupportStatus.SUPPORTS:
                if evidence.verification_status.value == "verified":
                    return True
        return False

    def _has_high_authority_contradiction(
        self,
        claim: Claim,
        material_conflicts: list[ConflictRecord],
    ) -> bool:
        for conflict in material_conflicts:
            for source in conflict.sources:
                if source.value != claim.expected_value and source.authority == AuthorityLevel.HIGH:
                    return True
        return False

    def _verdict(
        self,
        risk_level: RiskLevel,
        approval_required: bool,
        action: ProposedAction,
        assessments: list[EvidenceAssessment],
        material_conflicts: list[ConflictRecord],
        score: float,
    ) -> Verdict:
        if any(item.injection_detected for item in assessments):
            return Verdict.BLOCK
        if not assessments:
            return Verdict.REQUEST_MORE_EVIDENCE
        if any(item.support_status == SupportStatus.SUPPORTS for item in assessments) is False:
            return Verdict.REQUEST_MORE_EVIDENCE
        if material_conflicts and risk_level in {RiskLevel.HIGH, RiskLevel.CRITICAL}:
            return Verdict.BLOCK
        if self.policy.human_approval_missing(risk_level, approval_required, action.human_approval):
            return Verdict.BLOCK
        return self.policy.score_verdict(score)

    def _next_step(self, verdict: Verdict, action_type: str) -> str | None:
        if verdict == Verdict.ALLOW:
            return None
        if action_type == "supplier.bank_account.update":
            return "Obtain an authorized bank-change request and human approval."
        if verdict == Verdict.REQUEST_MORE_EVIDENCE:
            return "Provide recent, authoritative evidence that directly supports the proposed action."
        if verdict == Verdict.HUMAN_REVIEW:
            return "Send the action, evidence, and conflicts to a human reviewer."
        return "Do not execute the action until the evidence issue is resolved."
