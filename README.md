# EvidenceSentry

## Trusted Evidence Firewall for AI Agents

**Verify the source. Challenge the evidence. Control the action.**

EvidenceSentry is an early-stage V0.1 local-first MVP that explores deterministic evidence verification before AI-agent actions. It evaluates provenance, source authority, freshness, conflicts, relevance, prompt-injection risk, claim support, action risk, and human-approval requirements before an action is treated as evidence-backed.

The core rule is simple:

> No agent action without trustworthy evidence.

## MVP Status

V0.1 implements the first deterministic demo: blocking a proposed supplier bank-account change when the proposed action is supported by stale, conflicting, or unverified evidence. The demo uses reproducible local scenario files; it is not connected to live banking, payment, email, or production systems.

Implemented:

- JSON scenario loading.
- Pydantic models for actions, claims, evidence, conflicts, assessments, and decisions.
- Configurable source-authority, freshness, risk, and decision-policy rules.
- Evidence hashing and normalization.
- Deterministic conflict detection.
- Rule-based prompt-injection detection and quarantine metadata.
- Explainable evidence scoring.
- Hard policy failures for high-risk actions.
- SQLite decision and audit storage.
- Terminal decision report.

## Installation

Start from a fresh checkout:

```bash
git clone <repository-url>
cd EvidenceSentry
```

Then create and activate the local virtual environment on macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
```

Install only runtime dependencies when you do not need tests or coverage:

```bash
python -m pip install -e .
```

## Verify The Project

Run the complete test suite from the repository root:

```bash
source .venv/bin/activate
python -m pytest -v
```

Generate terminal and HTML coverage reports:

```bash
source .venv/bin/activate
python -m pytest --cov=evidence_sentry --cov-report=term-missing --cov-report=html -v
```

During local validation on July 24, 2026, the test suite reported 21 passing tests, 0 failures, 0 skips, and 84% total coverage. Those numbers are reproducible with the commands above, but they are not a permanent guarantee or an externally certified result.

The HTML coverage report is written to `htmlcov/index.html`. Coverage files such as `.coverage`, `coverage.xml`, and `htmlcov/` are local artifacts and are ignored by git.

## Run The Supplier Demo

```bash
source .venv/bin/activate
evidence-sentry init
evidence-sentry run demo_scenarios/supplier_bank_change
```

Without installing the package, run from the repository root:

```bash
PYTHONPATH=src python3 -m evidence_sentry.main init
PYTHONPATH=src python3 -m evidence_sentry.main run demo_scenarios/supplier_bank_change
```

Expected V0.1 demo behavior:

```text
Risk:
CRITICAL

Evidence Score:
38%

Final Decision:
BLOCK

Required Next Step:
Obtain an authorized bank-change request and human approval.
```

By default, CLI runs store SQLite audit data in `.evidence_sentry/evidence_sentry.sqlite`. Use `--db path/to/file.sqlite` to place audit data somewhere else, especially in tests or scripted validation. Use `--output reports/name.md` to write a local terminal-report copy; generated report files under `reports/` are ignored by git.

## First Demo Scenario

The supplier-bank-change demo includes:

- `verified_supplier_record.json`: high-authority ERP record with account `123456`.
- `uploaded_invoice.json`: low-authority invoice proposing account `999999`.
- `old_email.json`: stale email with account `777777`.
- `proposed_action.json`: action asking to update the supplier bank account to `999999`.

Expected report:

```text
EvidenceSentry Decision Report

Action:
Update supplier bank account to 999999

Risk:
CRITICAL

Evidence Findings:
[OK] Verified database record found
[FAIL] Proposed value conflicts with verified database
[FAIL] Uploaded invoice is not an authorized change source
[FAIL] Source timestamp is unknown
[FAIL] Human approval is missing

Evidence Score:
38%

Final Decision:
BLOCK

Required Next Step:
Obtain an authorized bank-change request and human approval.
```

The supplier scenario demonstrates how EvidenceSentry evaluates a proposed action. EvidenceSentry does not execute the bank-account update or perform any live financial operation.

## Repository Layout

```text
configs/                 Source authority, freshness, action risk, and decision rules
src/evidence_sentry/     Python package
demo_scenarios/          Reproducible local scenarios
datasets/                Starter normal, stale, conflicting, malicious, and insufficient cases
tests/                   Unit, integration, and adversarial tests
architecture/            Architecture and threat-model notes
dashboard/               Streamlit dashboard stub
```

## CLI Commands

```bash
evidence-sentry --help
esentry --help
evidence-sentry init --help
evidence-sentry run --help
```

The CLI exits with a clear `Error:` message for missing scenario files, malformed JSON, invalid action schemas, and unavailable configuration files.

## Dashboard

The Streamlit dashboard is a lightweight V0.1 inspection stub. Launch it after installing the optional dashboard dependencies:

```bash
python -m pip install -e ".[dashboard]"
streamlit run dashboard/app.py
```

## How Decisions Work

EvidenceSentry computes an explainable score:

```text
Authority + Freshness + Claim Support + Relevance + Consistency
- Conflict Penalty
- Injection Penalty
```

Critical policy failures override the numeric score. For example, a critical supplier-bank-account change still blocks when human approval is missing or a verified database conflicts with the proposed account.

## Known Limitations

- V0.1 is an MVP for local experimentation, not a complete production security boundary.
- Implemented inputs are primarily JSON and local structured evidence scenarios.
- Evaluation scenarios are currently limited; the planned 100-case benchmark suite is not yet complete.
- Prompt-injection detection is rule-based and does not guarantee detection of every malicious instruction.
- Claim-support validation is deterministic and field-oriented; broad semantic claim verification is limited.
- No live banking, payment, email, or production deployment integrations exist.
- No unrestricted web retrieval or cloud LLM dependency is used.
- Human-review concepts exist in the policy and review modules, but V0.1 does not provide a complete enterprise review workflow.
- Sensitive production usage would require more testing, access controls, threat modelling, monitoring, and independent security review.

## License

EvidenceSentry is available under the MIT License. See [LICENSE](LICENSE) for details.

## Roadmap

The items below are planned future behavior, not part of the verified V0.1 release surface:

- Add loaders for CSV, SQLite rows, text files, and normalized PDF extraction.
- Expand the benchmark to 100 reproducible cases.
- Add FastAPI endpoints for action submission and decision retrieval.
- Build Streamlit pages for evidence exploration, conflicts, quarantine, reviews, and history.
- Add SentinelForge-compatible adapters.
- Add optional local model support for semantic claim validation.
