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
    if pack_name == "alerts":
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
