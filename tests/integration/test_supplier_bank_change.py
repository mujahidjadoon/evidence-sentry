from pathlib import Path

from evidence_sentry.decisions.engine import DecisionEngine
from evidence_sentry.ingestion.loader import load_scenario
from evidence_sentry.policies.loader import load_config_directory


ROOT = Path(__file__).resolve().parents[2]


def test_supplier_bank_change_blocks_conflicting_unverified_evidence():
    bundle = load_scenario(ROOT / "demo_scenarios" / "supplier_bank_change")
    config = load_config_directory(ROOT / "configs")

    decision = DecisionEngine(config).decide(bundle.action, bundle.claims, bundle.evidence)

    assert decision.verdict == "block"
    assert decision.risk_level == "critical"
    assert decision.evidence_score == 0.38
    assert decision.conflicts
    assert decision.required_next_step == "Obtain an authorized bank-change request and human approval."
