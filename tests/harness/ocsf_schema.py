import json
from functools import lru_cache
from pathlib import Path

from ocsf_json_schema import embedded


class OcsfSchema:
    """The OCSF schema for one OCSF version: every class, every profile.

    class_schema() gives the JSON Schema for one class with the profiles an event declares in
    metadata.profiles, or None when the class_uid is not an OCSF class.
    """

    def __init__(self, export: dict):
        self.version = export["version"]
        self.profiles = frozenset(export.get("profiles", {}))
        self._export = embedded.OcsfJsonSchemaEmbedded(export)
        self._class_names = {c["uid"]: name for name, c in export["classes"].items()}

    def class_schema(self, class_uid, profiles) -> dict | None:
        name = self._class_names.get(class_uid)
        if name is None:
            return None
        return self._cached(name, tuple(sorted(p for p in profiles if p in self.profiles)))

    @lru_cache(maxsize=None)
    def _cached(self, class_name: str, profiles: tuple) -> dict:
        return self._export.get_class_schema(class_name, list(profiles))


class OcsfSchemaFileGateway:
    """Reads the OCSF schema export (reference/ocsf/<version>/schema.json) once."""

    def __init__(self, path: Path):
        self._path = path
        self._schema = None

    def load(self) -> OcsfSchema:
        if self._schema is None:
            self._schema = OcsfSchema(json.loads(self._path.read_text()))
        return self._schema
