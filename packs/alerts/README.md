# Jamf Protect alerts to OCSF

## About this pack

This pack maps Jamf Protect alerts to OCSF 1.10.0 Detection Finding (2004).

- Supported Jamf `eventType` values: all 11 types in Jamf's published samples: `auth-mount`, `GPProcessEvent`, `GPFSEvent`, `GPPreventedExecutionEvent`, `GPThreatMatchExecEvent`, `GPUSBEvent`, `GPGatekeeperEvent`, `GPUnifiedLogEvent`, `GPDownloadEvent`, `GPScreenshotEvent`, `GPClickEvent`.
- Checked against real alerts: `auth-mount`, `GPProcessEvent`, `GPFSEvent`. The other types are checked only against Jamf's 2023 samples and synthetic alerts.
- MITRE ATT&CK IDs in the alert tags become `finding_info.attacks` (ATT&CK Enterprise v18.1).
- Alerts with another `eventType`, and events that are not JSON, pass through unchanged with `jamf_ocsf_unsupported: true` and `jamf_ocsf_unsupported_reason`: `invalid_json` when `_raw` is not JSON (for example an event that the source event breaker cut), else `unsupported_event_type`.
- The pack accepts the alert JSON with or without the Jamf forwarding envelope (`{caid, certid, input, ...}`).
- The pack has no sources, destinations or event breaking.

Start with the `jamf_protect_dispatch` pipeline. It lists the supported event types and the pipeline for each one.

## Deployment

1. Install the pack.
2. Create a route with a filter that selects Jamf Protect alerts. Set its pipeline to `pack:cc-jamf-protect-alerts-ocsf`.
3. Make sure each event has one alert JSON document in `_raw`.

**Warning:** set **Max event bytes** on the source event breaker above your largest event, for example 1048576. The Cribl default is 51,200 bytes. A larger event arrives cut into pieces; each piece is not JSON, so the pack passes it through with `jamf_ocsf_unsupported_reason: invalid_json`, and the output has more events than the input.

The output event contains only OCSF fields. `_time` is set from the OCSF `time`.

## Release notes

### Version 0.7.0 - 2026-12-11

- Unsupported events have a new field `jamf_ocsf_unsupported_reason`: `invalid_json` when `_raw` is not JSON (for example an event that the source event breaker cut at its Max event bytes), else `unsupported_event_type`.
- No mapping changes.

### Version 0.6.1 - 2026-12-09

- Installs on Cribl 4.19.2 and newer (was 4.21.0). The tests run on Cribl 4.19.2 and 4.21.0.
- No mapping changes.

### Version 0.6.0 - 2026-12-07

- New pack ID: `cc-jamf-protect-alerts-ocsf` (was `cc-jamf-protect-ocsf`). The repository will also hold packs for Jamf Protect Telemetry V2, unified logs and web protection.
- A Cribl that has `cc-jamf-protect-ocsf` installed sees this version as a different pack. Install this pack, change your routes to `pack:cc-jamf-protect-alerts-ocsf`, then remove `cc-jamf-protect-ocsf`.
- No mapping changes.

### Version 0.5.0 - 2026-12-04

- `GPUSBEvent`, `GPGatekeeperEvent`, `GPUnifiedLogEvent`, `GPDownloadEvent`, `GPScreenshotEvent` and `GPClickEvent` alerts to Detection Finding (2004).
- Validly signed target files get a signature with the Team ID. Download and screenshot evidence has the file owner.
- `message` falls back to the analytic name, and `finding_info.desc` and `analytic.version` are left out, when Jamf leaves them empty.

### Version 0.4.0 - 2026-12-04

- `GPPreventedExecutionEvent` and `GPThreatMatchExecEvent` alerts to Detection Finding (2004). Threat signatures fill `malware`.
- Signatures get `developer_uid` from the Team ID. Hashes are left out when Jamf gives none.
- Mappings for these two types are checked only against synthetic alerts and Jamf's 2023 samples.

### Version 0.3.0 - 2026-12-04

- `GPFSEvent` alerts to Detection Finding (2004), with the target file as `evidences[0].file`.

### Version 0.2.0 - 2026-12-04

- `GPProcessEvent` alerts to Detection Finding (2004).
- `finding_info.attacks` from MITRE ATT&CK IDs in the alert tags.
- Full parent process in `evidences[0].process.parent_process` when the parent is in the alert.
- Alerts without a `Prevented` action: action Allowed, disposition Logged.
- `finding_info.types` tags in alphabetical order. `time` rounded down to whole milliseconds.

### Version 0.1.0 - 2026-12-04

- First version: `auth-mount` alerts to Detection Finding (2004).

## Contributing

See the source repository README for the test suite and the steps to add an event type.

## License

MIT. See LICENSE.

MITRE ATT&CK® data in `default/vars.yml`: © The MITRE Corporation. This work is reproduced and distributed with the permission of The MITRE Corporation.
