# EvidenceSentry V0.1.0 Release Checklist

Last validation: 2026-07-24 from the repository root.

Use this checklist before creating the `v0.1.0` tag. Do not create the tag until it is explicitly authorized.

- [x] Editable installation succeeds with `python -m pip install -e ".[dev]"`.
- [x] `evidence-sentry --help` succeeds.
- [x] `esentry --help` succeeds.
- [x] Full pytest suite passes with `python -m pytest -v`.
- [x] Coverage report is generated with `python -m pytest --cov=evidence_sentry --cov-report=term-missing --cov-report=html -v`.
- [x] Supplier demo returns `BLOCK`.
- [x] Supplier demo risk is `CRITICAL`.
- [x] Supplier demo evidence score is `38%`.
- [x] Supplier demo required next step is `Obtain an authorized bank-change request and human approval.`
- [x] SQLite audit record is stored for the proposed action, evidence records, decision, conflicts, reasons, and timestamps.
- [x] README commands are verified from the repository root.
- [x] No secrets or real credentials are tracked.
- [x] Git working tree is reviewed.
- [x] MIT License added.
- [ ] `v0.1.0` tag is ready.
