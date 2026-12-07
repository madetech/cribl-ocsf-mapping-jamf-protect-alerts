import copy

from tests.fakes.fake_ocsf_schema_gateway import FakeOcsfSchemaGateway
from tests.harness.validate_ocsf_event import ValidateOcsfEvent

VALID_EVENT = {
    "class_uid": 2004,
    "activity_id": 1,
    "activity_name": "Create",
    "type_uid": 200401,
    "time": 1704092676000,
    "metadata": {"version": "1.10.0"},
}


def validate(event):
    return ValidateOcsfEvent(FakeOcsfSchemaGateway()).execute(event)


def changed(**fields):
    event = copy.deepcopy(VALID_EVENT)
    event.update(fields)
    return event


def test_accepts_a_valid_event():
    assert validate(VALID_EVENT) == {"successful": True, "errors": []}


def test_rejects_a_field_the_schema_does_not_define():
    result = validate(changed(not_ocsf="x"))

    assert result["successful"] is False
    assert [(e["error"], e["path"]) for e in result["errors"]] == [("schema_violation", "")]
    assert "not_ocsf" in result["errors"][0]["detail"]


def test_rejects_a_missing_required_field_with_its_path():
    event = changed()
    del event["metadata"]["version"]

    result = validate(event)

    assert [(e["error"], e["path"]) for e in result["errors"]] == [("schema_violation", "metadata")]


def test_rejects_type_uid_that_is_not_class_uid_times_100_plus_activity_id():
    result = validate(changed(type_uid=200402))

    assert result["errors"] == [
        {"error": "type_uid_mismatch", "path": "type_uid", "detail": "expected 200401, got 200402"}
    ]


def test_rejects_an_ocsf_version_other_than_the_schema_version():
    result = validate(changed(metadata={"version": "1.1.0"}))

    assert result["errors"] == [
        {"error": "wrong_ocsf_version", "path": "metadata.version", "detail": "expected 1.10.0, got 1.1.0"}
    ]


def test_rejects_a_profile_the_schema_was_not_generated_with():
    result = validate(changed(metadata={"version": "1.10.0", "profiles": ["cloud"]}))

    assert result["errors"] == [
        {"error": "unknown_profile", "path": "metadata.profiles", "detail": "cloud"}
    ]


def test_rejects_security_control_fields_when_the_profile_is_not_declared():
    result = validate(changed(action_id=2, disposition_id=2))

    assert result["errors"] == [
        {
            "error": "undeclared_profile",
            "path": "metadata.profiles",
            "detail": "security_control (used by action_id, disposition_id)",
        }
    ]


def test_accepts_security_control_fields_when_the_profile_is_declared():
    event = changed(action_id=2, metadata={"version": "1.10.0", "profiles": ["security_control"]})

    assert validate(event)["successful"] is True


def test_rejects_an_other_id_without_its_name():
    result = validate(changed(status_id=99))

    assert result["errors"] == [
        {"error": "other_id_without_name", "path": "status_id", "detail": "status_id is 99, status is empty"}
    ]


def test_accepts_an_other_id_with_its_name():
    assert validate(changed(status_id=99, status="Escalated"))["successful"] is True


def test_rejects_activity_id_99_without_activity_name():
    event = changed(activity_id=99, type_uid=200499)
    del event["activity_name"]

    result = validate(event)

    assert [e["error"] for e in result["errors"]] == ["other_id_without_name"]


def test_rejects_a_timestamp_in_seconds():
    result = validate(changed(time=1704092676))

    assert result["errors"] == [
        {"error": "time_not_milliseconds", "path": "time", "detail": "1704092676 looks like epoch seconds"}
    ]


def test_rejects_a_nested_timestamp_in_seconds():
    result = validate(changed(finding_info={"uid": "x", "created_time": 1704092676}))

    assert [(e["error"], e["path"]) for e in result["errors"]] == [
        ("time_not_milliseconds", "finding_info.created_time")
    ]


def test_rejects_an_other_id_without_its_name_inside_a_list():
    open_schema = FakeOcsfSchemaGateway(json_schema={"type": "object"})
    event = changed(observables=[{"type_id": 99, "value": "x"}])

    result = ValidateOcsfEvent(open_schema).execute(event)

    assert result["errors"] == [
        {"error": "other_id_without_name", "path": "observables[0].type_id", "detail": "type_id is 99, type is empty"}
    ]


def test_rejects_a_class_uid_that_is_not_an_ocsf_class():
    result = validate(changed(class_uid=9999, type_uid=999901))

    assert result["errors"] == [
        {"error": "unknown_class", "path": "class_uid", "detail": "9999 is not an OCSF 1.10.0 class"}
    ]


def test_builds_the_class_schema_with_the_profiles_the_event_declares():
    gateway = FakeOcsfSchemaGateway()

    ValidateOcsfEvent(gateway).execute(changed(metadata={"version": "1.10.0", "profiles": ["host"]}))

    assert gateway.schema.requested_profiles == [["host"]]
