# Jamf Protect Telemetry V2 to OCSF (planned)

This folder is a placeholder. The pack does not exist yet.

- Pack ID: `cc-jamf-protect-telemetry-v2-ocsf`
- Source data: Jamf Protect Telemetry V2: Endpoint Security events from macOS (for example process exec and fork, file create and rename, authentication, login, XProtect, launch items, mounts).
- Likely OCSF classes: Several OCSF classes, one per event type: for example Process Activity (1007), File System Activity (1001), Authentication (3002), Account Change (3001).

## Before the pack starts

- Jamf publishes no Telemetry V2 samples. `reference/jamfprotect/telemetry/` holds the **legacy** telemetry format (BSM audit events, `AUE_*`), which is different. Real, sanitised Telemetry V2 events are needed before the pack starts.
- The OCSF validator checks only Detection Finding (2004) today. Switch it to the full OCSF 1.10.0 export before the first case of another class.

## To create the pack

1. Add `package.json` (`"name": "cc-jamf-protect-telemetry-v2-ocsf"`). The test harness treats `packs/telemetry-v2/` as a pack as soon as `package.json` exists, and then needs at least one golden case in `tests/cases/telemetry-v2/`.
2. Add `default/pipelines/route.yml` and a dispatcher pipeline with one Chain per event type, like `packs/alerts/`.
3. Each pack is self-contained: a Chain can target only pipelines of the same pack. Copy shared pipelines from `packs/alerts/` where needed.
4. Run `make pack-samples` and `make test`.
