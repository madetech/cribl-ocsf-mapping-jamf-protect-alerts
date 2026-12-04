"""The only module that reads environment variables and knows repository paths."""

import json
import os
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]

PACK_DIR = REPO_ROOT / "pack"
PACK_ID = json.loads((PACK_DIR / "package.json").read_text())["name"]
CASES_DIR = REPO_ROOT / "tests" / "cases"

OCSF_VERSION = "1.10.0"
# Keep in step with OCSF_PROFILES in scripts/fetch_reference.sh.
OCSF_PROFILES = frozenset({"host", "security_control"})
OCSF_SCHEMA_FILE = REPO_ROOT / "reference" / "ocsf" / OCSF_VERSION / "detection_finding.json"

CRIBL_URL = os.environ.get("CRIBL_URL", "http://localhost:9000")
CRIBL_USERNAME = os.environ.get("CRIBL_USERNAME", "admin")
CRIBL_PASSWORD = os.environ.get("CRIBL_PASSWORD", "admin")
