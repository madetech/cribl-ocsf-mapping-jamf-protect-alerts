# Jamf Protect Telemetry V2 golden cases (planned)

Golden cases for the planned pack `cc-jamf-protect-telemetry-v2-ocsf` (`packs/telemetry-v2/`).

Put each case in `tests/cases/telemetry-v2/<event type>/<prefix>-<name>/` with `input.json` (the event) and `expected.json` (the exact OCSF output). Add a `README.md` per event type with the mapping rules, as in `tests/cases/alerts/`.

| Prefix | Input |
|---|---|
| `real-` | A sanitised event from a real Jamf environment |
| `jamf-sample-` | Jamf's published sample from `reference/jamfprotect/` |
| `synthetic-` | Written for this repository; list its assumptions in a `VALIDATION.md` here |

Jamf publishes no Telemetry V2 samples. `reference/jamfprotect/telemetry/` holds the **legacy** telemetry format (BSM audit events, `AUE_*`), which is different. Real, sanitised Telemetry V2 events are needed before the pack starts.

A static test fails if this folder has cases before `packs/telemetry-v2/package.json` exists.
