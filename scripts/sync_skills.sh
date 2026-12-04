#!/usr/bin/env bash
# Sync the vendored Claude Code skills in .claude/skills/ from their upstream repositories.
#
# - Each upstream repository is pinned to a full commit SHA below.
# - Upstream files are copied verbatim. Project-specific facts live in LOCAL.md (or a
#   project-written SKILL.md) inside each skill folder. This script never writes those files.
# - Run it again with the same SHAs and the committed tree does not change.
#
# Usage: scripts/sync_skills.sh
set -euo pipefail

CAR_REPO="https://github.com/paulmorrishill/ClaudeAnnoyanceReduction.git"
CAR_SHA="964c7182109c60908bf9f9b67340ba3e9b4b61c0"

CA_REPO="https://github.com/madetech/clean-architecture.git"
CA_SHA="a14e746c165c3eb5cb01a5eb819f6de9b288ccf9"

DWA_REPO="https://github.com/paulmorrishill/DecentWebArchitecture.git"
DWA_SHA="dddccc4138e59134f92b2487865034011983e58d"

# Skills copied as-is from ClaudeAnnoyanceReduction/skills/.
CAR_SKILLS=(adversarial-bug-hunt e2e-coverage-validation problem-options)

# clean-architecture docs that apply to this repo (committed: Made Tech's own material).
CA_DOCS=(
  README.md use_case.md gateway.md domain.md bounded_contexts.md
  learn/the-mindset.md learn/ATDD.md learn/practicality.md
  learn/basics/start-with-acceptance.md learn/basics/fake-gateways.md
  learn/basics/use-cases-organise.md learn/basics/constructors-for-collaborators.md
  learn/basics/do-not-leak-your-internals.md learn/basics/tdd-everything.md
  learn/basics/gateway-101.md learn/basics/reliable-dependencies.md
  learn/basics/delivery-mechanism-101.md
  learn/intermediate/keep-your-wiring-DRY.md
)

# DecentWebArchitecture docs that apply to this repo. The upstream repository has no
# LICENSE file, so these copies are gitignored and only fetched locally.
DWA_DOCS=(
  01-principles.md 02-repository-layout.md 07-composition-and-entrypoints.md
  11-testing-unit.md 12-testing-integration-and-guards.md 20-decision-records.md
  21-agent-working-rules.md 22-pitfalls-checklist.md 24-glossary.md
  28-supply-chain-and-build-inputs.md
)

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SKILLS="$ROOT/.claude/skills"
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT

fetch() { # fetch <repo-url> <sha> <dir>
  git init -q "$3"
  git -C "$3" fetch -q --depth 1 "$1" "$2"
  git -C "$3" -c advice.detachedHead=false checkout -q FETCH_HEAD
}

write_source() { # write_source <dir> <repo-url> <sha> <licence> <path-in-repo>
  cat > "$1/SOURCE.md" <<EOF
# Source

- Upstream: ${2%.git}
- Path: \`$5\`
- Commit: \`$3\`
- Licence: $4
- Synced by: \`scripts/sync_skills.sh\` (do not edit upstream files here; put project facts in LOCAL.md)
EOF
}

echo "Fetching upstream repositories"
fetch "$CAR_REPO" "$CAR_SHA" "$WORK/car"
fetch "$CA_REPO" "$CA_SHA" "$WORK/ca"
fetch "$DWA_REPO" "$DWA_SHA" "$WORK/dwa"

for skill in "${CAR_SKILLS[@]}"; do
  dest="$SKILLS/$skill"
  echo "Syncing $skill"
  mkdir -p "$dest"
  # Remove only upstream-owned files, so LOCAL.md stays.
  find "$dest" -mindepth 1 -maxdepth 1 ! -name LOCAL.md -exec rm -rf {} +
  cp -R "$WORK/car/skills/$skill/." "$dest/"
  write_source "$dest" "$CAR_REPO" "$CAR_SHA" "MIT (Paul Morris Hill)" "skills/$skill"
  if [[ -f "$dest/LOCAL.md" ]]; then
    printf '\n## This repository\n\nRead [LOCAL.md](LOCAL.md) before you start. It gives the project facts for every `<fill in>` marker in this skill and its reference files.\n' >> "$dest/SKILL.md"
  fi
done

echo "Syncing clean-architecture docs"
dest="$SKILLS/clean-architecture/docs"
rm -rf "$dest"
for doc in "${CA_DOCS[@]}"; do
  mkdir -p "$dest/$(dirname "$doc")"
  cp "$WORK/ca/$doc" "$dest/$doc"
done
write_source "$dest" "$CA_REPO" "$CA_SHA" "No LICENSE file upstream; Made Tech material" "(selected docs)"

echo "Syncing decent-architecture docs (gitignored)"
dest="$SKILLS/decent-architecture/docs"
rm -rf "$dest"
mkdir -p "$dest"
for doc in "${DWA_DOCS[@]}"; do
  cp "$WORK/dwa/docs/$doc" "$dest/$doc"
done
write_source "$dest" "$DWA_REPO" "$DWA_SHA" "No LICENSE file upstream; not committed to this repository" "docs/ (selected)"

echo "Done. Review with: git status .claude/skills"
