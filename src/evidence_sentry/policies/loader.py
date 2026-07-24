from pathlib import Path
from typing import Any

import yaml


def load_yaml(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as handle:
        return yaml.safe_load(handle) or {}


def load_config_directory(path: Path) -> dict[str, dict[str, Any]]:
    return {
        "authority": load_yaml(path / "authority_rules.yaml"),
        "freshness": load_yaml(path / "freshness_rules.yaml"),
        "risks": load_yaml(path / "action_risks.yaml"),
        "policies": load_yaml(path / "decision_policies.yaml"),
    }
