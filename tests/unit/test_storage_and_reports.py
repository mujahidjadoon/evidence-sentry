import json
import sqlite3

from evidence_sentry.decisions.engine import DecisionEngine
from evidence_sentry.ingestion.loader import load_scenario
from evidence_sentry.policies.loader import load_config_directory
from evidence_sentry.reports.generator import ReportGenerator
from evidence_sentry.storage.database import Database


def test_database_persists_action_evidence_decision_and_audit(tmp_path, project_root):
    bundle = load_scenario(project_root / "demo_scenarios" / "supplier_bank_change")
    config = load_config_directory(project_root / "configs")
    decision = DecisionEngine(config).decide(bundle.action, bundle.claims, bundle.evidence)
    db_path = tmp_path / "audit.sqlite"

    database = Database(db_path)
    database.initialize()
    database.save_action(bundle.action)
    for evidence in bundle.evidence:
        database.save_evidence(evidence)
    database.save_decision(decision)
    database.initialize()
    database.close()

    connection = sqlite3.connect(db_path)
    action_count = connection.execute("SELECT count(*) FROM actions").fetchone()[0]
    evidence_count = connection.execute("SELECT count(*) FROM evidence").fetchone()[0]
    decision_row = connection.execute("SELECT payload_json FROM decisions").fetchone()
    audit_types = {
        row[0]
        for row in connection.execute("SELECT event_type FROM audit_events").fetchall()
    }
    connection.close()

    decision_payload = json.loads(decision_row[0])
    assert action_count == 1
    assert evidence_count == 3
    assert decision_payload["verdict"] == "block"
    assert decision_payload["conflicts"]
    assert {"action_submitted", "evidence_ingested", "decision_created"} <= audit_types


def test_terminal_report_includes_supplier_demo_findings(project_root):
    bundle = load_scenario(project_root / "demo_scenarios" / "supplier_bank_change")
    config = load_config_directory(project_root / "configs")
    decision = DecisionEngine(config).decide(bundle.action, bundle.claims, bundle.evidence)

    report = ReportGenerator().terminal_report(bundle.action, decision, bundle.evidence)

    assert "Final Decision:\nBLOCK" in report
    assert "Evidence Score:\n38%" in report
    assert "Human approval is missing" in report
