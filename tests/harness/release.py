"""Release facts for the packs: the tag, the asset name, the release notes, and which packs need a release."""

import re
from collections.abc import Callable
from dataclasses import dataclass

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


RELEASE = "release"
UP_TO_DATE = "up to date"
CHANGED_WITHOUT_VERSION_INCREASE = "changed without a version increase"


@dataclass(frozen=True)
class ReleaseDecision:
    pack: str
    tag: str
    action: str  # RELEASE, UP_TO_DATE or CHANGED_WITHOUT_VERSION_INCREASE

    def message(self) -> str:
        if self.action == RELEASE:
            return f"{self.pack}: release {self.tag} (no tag yet)"
        if self.action == CHANGED_WITHOUT_VERSION_INCREASE:
            return (
                f"{self.pack}: packs/{self.pack}/ changed after {self.tag}, but the version did not increase, so no "
                f"release. To release the change, increase the version in packs/{self.pack}/package.json and add its "
                "release notes to the pack README."
            )
        return f"{self.pack}: {self.tag} is released and packs/{self.pack}/ has not changed"


def plan_releases(packs, existing_tags: set[str], changed_since_tag: Callable[[str, str], bool]) -> list[ReleaseDecision]:
    """Decide, for each pack, whether its current version needs a release.

    A pack is released when the tag of its current version does not exist. When the tag exists,
    changed_since_tag(tag, pack name) tells whether the pack folder changed after that tag.
    """
    decisions = []
    for pack in packs:
        tag = release_tag(pack)
        if tag not in existing_tags:
            action = RELEASE
        elif changed_since_tag(tag, pack.name):
            action = CHANGED_WITHOUT_VERSION_INCREASE
        else:
            action = UP_TO_DATE
        decisions.append(ReleaseDecision(pack.name, tag, action))
    return decisions
