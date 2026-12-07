"""The only module that reads environment variables and knows repository paths."""

import json
import os
from dataclasses import dataclass
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
PACKS_DIR = REPO_ROOT / "packs"
CASES_ROOT = REPO_ROOT / "tests" / "cases"


@dataclass(frozen=True)
class Pack:
    """One Cribl pack in packs/<name>/ and its golden cases in tests/cases/<name>/."""

    name: str
    dir: Path
    id: str
    version: str
    cases_dir: Path


def _discover_packs() -> tuple[Pack, ...]:
    """Every packs/<name>/ folder with a package.json is a pack. A folder without one is a placeholder."""
    packs = []
    for package_json in sorted(PACKS_DIR.glob("*/package.json")):
        package = json.loads(package_json.read_text())
        name = package_json.parent.name
        packs.append(Pack(name, package_json.parent, package["name"], package["version"], CASES_ROOT / name))
    return tuple(packs)


PACKS = _discover_packs()


def pack(name: str) -> Pack:
    for candidate in PACKS:
        if candidate.name == name:
            return candidate
    raise ValueError(f"no pack named {name!r} in packs/ (packs: {', '.join(p.name for p in PACKS)})")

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
