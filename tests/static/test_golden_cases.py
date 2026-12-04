import pytest

from tests.harness import config, wiring
from tests.harness.pack_samples import sample_files
from tests.harness.validate_ocsf_event import describe_errors

CASES = wiring.case_gateway().all()


def test_there_is_at_least_one_case():
    assert CASES


@pytest.mark.parametrize("case", CASES, ids=lambda c: c.id)
def test_expected_output_is_valid_ocsf(case):
    errors = wiring.validate_ocsf_event().execute(case.expected_event)["errors"]

    assert errors == [], "expected.json is not valid OCSF:\n  " + describe_errors(errors)


@pytest.mark.parametrize("case", CASES, ids=lambda c: c.id)
def test_input_is_filed_under_its_event_type(case):
    alert = case.input_alert.get("input", case.input_alert)

    assert alert["eventType"] == case.event_type


def test_pack_samples_match_the_golden_cases():
    stale = [
        relative
        for relative, text in sample_files(CASES).items()
        if not (config.PACK_DIR / relative).exists() or (config.PACK_DIR / relative).read_text() != text
    ]

    assert stale == [], "run `make pack-samples`"


PROVENANCE_PREFIXES = ("real-", "jamf-sample-", "synthetic-")


@pytest.mark.parametrize("case", CASES, ids=lambda c: c.id)
def test_case_name_states_where_the_input_came_from(case):
    # real-: a sanitised alert from a real Jamf Protect environment.
    # jamf-sample-: Jamf's published sample (reference/jamfprotect/alerts/samples/).
    # synthetic-: written for this repository; not yet checked against a real alert (see VALIDATION.md).
    assert case.name.startswith(PROVENANCE_PREFIXES)
