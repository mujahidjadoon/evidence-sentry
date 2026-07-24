from pathlib import Path

import streamlit as st

from evidence_sentry.decisions.engine import DecisionEngine
from evidence_sentry.ingestion.loader import load_scenario
from evidence_sentry.policies.loader import load_config_directory
from evidence_sentry.reports.generator import ReportGenerator


st.set_page_config(page_title="EvidenceSentry", layout="wide")
st.title("EvidenceSentry")
st.caption("Trusted Evidence Firewall for AI Agents")

scenario = st.text_input("Scenario directory", "demo_scenarios/supplier_bank_change")
config_dir = st.text_input("Config directory", "configs")

if st.button("Evaluate"):
    bundle = load_scenario(Path(scenario))
    configs = load_config_directory(Path(config_dir))
    decision = DecisionEngine(configs).decide(bundle.action, bundle.claims, bundle.evidence)
    st.code(ReportGenerator().terminal_report(bundle.action, decision, bundle.evidence))
    st.json(decision.model_dump(mode="json"))
