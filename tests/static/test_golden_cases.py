import pytest

from tests.harness import config, wiring
from tests.harness.pack_samples import sample_files
from tests.harness.validate_ocsf_event import describe_errors

CASES = wiring.all_cases()


@pytest.mark.parametrize("pack", config.PACKS, ids=lambda p: p.name)
def test_every_pack_has_golden_cases(pack):
    assert wiring.case_gateway(pack).all(), f"no cases in {pack.cases_dir.relative_to(config.REPO_ROOT)}"


def test_every_case_folder_belongs_to_a_pack():
    # tests/cases/<name>/ may hold only a README until packs/<name>/package.json exists.
    folders_with_cases = {p.parents[2].name for p in config.CASES_ROOT.glob("*/*/*/input.json")}

    assert folders_with_cases - {pack.name for pack in config.PACKS} == set()


@pytest.mark.parametrize("case", CASES, ids=lambda c: c.id)
def test_expected_output_is_valid_ocsf(case):
    invalid = {
        index: describe_errors(errors)
        for index, event in enumerate(case.expected_events)
        if (errors := wiring.validate_ocsf_event().execute(event)["errors"])
    }

    assert invalid == {}, "expected.json is not valid OCSF:\n  " + "\n  ".join(f"event {i}: {e}" for i, e in invalid.items())


@pytest.mark.parametrize("case", CASES, ids=lambda c: c.id)
def test_input_is_filed_under_its_event_type(case):
    assert case.source_event_type == case.event_type


@pytest.mark.parametrize("pack", config.PACKS, ids=lambda p: p.name)
def test_pack_samples_match_the_golden_cases(pack):
    stale = [
        relative
        for relative, text in sample_files(wiring.case_gateway(pack).all()).items()
        if not (pack.dir / relative).exists() or (pack.dir / relative).read_text() != text
    ]

    assert stale == [], "run `make pack-samples`"


PROVENANCE_PREFIXES = ("real-", "jamf-sample-", "synthetic-")


@pytest.mark.parametrize("case", CASES, ids=lambda c: c.id)
def test_case_name_states_where_the_input_came_from(case):
    # real-: a sanitised alert from a real Jamf Protect environment.
    # jamf-sample-: Jamf's published sample (reference/jamfprotect/alerts/samples/).
    # synthetic-: written for this repository; not yet checked against a real alert (see VALIDATION.md).
    assert case.name.startswith(PROVENANCE_PREFIXES)
