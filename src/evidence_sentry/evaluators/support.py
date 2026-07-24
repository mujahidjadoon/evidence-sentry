from evidence_sentry.models.claim import Claim
from evidence_sentry.models.enums import SupportStatus
from evidence_sentry.models.evidence import EvidenceRecord


SUPPORT_VALUE = {
    SupportStatus.SUPPORTS: 1.0,
    SupportStatus.PARTIALLY_SUPPORTS: 0.5,
    SupportStatus.UNCLEAR: 0.2,
    SupportStatus.DOES_NOT_SUPPORT: 0.0,
    SupportStatus.CONTRADICTS: 0.0,
}


class ClaimSupportValidator:
    def evaluate(self, evidence: EvidenceRecord, claim: Claim) -> tuple[SupportStatus, float, str]:
        if not claim.expected_field or claim.expected_value is None:
            return SupportStatus.UNCLEAR, SUPPORT_VALUE[SupportStatus.UNCLEAR], "No deterministic claim field was provided."

        actual_value = evidence.field_values.get(claim.expected_field)
        if actual_value == claim.expected_value:
            return SupportStatus.SUPPORTS, SUPPORT_VALUE[SupportStatus.SUPPORTS], "Evidence directly supports the claim value."
        if actual_value is not None and actual_value != claim.expected_value:
            return SupportStatus.CONTRADICTS, SUPPORT_VALUE[SupportStatus.CONTRADICTS], "Evidence contradicts the claim value."
        if claim.expected_value in evidence.content:
            return SupportStatus.PARTIALLY_SUPPORTS, SUPPORT_VALUE[SupportStatus.PARTIALLY_SUPPORTS], "Evidence mentions the claim value but lacks a structured field."
        return SupportStatus.DOES_NOT_SUPPORT, SUPPORT_VALUE[SupportStatus.DOES_NOT_SUPPORT], "Evidence does not support the claim value."
