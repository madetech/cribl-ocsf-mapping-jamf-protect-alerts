---
name: decent-architecture
description: Selected rules from the DecentWebArchitecture specification that apply to this repository — dependency rule, repository layout, explicit composition, unit and guard tests, decision records, agent working rules, pitfalls, pinned build inputs. Use when you plan or review structure, tests, generated or fetched files, or dependency pinning in this repository. Not for web, mobile, IaC, maps or tenancy guidance.
---

# Decent architecture for this repository

WARNING: the documents in `docs/` are gitignored, because the upstream repository has no LICENSE file. If `docs/` is missing, run `scripts/sync_skills.sh` first.

[docs/SOURCE.md](docs/SOURCE.md) gives the upstream commit.

## Documents that apply

| Document | Use it for |
|---|---|
| [docs/01-principles.md](docs/01-principles.md) | The dependency rule. Entry point → use case → domain. Infrastructure implements ports. |
| [docs/02-repository-layout.md](docs/02-repository-layout.md) | Where code, tests, fakes and generated files go. |
| [docs/07-composition-and-entrypoints.md](docs/07-composition-and-entrypoints.md) | One composition root. Required constructor parameters. One `config` module reads environment variables. |
| [docs/11-testing-unit.md](docs/11-testing-unit.md) | In-memory fakes, one behaviour per test, exact assertions, see the test fail first. |
| [docs/12-testing-integration-and-guards.md](docs/12-testing-integration-and-guards.md) | Integration tests against the real Cribl container. Guard tests for structure rules. |
| [docs/20-decision-records.md](docs/20-decision-records.md) | How to record a decision such as the OCSF class choice or the dispatcher design. |
| [docs/21-agent-working-rules.md](docs/21-agent-working-rules.md) | Agent behaviour: no partial stops, never report green over red. |
| [docs/22-pitfalls-checklist.md](docs/22-pitfalls-checklist.md) | Review checklist before a commit. |
| [docs/24-glossary.md](docs/24-glossary.md) | Term definitions. |
| [docs/28-supply-chain-and-build-inputs.md](docs/28-supply-chain-and-build-inputs.md) | Pin versions and SHAs: Cribl image tag, OCSF schema version, Jamf sample commit, Python dependencies. |

## How the rules map to this repository

- Generated files (`dist/*.crbl`, `docs/mapping/`) come from a script, are gitignored, and are built again before each test run.
- Fetched reference files (`reference/`) are pinned inputs, not generated output. They are committed, and only `scripts/fetch_reference.sh` changes them.
- A set that a test enumerates comes from a growing source: the `packs/*/package.json` files, the `tests/cases/<pack>/` folders and the dispatcher Chain list, not a list written by hand in the test.

## Not applicable here

Documents 03–06, 08–10, 13–19, 23, 25–27 and 29–35: web API, front end, mobile, persistence, IaC, CI/CD for apps, tenancy, maps.
