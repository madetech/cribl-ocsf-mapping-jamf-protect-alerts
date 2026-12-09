import pytest

from tests.harness.cases import GoldenCase


def case(input_alert, expected=None):
    return GoldenCase("pack", "type", "real-x", input_alert, {} if expected is None else expected)


def test_one_expected_object_is_a_list_of_one_event():
    assert case({}, {"class_uid": 1}).expected_events == [{"class_uid": 1}]


def test_an_expected_list_is_used_as_it_is():
    assert case({}, [{"a": 1}, {"a": 2}]).expected_events == [{"a": 1}, {"a": 2}]


@pytest.mark.parametrize(
    ("input_alert", "event_type"),
    [
        ({"eventType": "GPFSEvent"}, "GPFSEvent"),
        ({"caid": "x", "input": {"eventType": "GPUSBEvent"}}, "GPUSBEvent"),
        ({"event_type_name": "exec", "metadata": {"product": "Device Telemetry Stream"}}, "exec"),
        ({"event": {"metadata": {"product": "Threat Events Stream"}, "eventType": {"id": "105"}}}, "threat-events"),
        ({"metadata": {"product": "Vulnerability Data Stream"}, "eventType": "REMEDIATED"}, "vulnerability-data"),
        ({"metadata": {"product": "App Insights Stream"}}, "app-insights"),
    ],
)
def test_the_source_event_type_comes_from_the_field_each_source_uses(input_alert, event_type):
    assert case(input_alert).source_event_type == event_type
