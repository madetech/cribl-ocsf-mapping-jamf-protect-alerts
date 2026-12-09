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


def test_an_alert_with_an_unsupported_event_type_passes_through_flagged(cribl_with_packs):
    # Every Jamf sample type is supported, so the test changes the eventType of one sample.
    sample = (config.REPO_ROOT / "reference/jamfprotect/alerts/samples/GPClickEvent.json").read_text()
    raw = sample.replace('"eventType": "GPClickEvent"', '"eventType": "GPExampleNewEvent"')
    assert raw != sample

    (output,) = cribl_with_packs.run_through_pack(config.pack("alerts").id, [{"_raw": raw}])

    assert output == {"_raw": raw, "jamf_ocsf_unsupported": True}
