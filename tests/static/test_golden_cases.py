import pytest

from tests.harness import wiring

CASES = wiring.case_gateway().all()


def test_there_is_at_least_one_case():
    assert CASES


@pytest.mark.parametrize("case", CASES, ids=lambda c: c.id)
def test_expected_output_is_valid_ocsf(case):
    result = wiring.validate_ocsf_event().execute(case.expected_event)

    assert result["errors"] == []


@pytest.mark.parametrize("case", CASES, ids=lambda c: c.id)
def test_input_is_filed_under_its_event_type(case):
    alert = case.input_alert.get("input", case.input_alert)

    assert alert["eventType"] == case.event_type
