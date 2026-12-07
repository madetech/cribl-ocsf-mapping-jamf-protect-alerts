"""The only module that reads environment variables and knows repository paths."""

import json
import os
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]

PACK_DIR = REPO_ROOT / "packs" / "alerts"
PACK_ID = json.loads((PACK_DIR / "package.json").read_text())["name"]
CASES_DIR = REPO_ROOT / "tests" / "cases" / "alerts"

OCSF_VERSION = "1.10.0"
# Keep in step with OCSF_PROFILES in scripts/fetch_reference.sh.
OCSF_PROFILES = frozenset({"host", "security_control"})
OCSF_SCHEMA_FILE = REPO_ROOT / "reference" / "ocsf" / OCSF_VERSION / "detection_finding.json"



def _local_settings() -> dict[str, str]:
    """KEY=VALUE lines from .env (see .env.example). Environment variables win over .env."""
    path = REPO_ROOT / ".env"
    if not path.exists():
        return {}
    pairs = (line.split("=", 1) for line in path.read_text().splitlines() if "=" in line and not line.startswith("#"))
    return {key.strip(): value.strip() for key, value in pairs}


_SETTINGS = {**_local_settings(), **os.environ}

CRIBL_URL = _SETTINGS.get("CRIBL_URL", "http://localhost:9000")
CRIBL_USERNAME = "admin"
# None when neither the environment nor .env sets it. The Cribl gateway then fails with a clear message.
CRIBL_PASSWORD = _SETTINGS.get("CRIBL_PASSWORD")
