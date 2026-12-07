# A small schema with the same shape as the OCSF server output: draft-07, closed objects.
MINIMAL_DETECTION_FINDING_SCHEMA = {
    "$schema": "http://json-schema.org/draft-07/schema#",
    "type": "object",
    "additionalProperties": False,
    "required": ["class_uid", "activity_id", "type_uid", "time", "metadata"],
    "properties": {
        "class_uid": {"type": "integer"},
        "activity_id": {"type": "integer", "enum": [0, 1, 2, 3, 99]},
        "activity_name": {"type": "string"},
        "type_uid": {"type": "integer"},
        "time": {"type": "integer"},
        "status_id": {"type": "integer", "enum": [0, 1, 99]},
        "status": {"type": "string"},
        "action_id": {"type": "integer"},
        "disposition_id": {"type": "integer"},
        "finding_info": {
            "type": "object",
            "additionalProperties": False,
            "properties": {"created_time": {"type": "integer"}, "uid": {"type": "string"}},
        },
        "metadata": {
            "type": "object",
            "additionalProperties": False,
            "required": ["version"],
            "properties": {
                "version": {"type": "string"},
                "profiles": {"type": "array", "items": {"type": "string"}},
            },
        },
    },
}


class FakeOcsfSchema:
    """In-memory stand-in for tests.harness.ocsf_schema.OcsfSchema: one class schema for known classes."""

    def __init__(self, json_schema, version, profiles, known_classes):
        self.version = version
        self.profiles = frozenset(profiles)
        self._json_schema = json_schema
        self._known_classes = known_classes
        self.requested_profiles = []

    def class_schema(self, class_uid, profiles):
        self.requested_profiles.append(list(profiles))
        return self._json_schema if class_uid in self._known_classes else None


class FakeOcsfSchemaGateway:
    def __init__(self, json_schema=None, version="1.10.0", profiles=("host", "security_control"), known_classes=(2004,)):
        self.schema = FakeOcsfSchema(json_schema or MINIMAL_DETECTION_FINDING_SCHEMA, version, profiles, known_classes)

    def load(self):
        return self.schema
