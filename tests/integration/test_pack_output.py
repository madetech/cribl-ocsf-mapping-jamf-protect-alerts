import pytest

from tests.harness import config, wiring
from tests.harness.json_diff import json_diff
from tests.harness.validate_ocsf_event import describe_errors

pytestmark = pytest.mark.integration

CASES = wiring.all_cases()


@pytest.mark.parametrize("case", CASES, ids=lambda c: c.id)
def test_pack_output_equals_the_expected_ocsf_event(pack_output, case):
    outputs = pack_output(case)

    assert len(outputs) == 1, f"expected 1 output event, got {len(outputs)}"
    differences = json_diff(case.expected_event, outputs[0])
    assert differences == [], "pack output differs from expected.json:\n  " + "\n  ".join(differences)


@pytest.mark.parametrize("case", CASES, ids=lambda c: c.id)
def test_pack_output_is_valid_ocsf(pack_output, case):
    (output,) = pack_output(case)

    errors = wiring.validate_ocsf_event().execute(output)["errors"]
    assert errors == [], "pack output is not valid OCSF:\n  " + describe_errors(errors)


def test_an_alert_with_an_unsupported_event_type_passes_through_flagged(cribl_with_packs):
    # Every Jamf sample type is supported, so the test changes the eventType of one sample.
    sample = (config.REPO_ROOT / "reference/jamfprotect/alerts/samples/GPClickEvent.json").read_text()
    raw = sample.replace('"eventType": "GPClickEvent"', '"eventType": "GPExampleNewEvent"')
    assert raw != sample

    (output,) = cribl_with_packs.run_through_pack(config.pack("alerts").id, [{"_raw": raw}])

    assert output == {"_raw": raw, "jamf_ocsf_unsupported": True}
