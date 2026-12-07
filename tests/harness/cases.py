import json
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class GoldenCase:
    """One Jamf Protect event and the exact OCSF event the pack must output for it."""

    pack: str
    event_type: str
    name: str
    input_alert: dict
    expected_event: dict

    @property
    def source_event_type(self) -> str:
        """The event type named in the input: alerts use eventType (inside the optional forwarding
        wrapper input), Telemetry V2 uses event_type_name."""
        event = self.input_alert.get("input", self.input_alert)
        return event.get("eventType") or event.get("event_type_name")

    @property
    def id(self) -> str:
        return f"{self.pack}/{self.event_type}/{self.name}"


class CaseFolderGateway:
    """Reads the golden cases of one pack from <cases_dir>/<eventType>/<case>/{input,expected}.json."""

    def __init__(self, pack: str, cases_dir: Path):
        self._pack = pack
        self._cases_dir = cases_dir

    def all(self) -> list[GoldenCase]:
        return [self._read(folder) for folder in sorted(self._cases_dir.glob("*/*/")) if folder.is_dir()]

    def _read(self, folder: Path) -> GoldenCase:
        return GoldenCase(
            pack=self._pack,
            event_type=folder.parent.name,
            name=folder.name,
            input_alert=json.loads((folder / "input.json").read_text()),
            expected_event=json.loads((folder / "expected.json").read_text()),
        )
