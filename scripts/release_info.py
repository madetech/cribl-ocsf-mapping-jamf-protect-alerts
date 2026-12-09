"""Print the release facts for one pack, and optionally write its release notes.

Usage: uv run python scripts/release_info.py <pack name> [--notes <file>]

Prints KEY=VALUE lines (pack, id, version, tag, asset) for GitHub Actions $GITHUB_OUTPUT.
With --notes, writes the '### Version <version>' section of packs/<pack>/README.md to <file>,
and exits with code 1 when that section is missing or empty.
The release workflow (.github/workflows/release.yml) uses this script.
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from tests.harness import config  # noqa: E402
from tests.harness.release import asset_name, release_notes, release_tag  # noqa: E402

parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
parser.add_argument("pack")
parser.add_argument("--notes", type=Path, help="write the release notes for the current version to this file")
args = parser.parse_args()

try:
    pack = config.pack(args.pack)
    if args.notes:
        args.notes.write_text(release_notes((pack.dir / "README.md").read_text(), pack.version))
except ValueError as error:  # an unknown pack name, or MissingReleaseNotes
    sys.exit(f"release_info: {error}")

print(f"pack={pack.name}")
print(f"id={pack.id}")
print(f"version={pack.version}")
print(f"tag={release_tag(pack)}")
print(f"asset={asset_name(pack)}")
