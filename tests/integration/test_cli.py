import json

from typer.testing import CliRunner

from evidence_sentry.main import app


runner = CliRunner()


def test_cli_help_succeeds():
    result = runner.invoke(app, ["--help"])

    assert result.exit_code == 0
    assert "EvidenceSentry" in result.output


def test_cli_run_writes_database_and_report(tmp_path, project_root):
    db_path = tmp_path / "decision.sqlite"
    report_path = tmp_path / "report.md"

    result = runner.invoke(
        app,
        [
            "run",
            str(project_root / "demo_scenarios" / "supplier_bank_change"),
            "--config",
            str(project_root / "configs"),
            "--db",
            str(db_path),
            "--output",
            str(report_path),
        ],
    )

    assert result.exit_code == 0
    assert "Final Decision:\nBLOCK" in result.output
    assert db_path.exists()
    assert "Evidence Score:\n38%" in report_path.read_text(encoding="utf-8")


def test_cli_missing_scenario_fails_clearly(tmp_path, project_root):
    result = runner.invoke(
        app,
        [
            "run",
            str(tmp_path / "missing"),
            "--config",
            str(project_root / "configs"),
            "--db",
            str(tmp_path / "audit.sqlite"),
        ],
    )

    assert result.exit_code != 0
    assert "Error" in result.output
    assert "Missing required scenario file" in result.output


def test_cli_malformed_json_fails_clearly(tmp_path, project_root):
    scenario = tmp_path / "bad-json"
    scenario.mkdir()
    (scenario / "proposed_action.json").write_text("{bad json", encoding="utf-8")

    result = runner.invoke(
        app,
        [
            "run",
            str(scenario),
            "--config",
            str(project_root / "configs"),
            "--db",
            str(tmp_path / "audit.sqlite"),
        ],
    )

    assert result.exit_code != 0
    assert "Error" in result.output
    assert "Expecting property name" in result.output


def test_cli_invalid_action_schema_fails_clearly(tmp_path, project_root):
    scenario = tmp_path / "bad-schema"
    scenario.mkdir()
    (scenario / "proposed_action.json").write_text(
        json.dumps({"action_id": "missing-required-fields"}),
        encoding="utf-8",
    )

    result = runner.invoke(
        app,
        [
            "run",
            str(scenario),
            "--config",
            str(project_root / "configs"),
            "--db",
            str(tmp_path / "audit.sqlite"),
        ],
    )

    assert result.exit_code != 0
    assert "Error" in result.output
    assert "requested_by" in result.output


def test_cli_missing_config_fails_clearly(tmp_path, project_root):
    result = runner.invoke(
        app,
        [
            "run",
            str(project_root / "demo_scenarios" / "supplier_bank_change"),
            "--config",
            str(tmp_path / "missing-configs"),
            "--db",
            str(tmp_path / "audit.sqlite"),
        ],
    )

    assert result.exit_code != 0
    assert "Error" in result.output
    assert "authority_rules.yaml" in result.output
