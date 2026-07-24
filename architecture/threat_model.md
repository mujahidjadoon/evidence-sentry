# EvidenceSentry Threat Model

## Assets

- Proposed actions before execution.
- Evidence records and source provenance.
- Policy decisions and audit history.
- Human approval state for high-risk actions.

## Primary Threats

- Untrusted documents embedding instructions that look like agent commands.
- Low-authority evidence overriding verified records.
- Stale evidence being treated as current.
- Agent assumptions being passed as source-backed claims.
- Critical actions proceeding without human approval.

## MVP Controls

- Rule-based prompt-injection detection.
- Configurable source-authority rules.
- Configurable freshness thresholds.
- Deterministic conflict detection over entity fields.
- Hard policy failures that override numeric evidence scores.
- SQLite audit ledger for evidence and decisions.

## Known Limits

- Semantic claim support is deterministic and field-based in V0.1.
- PDF and email parsing are represented through normalized JSON samples.
- No remote trust registry or autonomous source-trust learning is included.
