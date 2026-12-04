import json
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class GoldenCase:
    """One Jamf Protect alert and the exact OCSF event the pack must output for it."""

    event_type: str
    name: str
    input_alert: dict
    expected_event: dict

    @property
    def id(self) -> str:
        return f"{self.event_type}/{self.name}"


class CaseFolderGateway:
    """Reads golden cases from <cases_dir>/<eventType>/<case>/{input,expected}.json."""

    def __init__(self, cases_dir: Path):
        self._cases_dir = cases_dir

    def all(self) -> list[GoldenCase]:
        return [self._read(folder) for folder in sorted(self._cases_dir.glob("*/*/")) if folder.is_dir()]

    def _read(self, folder: Path) -> GoldenCase:
        return GoldenCase(
            event_type=folder.parent.name,
            name=folder.name,
            input_alert=json.loads((folder / "input.json").read_text()),
            expected_event=json.loads((folder / "expected.json").read_text()),
        )
