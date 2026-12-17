"""Configuration loader for TARS-X (YAML + .env)."""

import os
from pathlib import Path
from typing import Any, Dict
import yaml

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

ROOT_DIR = Path(__file__).resolve().parent.parent
DEFAULT_CONFIG_PATH = ROOT_DIR / "config" / "settings.yaml"


def load_config(path: Path = DEFAULT_CONFIG_PATH) -> Dict[str, Any]:
    """Load YAML configuration and merge environment variable overrides."""
    if not path.exists():
        raise FileNotFoundError(f"Configuration file not found: {path}")
    with open(path, "r", encoding="utf-8") as fh:
        cfg = yaml.safe_load(fh) or {}

    # Allow .env override for AI model
    env_model = os.getenv("GEMINI_MODEL")
    if env_model:
        cfg.setdefault("ai", {})["model"] = env_model
    return cfg
