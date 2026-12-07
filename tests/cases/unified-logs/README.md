# Jamf Protect unified logs golden cases (planned)

Golden cases for the planned pack `cc-jamf-protect-unified-logs-ocsf` (`packs/unified-logs/`).

Put each case in `tests/cases/unified-logs/<event type>/<prefix>-<name>/` with `input.json` (the event) and `expected.json` (the exact OCSF output). Add a `README.md` per event type with the mapping rules, as in `tests/cases/alerts/`.

| Prefix | Input |
|---|---|
| `real-` | A sanitised event from a real Jamf environment |
| `jamf-sample-` | Jamf's published sample from `reference/jamfprotect/` |
| `synthetic-` | Written for this repository; list its assumptions in a `VALIDATION.md` here |

Jamf publishes no unified log samples. Real, sanitised events, and the names of the filters in use, are needed before the pack starts.

A static test fails if this folder has cases before `packs/unified-logs/package.json` exists.
