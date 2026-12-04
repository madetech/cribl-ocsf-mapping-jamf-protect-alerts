import json
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class OcsfSchema:
    """One OCSF class schema: the JSON Schema, the OCSF version, and the profiles it was generated with."""

    json_schema: dict
    version: str
    profiles: frozenset[str]


class OcsfSchemaFileGateway:
    """Reads an OCSF class JSON Schema file from reference/ocsf/<version>/."""

    def __init__(self, path: Path, version: str, profiles: frozenset[str]):
        self._path = path
        self._version = version
        self._profiles = profiles

    def load(self) -> OcsfSchema:
        return OcsfSchema(
            json_schema=json.loads(self._path.read_text()),
            version=self._version,
            profiles=self._profiles,
        )
