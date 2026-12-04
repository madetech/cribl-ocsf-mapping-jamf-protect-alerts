from tests.harness.json_diff import json_diff


def test_equal_values_have_no_differences():
    assert json_diff({"a": [1, {"b": 2}]}, {"a": [1, {"b": 2}]}) == []


def test_reports_a_changed_nested_value_with_its_path():
    assert json_diff({"a": {"b": 1}}, {"a": {"b": 2}}) == ["a.b: expected 1, got 2"]


def test_reports_missing_and_unexpected_keys():
    assert json_diff({"a": 1}, {"b": 2}) == ["a: missing", "b: unexpected, got 2"]


def test_reports_list_items_by_index_and_length_changes():
    assert json_diff({"l": [1, 2]}, {"l": [1, 3, 4]}) == ["l[1]: expected 2, got 3", "l[2]: unexpected, got 4"]


def test_treats_an_integer_and_a_string_as_different():
    assert json_diff({"a": 0}, {"a": "0"}) == ["a: expected 0, got '0'"]
