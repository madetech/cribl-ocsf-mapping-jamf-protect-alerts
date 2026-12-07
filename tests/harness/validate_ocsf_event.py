from jsonschema.validators import validator_for

# Top-level attributes that only exist when the event declares the profile in metadata.profiles.
PROFILE_ATTRIBUTES = {
    "security_control": ("action_id", "action", "disposition_id", "disposition"),
}

# Name attribute for each *_id attribute where the name is not simply the id without "_id".
NAME_FOR_ID = {"activity_id": "activity_name"}

OTHER = 99
# 2001-09-09 in epoch milliseconds. A smaller value in a time field is epoch seconds.
MIN_EPOCH_MS = 1_000_000_000_000


class ValidateOcsfEvent:
    """Checks one event against its OCSF class (from class_uid) with the profiles it declares, plus the
    OCSF rules that JSON Schema cannot express."""

    def __init__(self, schema_gateway):
        self._schema_gateway = schema_gateway

    def execute(self, event: dict) -> dict:
        schema = self._schema_gateway.load()
        errors = (
            self._schema_errors(schema, event)
            + self._type_uid_errors(event)
            + self._version_errors(schema, event)
            + self._profile_errors(schema, event)
            + _other_id_errors(event, "")
            + _time_errors(event, "")
        )
        return {"successful": not errors, "errors": errors}

    def _schema_errors(self, schema, event):
        class_schema = schema.class_schema(event.get("class_uid"), event.get("metadata", {}).get("profiles", []))
        if class_schema is None:
            return [_error("unknown_class", "class_uid", f"{event.get('class_uid')!r} is not an OCSF {schema.version} class")]
        validator = validator_for(class_schema)(class_schema)
        return [
            _error("schema_violation", _path(e.absolute_path), e.message)
            for e in sorted(validator.iter_errors(event), key=lambda e: list(map(str, e.absolute_path)))
        ]

    def _type_uid_errors(self, event):
        if not all(isinstance(event.get(k), int) for k in ("class_uid", "activity_id", "type_uid")):
            return []
        expected = event["class_uid"] * 100 + event["activity_id"]
        if event["type_uid"] == expected:
            return []
        return [_error("type_uid_mismatch", "type_uid", f"expected {expected}, got {event['type_uid']}")]

    def _version_errors(self, schema, event):
        version = event.get("metadata", {}).get("version")
        if version is None or version == schema.version:
            return []
        return [_error("wrong_ocsf_version", "metadata.version", f"expected {schema.version}, got {version}")]

    def _profile_errors(self, schema, event):
        declared = event.get("metadata", {}).get("profiles", [])
        errors = [
            _error("unknown_profile", "metadata.profiles", profile)
            for profile in declared
            if profile not in schema.profiles
        ]
        for profile, attributes in PROFILE_ATTRIBUTES.items():
            used = [a for a in attributes if a in event]
            if used and profile not in declared:
                detail = f"{profile} (used by {', '.join(used)})"
                errors.append(_error("undeclared_profile", "metadata.profiles", detail))
        return errors


def _other_id_errors(value, path):
    if isinstance(value, list):
        return [e for i, item in enumerate(value) for e in _other_id_errors(item, f"{path}[{i}]")]
    if not isinstance(value, dict):
        return []
    errors = []
    for key, child in value.items():
        child_path = f"{path}.{key}" if path else key
        if key.endswith("_id") and child == OTHER:
            name_key = NAME_FOR_ID.get(key, key[: -len("_id")])
            if not value.get(name_key):
                errors.append(_error("other_id_without_name", child_path, f"{key} is 99, {name_key} is empty"))
        errors += _other_id_errors(child, child_path)
    return errors


def _time_errors(value, path):
    if isinstance(value, list):
        return [e for i, item in enumerate(value) for e in _time_errors(item, f"{path}[{i}]")]
    if not isinstance(value, dict):
        return []
    errors = []
    for key, child in value.items():
        child_path = f"{path}.{key}" if path else key
        is_time = key == "time" or key.endswith("_time")
        if is_time and isinstance(child, int) and not isinstance(child, bool) and child < MIN_EPOCH_MS:
            errors.append(_error("time_not_milliseconds", child_path, f"{child} looks like epoch seconds"))
        errors += _time_errors(child, child_path)
    return errors


def _path(parts):
    path = ""
    for part in parts:
        path += f"[{part}]" if isinstance(part, int) else (f".{part}" if path else str(part))
    return path


def describe_errors(errors: list[dict]) -> str:
    """One readable line per error, for test failure messages."""
    return "\n  ".join(f"{e['error']} at {e['path'] or '<root>'}: {e['detail']}" for e in errors)


def _error(error, path, detail):
    return {"error": error, "path": path, "detail": detail}
