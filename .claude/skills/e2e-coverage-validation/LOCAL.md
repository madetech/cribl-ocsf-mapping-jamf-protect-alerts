# Project facts for e2e-coverage-validation

This file gives the project facts for the `<fill in>` markers in `SKILL.md`. `scripts/sync_skills.sh` does not write this file. This project has no front end. Skip every front-end and UI phase.

## The oracle

- OCSF 1.10.0 Detection Finding schema: `reference/ocsf/1.10.0/detection_finding.host.json`.
- Jamf Protect alert schemas: `reference/jamfprotect/alerts/schemas/`.
- `CLAUDE.md` stack rules, and the `clean-architecture` and `decent-architecture` skills for test shape.

## Where the tests live

- **Golden cases (end-to-end):** `tests/cases/<pack>/<eventType>/<case>/input.json` + `expected.json`. `tests/integration/test_pack_output.py` runs every case through the real pack in a local Cribl container. CI and `make test` run them.
- **Static:** `tests/static/`. These tests check the pack structure and check that every `expected.json` is valid OCSF. They need no Docker. `make test-static` runs them.
- **Unit:** `tests/unit/`. pytest with in-memory fakes. No mocking framework for gateways.

## What a "feature" decomposes into

```
{ Jamf eventType }
   → { dispatcher Chain filter in packs/<pack>/default/pipelines/<dispatcher>/conf.yml (alerts: jamf_protect_dispatch) }
      → { event pipeline jamf_<eventType>_to_ocsf_<class_uid> + the common pipelines it chains to }
         × { each Eval row: every branch in the expression (?:, ??, includes, lookups), every enum value it can output }
            × { input shape variants: wrapped in {caid, certid, input} or not; optional fields missing, null or empty }
```

Each leaf maps to an expected golden case.

## The assertion oracle

- A strong assertion is the full-output equality with `expected.json` plus OCSF schema validation of the output.
- A case that only checks the event was not dropped is weak.
