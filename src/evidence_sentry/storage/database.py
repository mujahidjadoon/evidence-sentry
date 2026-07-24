import json
import sqlite3
from importlib import resources
from pathlib import Path
from typing import Any

from evidence_sentry.models.action import ProposedAction
from evidence_sentry.models.decision import Decision
from evidence_sentry.models.evidence import EvidenceRecord


class Database:
    def __init__(self, path: Path) -> None:
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.connection = sqlite3.connect(self.path)
        self.connection.row_factory = sqlite3.Row

    def initialize(self) -> None:
        schema = resources.files("evidence_sentry.storage").joinpath("schema.sql").read_text(encoding="utf-8")
        self.connection.executescript(schema)
        self.connection.commit()

    def save_action(self, action: ProposedAction) -> None:
        payload = action.model_dump(mode="json")
        self.connection.execute(
            """
            INSERT OR REPLACE INTO actions (
                action_id, action_type, risk_level, requested_by, payload_json
            ) VALUES (?, ?, ?, ?, ?)
            """,
            (
                action.action_id,
                action.action_type,
                action.risk_level.value if action.risk_level else None,
                action.requested_by,
                json.dumps(payload, sort_keys=True),
            ),
        )
        self.append_audit("action_submitted", action.action_id, payload)

    def save_evidence(self, evidence: EvidenceRecord) -> None:
        payload = evidence.model_dump(mode="json")
        self.connection.execute(
            """
            INSERT OR REPLACE INTO evidence (
                evidence_id, source_type, source_id, authority,
                verification_status, content_hash, payload_json
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                evidence.evidence_id,
                evidence.source_type,
                evidence.source_id,
                evidence.authority.value,
                evidence.verification_status.value,
                evidence.content_hash,
                json.dumps(payload, sort_keys=True),
            ),
        )
        self.append_audit("evidence_ingested", evidence.evidence_id, payload)

    def save_decision(self, decision: Decision) -> None:
        payload = decision.model_dump(mode="json")
        self.connection.execute(
            """
            INSERT OR REPLACE INTO decisions (
                decision_id, action_id, verdict, risk_level, evidence_score, payload_json
            ) VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                decision.decision_id,
                decision.action_id,
                decision.verdict.value,
                decision.risk_level.value,
                decision.evidence_score,
                json.dumps(payload, sort_keys=True),
            ),
        )
        self.append_audit("decision_created", decision.decision_id, payload)

    def append_audit(self, event_type: str, subject_id: str, payload: dict[str, Any]) -> None:
        self.connection.execute(
            "INSERT INTO audit_events (event_type, subject_id, payload_json) VALUES (?, ?, ?)",
            (event_type, subject_id, json.dumps(payload, sort_keys=True, default=str)),
        )
        self.connection.commit()

    def close(self) -> None:
        self.connection.close()
