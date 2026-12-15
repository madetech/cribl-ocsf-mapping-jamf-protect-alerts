import copy
import json

import pytest

from tests.harness import config, wiring
from tests.harness.json_diff import json_diff
from tests.harness.validate_ocsf_event import describe_errors

pytestmark = pytest.mark.integration

CASES = wiring.all_cases()


@pytest.mark.parametrize("case", CASES, ids=lambda c: c.id)
def test_pack_output_equals_the_expected_ocsf_event(pack_output, case):
    outputs = pack_output(case)
    expected = case.expected_events

    assert len(outputs) == len(expected), f"expected {len(expected)} output events, got {len(outputs)}"
    differences = [
        (f"event {index}: " if len(expected) > 1 else "") + difference
        for index, (want, got) in enumerate(zip(expected, outputs))
        for difference in json_diff(want, got)
    ]
    assert differences == [], "pack output differs from expected.json:\n  " + "\n  ".join(differences)


@pytest.mark.parametrize("case", CASES, ids=lambda c: c.id)
def test_pack_output_is_valid_ocsf(pack_output, case):
    invalid = {
        index: describe_errors(errors)
        for index, output in enumerate(pack_output(case))
        if (errors := wiring.validate_ocsf_event().execute(output)["errors"])
    }

    assert invalid == {}, "pack output is not valid OCSF:\n  " + "\n  ".join(f"event {i}: {e}" for i, e in invalid.items())


def _set_unknown_event_type(pack_name: str, event: dict) -> None:
    """Change the field that each pack's dispatcher routes on to a type that no pack supports."""
    if pack_name in ("alerts", "unified-logs"):
        (event.get("input") or event)["eventType"] = "GPExampleNewEvent"
    elif pack_name == "telemetry-v2":
        event["event_type_name"] = "example-new-type"
    elif pack_name == "security-cloud":
        (event["event"] if isinstance(event.get("event"), dict) else event)["metadata"]["product"] = "Example Stream"
    else:
        raise AssertionError(f"add the routing field of pack {pack_name} to this test")


def _first_case_input(pack) -> dict:
    return copy.deepcopy(wiring.case_gateway(pack).all()[0].input_alert)


@pytest.mark.parametrize("pack", config.PACKS, ids=lambda p: p.name)
def test_an_event_of_an_unsupported_type_passes_through_flagged(cribl_with_packs, pack):
    event = _first_case_input(pack)
    _set_unknown_event_type(pack.name, event)
    raw = json.dumps(event)

    (output,) = cribl_with_packs.run_through_pack(pack.id, [{"_raw": raw}])

    assert output == {"_raw": raw, "jamf_ocsf_unsupported": True, "jamf_ocsf_unsupported_reason": "unsupported_event_type"}


@pytest.mark.parametrize("pack", config.PACKS, ids=lambda p: p.name)
def test_an_event_that_is_not_json_passes_through_flagged(cribl_with_packs, pack):
    # For example the first part of an event that the source event breaker cut at its Max event bytes.
    raw = json.dumps(_first_case_input(pack))[:100]

    (output,) = cribl_with_packs.run_through_pack(pack.id, [{"_raw": raw}])

    assert output == {"_raw": raw, "jamf_ocsf_unsupported": True, "jamf_ocsf_unsupported_reason": "invalid_json"}


# Base types that the pack does not map, with their type numbers: a summary of these must still map.
SUMMARY_BASE_TYPES_NOT_MAPPED = {"mmap": 20, "example-new-type": 999, "xp-example": 9999}


def _summary_of_every_telemetry_type() -> list[dict]:
    """One summary event (<type>_summary, number + 10000) per Telemetry V2 base type, from the real sudo_summary."""
    pack = config.pack("telemetry-v2")
    template = json.loads((pack.cases_dir / "sudo_summary/real-root-sudo/input.json").read_text())
    body = template["event"]["sudo_summary"]
    base_types = dict(SUMMARY_BASE_TYPES_NOT_MAPPED)
    for case in wiring.case_gateway(pack).all():
        if not case.event_type.endswith("_summary"):
            base_types.setdefault(case.event_type, case.input_alert["event_type"])
    events = []
    for base_type, number in sorted(base_types.items()):
        event = copy.deepcopy(template)
        name = f"{base_type}_summary"
        event.update(event_type_name=name, event_type=10000 + number, event={name: copy.deepcopy(body)})
        events.append(event)
    return events


def test_a_summary_of_every_telemetry_type_maps_to_base_event(cribl_with_packs):
    events = _summary_of_every_telemetry_type()

    outputs = cribl_with_packs.run_through_pack(config.pack("telemetry-v2").id, [{"_raw": json.dumps(e)} for e in events])

    assert len(outputs) == len(events)
    problems = {}
    for event, output in zip(events, outputs):
        name = event["event_type_name"]
        found = [
            f"{field}: expected {want!r}, got {output.get(field)!r}"
            for field, want in (("class_uid", 0), ("activity_name", name), ("count", 19))
            if output.get(field) != want
        ]
        found += ["flagged unsupported"] if "jamf_ocsf_unsupported" in output else []
        if errors := wiring.validate_ocsf_event().execute(output)["errors"]:
            found.append(describe_errors(errors))
        if found:
            problems[name] = found
    assert len(events) > 80
    assert problems == {}, "summary events not mapped to Base Event:\n  " + "\n  ".join(f"{n}: {p}" for n, p in problems.items())
