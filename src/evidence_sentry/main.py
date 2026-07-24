import json
from pathlib import Path
from typing import Optional

from pydantic import ValidationError
import typer

from evidence_sentry.decisions.engine import DecisionEngine
from evidence_sentry.ingestion.loader import load_scenario
from evidence_sentry.policies.loader import load_config_directory
from evidence_sentry.reports.generator import ReportGenerator
from evidence_sentry.storage.database import Database

app = typer.Typer(help="EvidenceSentry - Trusted Evidence Firewall for AI Agents")


@app.command()
def init(
    db: Path = typer.Option(Path(".evidence_sentry/evidence_sentry.sqlite"), help="SQLite database path."),
    config: Path = typer.Option(Path("configs"), help="Configuration directory."),
) -> None:
    """Initialize local storage and validate policy configuration."""
    try:
        load_config_directory(config)
        database = Database(db)
        database.initialize()
        database.close()
    except (FileNotFoundError, json.JSONDecodeError, ValidationError) as exc:
        _raise_cli_error(exc)
    typer.echo("EvidenceSentry initialized.")
    typer.echo("Database connected.")
    typer.echo("Policies loaded.")


@app.command()
def run(
    scenario: Path = typer.Argument(..., help="Path to a local scenario directory."),
    db: Path = typer.Option(Path(".evidence_sentry/evidence_sentry.sqlite"), help="SQLite database path."),
    config: Path = typer.Option(Path("configs"), help="Configuration directory."),
    output: Optional[Path] = typer.Option(None, help="Optional report output path."),
    json_output: bool = typer.Option(False, "--json", help="Print structured decision JSON."),
) -> None:
    """Evaluate a proposed action against local evidence."""
    try:
        bundle = load_scenario(scenario)
        configs = load_config_directory(config)
        engine = DecisionEngine(configs)
        decision = engine.decide(bundle.action, bundle.claims, bundle.evidence)

        database = Database(db)
        database.initialize()
        database.save_action(bundle.action)
        for evidence in bundle.evidence:
            database.save_evidence(evidence)
        database.save_decision(decision)
        database.close()
    except (FileNotFoundError, json.JSONDecodeError, ValidationError, KeyError) as exc:
        _raise_cli_error(exc)

    if json_output:
        typer.echo(decision.model_dump_json(indent=2))
        return

    report = ReportGenerator().terminal_report(bundle.action, decision, bundle.evidence)
    if output:
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(report, encoding="utf-8")
    typer.echo(report)


def _raise_cli_error(exc: Exception) -> None:
    typer.secho(f"Error: {exc}", fg=typer.colors.RED, err=True)
    raise typer.Exit(1) from exc


if __name__ == "__main__":
    app()
