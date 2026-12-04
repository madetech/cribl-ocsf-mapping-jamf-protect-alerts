import json

import pytest

from tests.harness import config, wiring
from tests.harness.json_diff import json_diff
from tests.harness.validate_ocsf_event import describe_errors

pytestmark = pytest.mark.integration

CASES = wiring.case_gateway().all()


@pytest.mark.parametrize("case", CASES, ids=lambda c: c.id)
def test_pack_output_equals_the_expected_ocsf_event(cribl_with_pack, case):
    outputs = cribl_with_pack.run_through_pack(config.PACK_ID, [{"_raw": json.dumps(case.input_alert)}])

    assert len(outputs) == 1, f"expected 1 output event, got {len(outputs)}"
    differences = json_diff(case.expected_event, outputs[0])
    assert differences == [], "pack output differs from expected.json:\n  " + "\n  ".join(differences)


@pytest.mark.parametrize("case", CASES, ids=lambda c: c.id)
def test_pack_output_is_valid_ocsf(cribl_with_pack, case):
    (output,) = cribl_with_pack.run_through_pack(config.PACK_ID, [{"_raw": json.dumps(case.input_alert)}])

    errors = wiring.validate_ocsf_event().execute(output)["errors"]
    assert errors == [], "pack output is not valid OCSF:\n  " + describe_errors(errors)


def test_an_alert_with_an_unsupported_event_type_passes_through_flagged(cribl_with_pack):
    raw = (config.REPO_ROOT / "reference/jamfprotect/alerts/samples/GPClickEvent.json").read_text()

    (output,) = cribl_with_pack.run_through_pack(config.PACK_ID, [{"_raw": raw}])

    assert output == {"_raw": raw, "jamf_ocsf_unsupported": True}
