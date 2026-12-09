"""Release facts for one pack: the tag, the asset name and the release notes from the pack README."""

import re

from tests.harness.config import Pack


class MissingReleaseNotes(ValueError):
    pass


def release_tag(pack: Pack) -> str:
    """The Git tag for the pack's current version, for example telemetry-v2-v0.2.0."""
    return f"{pack.name}-v{pack.version}"


def asset_name(pack: Pack) -> str:
    """The .crbl file name that scripts/build_pack.py writes to dist/."""
    return f"{pack.id}-{pack.version}.crbl"


def release_notes(readme: str, version: str) -> str:
    """The body of the '### Version <version>' section of a pack README, up to the next heading.

    Raises MissingReleaseNotes when the section is missing or empty, so that no release goes out without notes.
    """
    lines = readme.splitlines()
    heading = re.compile(rf"^### Version {re.escape(version)}(\s|$)")
    start = next((i for i, line in enumerate(lines) if heading.match(line)), None)
    if start is None:
        raise MissingReleaseNotes(f"the pack README has no '### Version {version}' section. Add release notes before you release.")
    end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("#")), len(lines))
    body = "\n".join(lines[start + 1 : end]).strip()
    if not body:
        raise MissingReleaseNotes(f"the '### Version {version}' section of the pack README is empty. Add release notes before you release.")
    return body + "\n"
