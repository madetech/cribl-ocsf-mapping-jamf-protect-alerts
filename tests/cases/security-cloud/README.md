# Jamf web protection golden cases (planned)

Golden cases for the planned pack `cc-jamf-protect-web-protection-ocsf` (`packs/web-protection/`).

Put each case in `tests/cases/web-protection/<event type>/<prefix>-<name>/` with `input.json` (the event) and `expected.json` (the exact OCSF output). Add a `README.md` per event type with the mapping rules, as in `tests/cases/alerts/`.

| Prefix | Input |
|---|---|
| `real-` | A sanitised event from a real Jamf environment |
| `jamf-sample-` | Jamf's published sample from `reference/jamfprotect/` |
| `synthetic-` | Written for this repository; list its assumptions in a `VALIDATION.md` here |

`reference/jamfprotect/web_protection/samples/` holds Jamf's two published samples (schema 1.0, 2020). They can be the first `jamf-sample-` cases. Real, sanitised events are needed to confirm the current format. The device fields include iOS, so the device mapping differs from the macOS-only packs.

A static test fails if this folder has cases before `packs/web-protection/package.json` exists.
