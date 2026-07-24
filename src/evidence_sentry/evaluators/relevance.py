from evidence_sentry.models.action import ProposedAction
from evidence_sentry.models.claim import Claim
from evidence_sentry.models.evidence import EvidenceRecord


class RelevanceEvaluator:
    def evaluate(
        self,
        evidence: EvidenceRecord,
        claim: Claim,
        action: ProposedAction,
    ) -> tuple[float, str]:
        if claim.entity_type and evidence.entity_type != claim.entity_type:
            return 0.0, "Evidence entity type does not match the claim."
        if claim.entity_id and evidence.entity_id != claim.entity_id:
            return 0.0, "Evidence entity ID does not match the claim."
        if claim.expected_field and claim.expected_field in evidence.field_values:
            return 1.0, "Evidence contains the field required by the claim."
        if claim.entity_type and claim.entity_id and evidence.entity_type == claim.entity_type and evidence.entity_id == claim.entity_id:
            return 0.5, "Evidence references the target entity but not the required field."
        if claim.expected_value and claim.expected_value in evidence.content:
            return 0.7, "Evidence content mentions the value required by the claim."
        if action.action_type.split(".")[0] in evidence.content.lower():
            return 0.4, "Evidence is weakly related to the action domain."
        return 0.0, "Evidence does not appear relevant to the claim."
