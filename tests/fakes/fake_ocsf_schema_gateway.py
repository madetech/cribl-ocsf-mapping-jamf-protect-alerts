from tests.harness.ocsf_schema import OcsfSchema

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


class FakeOcsfSchemaGateway:
    def __init__(self, json_schema=None, version="1.10.0", profiles=("host", "security_control")):
        self._schema = OcsfSchema(
            json_schema=json_schema or MINIMAL_DETECTION_FINDING_SCHEMA,
            version=version,
            profiles=frozenset(profiles),
        )

    def load(self) -> OcsfSchema:
        return self._schema
