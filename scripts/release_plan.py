"""Decide which packs need a release on this commit, and print why.

Usage: uv run python scripts/release_plan.py [--github-output <file>]

A pack needs a release when the tag <pack>-v<version> of its package.json version does not exist.
When the tag exists but packs/<pack>/ changed after it, the script prints a GitHub Actions warning:
the change is not released until the version increases.

With --github-output, appends "packs=<names separated by spaces>" to that file ($GITHUB_OUTPUT).
The release job in .github/workflows/test.yml uses this script. It needs the full Git history and the
tags (actions/checkout with fetch-depth: 0).
"""

import argparse
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from tests.harness import config  # noqa: E402
from tests.harness.release import CHANGED_WITHOUT_VERSION_INCREASE, RELEASE, plan_releases  # noqa: E402


def _git(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=config.REPO_ROOT, capture_output=True, text=True)


def existing_tags() -> set[str]:
    result = _git("tag", "--list")
    if result.returncode != 0:
        sys.exit(f"release_plan: git tag --list failed: {result.stderr.strip()}")
    return set(result.stdout.split())


def changed_since_tag(tag: str, pack_name: str) -> bool:
    """True when packs/<pack_name>/ differs between the tag and HEAD."""
    result = _git("diff", "--quiet", tag, "HEAD", "--", f"packs/{pack_name}")
    if result.returncode not in (0, 1):
        sys.exit(f"release_plan: git diff against {tag} failed: {result.stderr.strip()}")
    return result.returncode == 1


parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
parser.add_argument("--github-output", type=Path, help="append packs=<names> to this file")
args = parser.parse_args()

decisions = plan_releases(config.PACKS, existing_tags(), changed_since_tag)
for decision in decisions:
    prefix = "::warning::" if decision.action == CHANGED_WITHOUT_VERSION_INCREASE else ""
    print(prefix + decision.message())

to_release = " ".join(d.pack for d in decisions if d.action == RELEASE)
if args.github_output:
    with args.github_output.open("a") as output:
        output.write(f"packs={to_release}\n")
