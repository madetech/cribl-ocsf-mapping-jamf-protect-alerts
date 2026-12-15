from pathlib import Path

import pytest

from tests.harness.config import Pack
from tests.harness.release import (
    CHANGED_WITHOUT_VERSION_INCREASE,
    RELEASE,
    UP_TO_DATE,
    MissingReleaseNotes,
    asset_name,
    plan_releases,
    release_notes,
    release_tag,
)

README = """# Example pack

## Release notes

### Version 0.2.0 - 2026-12-07

- Adds the second thing.
- Adds the third thing.

### Version 0.1.0 - 2026-12-01

- First version.

## License

MIT.
"""


def test_tag_and_asset_name_come_from_the_pack_name_id_and_version():
    pack = Pack("telemetry-v2", Path("packs/telemetry-v2"), "cc-jamf-protect-telemetry-v2-ocsf", "0.2.0", Path("cases"))

    assert release_tag(pack) == "telemetry-v2-v0.2.0"
    assert asset_name(pack) == "cc-jamf-protect-telemetry-v2-ocsf-0.2.0.crbl"


def test_notes_are_the_version_section_up_to_the_next_version():
    assert release_notes(README, "0.2.0") == "- Adds the second thing.\n- Adds the third thing.\n"


def test_notes_of_the_last_version_stop_at_the_next_level_two_heading():
    assert release_notes(README, "0.1.0") == "- First version.\n"


def test_notes_of_a_section_at_the_end_of_the_file_stop_at_the_end():
    assert release_notes("### Version 1.0.0\n\n- Last.\n", "1.0.0") == "- Last.\n"


def test_a_version_that_only_starts_the_same_does_not_match():
    with pytest.raises(MissingReleaseNotes, match="### Version 0.2"):
        release_notes(README, "0.2")


def test_a_missing_section_fails_with_a_message_that_names_the_version():
    with pytest.raises(MissingReleaseNotes, match="no '### Version 0.3.0' section"):
        release_notes(README, "0.3.0")


def test_an_empty_section_fails():
    with pytest.raises(MissingReleaseNotes, match="is empty"):
        release_notes("### Version 0.3.0\n\n### Version 0.2.0\n\n- x\n", "0.3.0")


def _pack(name, version):
    return Pack(name, Path(f"packs/{name}"), f"cc-{name}", version, Path("cases"))


def test_a_pack_whose_version_has_no_tag_is_released():
    decisions = plan_releases([_pack("alerts", "0.8.0")], {"alerts-v0.7.0"}, lambda tag, pack: True)

    assert [(d.pack, d.tag, d.action) for d in decisions] == [("alerts", "alerts-v0.8.0", RELEASE)]


def test_a_released_pack_that_did_not_change_is_up_to_date():
    decisions = plan_releases([_pack("alerts", "0.7.0")], {"alerts-v0.7.0"}, lambda tag, pack: False)

    assert decisions[0].action == UP_TO_DATE


def test_a_released_pack_that_changed_without_a_version_increase_gets_a_warning():
    asked = []
    decisions = plan_releases([_pack("alerts", "0.7.0")], {"alerts-v0.7.0"}, lambda tag, pack: asked.append((tag, pack)) or True)

    assert decisions[0].action == CHANGED_WITHOUT_VERSION_INCREASE
    assert asked == [("alerts-v0.7.0", "alerts")]
    assert "increase the version in packs/alerts/package.json" in decisions[0].message()


def test_each_pack_gets_its_own_decision():
    packs = [_pack("alerts", "0.7.0"), _pack("unified-logs", "0.1.0")]

    decisions = plan_releases(packs, {"alerts-v0.7.0"}, lambda tag, pack: False)

    assert [(d.pack, d.action) for d in decisions] == [("alerts", UP_TO_DATE), ("unified-logs", RELEASE)]
