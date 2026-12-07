# Source

- Upstream: https://github.com/jamf/jamfprotect
- Path: `json_samples_and_schemas/{alerts,telemetry,web_protection}/{samples,schemas}`
- Commit: `999823472492eab1f82bee26d0f4d7be773ca8a3`
- Licence: MIT (see LICENSE). Upstream states the material is provided as-is and is not supported by Jamf Support.
- Synced by: `scripts/fetch_reference.sh`

| Folder | Contents | Used by |
|---|---|---|
| `alerts/` | One sample and one JSON Schema per alert type (Protect 5.x, 2023). | `packs/alerts` (the `jamf-sample-` cases) |
| `telemetry/` | **Legacy** telemetry: BSM audit events (`AUE_*`, header/subject/return blocks). **Not Telemetry V2**, which uses Endpoint Security event types and a different format. | Reference only |
| `web_protection/` | Jamf Security Cloud data streams: `NetworkTrafficStream` (DNS and network traffic) and `ThreatEventsStream` (threat detections). Schema 1.0, 2020 samples, iOS devices. | Planned `packs/web-protection` |

Jamf publishes no Telemetry V2 or unified log samples. Real, sanitised samples go into `tests/cases/<source>/`.
