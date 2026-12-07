---
name: clean-architecture
description: Made Tech clean architecture (use cases, domain, gateways, fake gateways, ATDD) applied to this repository's Python test harness and tooling in tests/ and scripts/. Use when you write, change, review or plan Python code in this repository — a new harness module, a Cribl REST client, a schema validator, a case loader, a script — or when you decide how to test it. Not for the Cribl pipeline YAML in pack/.
---

# Clean architecture for this repository

The upstream documents are in [docs/](docs/). [docs/SOURCE.md](docs/SOURCE.md) gives the upstream commit. `scripts/sync_skills.sh` refreshes them. Read the document that matches the task before you write code.

## Vocabulary

| Term | Meaning here | Document |
|---|---|---|
| Use Case | One class, one `execute`, simple data in and out. Example: `ValidateOcsfEvent`, `RunCaseThroughPack`. | [docs/use_case.md](docs/use_case.md) |
| Domain | Objects with behaviour that is true for every use case. Example: an OCSF event, a test case. | [docs/domain.md](docs/domain.md) |
| Gateway | One IO source. Example: Cribl REST API, the OCSF schema file, the `tests/cases/<pack>/` folders. | [docs/gateway.md](docs/gateway.md) |
| Fake gateway | An in-memory gateway with the same interface, for unit tests. | [docs/learn/basics/fake-gateways.md](docs/learn/basics/fake-gateways.md) |

## Rules

1. Start with a failing acceptance test at the use-case boundary. In this repository the golden cases in `tests/cases/<pack>/` are the acceptance tests for each pack. See [docs/learn/basics/start-with-acceptance.md](docs/learn/basics/start-with-acceptance.md) and [docs/learn/ATDD.md](docs/learn/ATDD.md).
2. Watch each new test fail for the correct reason before you write the code. See [docs/learn/basics/tdd-everything.md](docs/learn/basics/tdd-everything.md).
3. One use case per file. Name it for the intent (`InstallPack`), never `*Manager` or `*Helper`. See [docs/learn/basics/use-cases-organise.md](docs/learn/basics/use-cases-organise.md).
4. Constructors take collaborators (gateways) only. Request data goes to `execute`. See [docs/learn/basics/constructors-for-collaborators.md](docs/learn/basics/constructors-for-collaborators.md).
5. A use case returns plain data (dict or dataclass), never a domain object. Expected failures are values in an `errors` list. See [docs/learn/basics/do-not-leak-your-internals.md](docs/learn/basics/do-not-leak-your-internals.md).
6. A gateway reads into domain objects and writes from domain objects. One gateway per IO source. See [docs/learn/basics/gateway-101.md](docs/learn/basics/gateway-101.md).
7. Unit tests use fake gateways, not a mocking library. Three or more doubles in one test means the class has too many responsibilities.
8. Name tests for the behaviour: `test_rejects_event_with_wrong_type_uid`, not `test_execute`.
9. Keep wiring in one place. Tests and production code share the same factories. See [docs/learn/intermediate/keep-your-wiring-DRY.md](docs/learn/intermediate/keep-your-wiring-DRY.md).
10. Practicality: a small script with no branching logic does not need use cases and gateways. See [docs/learn/practicality.md](docs/learn/practicality.md).

## Not applicable here

- The Ruby and Kotlin examples. Use Python.
- More than one bounded context.
- Presenters for a UI. The delivery mechanisms here are pytest and `make`.
