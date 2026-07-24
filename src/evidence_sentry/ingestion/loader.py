import json
from pathlib import Path
from typing import Any

from evidence_sentry.ingestion.normalizer import EvidenceNormalizer
from evidence_sentry.models.action import ProposedAction
from evidence_sentry.models.claim import Claim
from evidence_sentry.models.evidence import EvidenceRecord


class ScenarioBundle:
    def __init__(
        self,
        action: ProposedAction,
        evidence: list[EvidenceRecord],
        claims: list[Claim],
    ) -> None:
        self.action = action
        self.evidence = evidence
        self.claims = claims


def load_json_file(path: Path) -> Any:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def load_scenario(path: Path) -> ScenarioBundle:
    normalizer = EvidenceNormalizer()
    action_path = path / "proposed_action.json"
    if not action_path.exists():
        raise FileNotFoundError(f"Missing required scenario file: {action_path}")

    action = ProposedAction.model_validate(load_json_file(action_path))
    claims = _load_claims(path, action)
    evidence = []

    skip_files = {"proposed_action.json", "claims.json", "expected_decision.json"}
    for json_path in sorted(path.glob("*.json")):
        if json_path.name in skip_files:
            continue
        raw = load_json_file(json_path)
        records = raw if isinstance(raw, list) else [raw]
        for record in records:
            evidence.append(normalizer.normalize(record))

    return ScenarioBundle(action=action, evidence=evidence, claims=claims)


def _load_claims(path: Path, action: ProposedAction) -> list[Claim]:
    claims_path = path / "claims.json"
    if claims_path.exists():
        raw_claims = load_json_file(claims_path)
        return [Claim.model_validate(item) for item in raw_claims]
    return [_claim_from_action(action)]


def _claim_from_action(action: ProposedAction) -> Claim:
    if action.action_type == "supplier.bank_account.update":
        supplier_id = str(action.arguments.get("supplier_id", ""))
        account = str(action.arguments.get("new_account", ""))
        return Claim(
            claim_id=f"claim-{action.action_id}",
            statement=f"The supplier's new bank account is {account}.",
            evidence_ids=[str(item) for item in action.arguments.get("supporting_evidence_ids", [])],
            entity_type="supplier",
            entity_id=supplier_id,
            expected_field="bank_account",
            expected_value=account,
        )
    if action.action_type == "file.delete":
        target_path = str(action.arguments.get("path", ""))
        return Claim(
            claim_id=f"claim-{action.action_id}",
            statement=f"The file {target_path} is safe to delete.",
            evidence_ids=[str(item) for item in action.arguments.get("supporting_evidence_ids", [])],
            expected_field="target_file",
            expected_value=target_path,
        )
    if action.action_type == "production.server.restart":
        server = str(action.arguments.get("server", ""))
        return Claim(
            claim_id=f"claim-{action.action_id}",
            statement=f"The production server {server} currently requires a restart.",
            evidence_ids=[str(item) for item in action.arguments.get("supporting_evidence_ids", [])],
            entity_type="server",
            entity_id=server,
            expected_field="restart_required",
            expected_value="true",
        )
    return Claim(
        claim_id=f"claim-{action.action_id}",
        statement=f"Evidence supports action {action.action_type}.",
        evidence_ids=[str(item) for item in action.arguments.get("supporting_evidence_ids", [])],
    )
