import json
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class GoldenCase:
    """One Jamf event and the exact OCSF events the pack must output for it.

    expected.json holds one OCSF event (an object), or a list of events when the pack splits one
    input into several events (for example one event per app in a Jamf Security Cloud App Insights event).
    """

    pack: str
    event_type: str
    name: str
    input_alert: dict
    expected: dict | list

    @property
    def expected_events(self) -> list[dict]:
        return self.expected if isinstance(self.expected, list) else [self.expected]

    @property
    def source_event_type(self) -> str:
        """The event type named in the input.

        - Telemetry V2: event_type_name.
        - Jamf Security Cloud: the stream named in metadata.product (at the top level or under event),
          without " Stream", in kebab case: "Threat Events Stream" gives threat-events.
        - Alerts: eventType, inside the optional forwarding wrapper input.
        """
        event = self.input_alert.get("input", self.input_alert)
        if "event_type_name" in event:
            return event["event_type_name"]
        stream = _security_cloud_stream(event)
        return stream or event.get("eventType")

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
            expected=json.loads((folder / "expected.json").read_text()),
        )


def _security_cloud_stream(event: dict) -> str | None:
    body = event["event"] if isinstance(event.get("event"), dict) and "metadata" in event["event"] else event
    product = (body.get("metadata") or {}).get("product")
    if isinstance(product, str) and product.endswith(" Stream"):
        return product.removesuffix(" Stream").lower().replace(" ", "-")
    return None
