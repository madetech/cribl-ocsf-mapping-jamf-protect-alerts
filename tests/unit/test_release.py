from pathlib import Path

import pytest

from tests.harness.config import Pack
from tests.harness.release import MissingReleaseNotes, asset_name, release_notes, release_tag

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
