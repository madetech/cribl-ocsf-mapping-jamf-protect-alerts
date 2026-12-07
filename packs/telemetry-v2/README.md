# Jamf Protect Telemetry V2 to OCSF

## About this pack

This pack maps Jamf Protect **Telemetry V2** events to OCSF 1.10.0. Telemetry V2 events are Apple Endpoint Security (ES) messages from macOS, plus Jamf's own collection events.

| Event types | OCSF class |
|---|---|
| `exec` | Process Activity (1007) |
| `mount`, `unmount` | File System Activity (1001) |
| `btm-launch-item-remove` | Scheduled Job Activity (1006) |
| `od-create-user`, `od-modify-password`, `od-attribute-set` | Account Change (3001) |
| `od-group-add` | Group Management (3006) |
| `bios_uefi`, `system_performance` | Device Inventory Info (5001) |
| `file_collection`, `log_collection` | Live Evidence Info (5040) |
| `fork`, `exit`, `setuid` | Process Activity (1007) |
| `create`, `rename`, `unlink` | File System Activity (1001) |
| `btm-launch-item-add` | Scheduled Job Activity (1006) |
| `authentication`, `login-login`, `login-logout`, `openssh-login`, `screensharing-attach` | Authentication (3002) |
| `xp-malware-detected`, `xp-malware-remediated` | Detection Finding (2004) |
| `tcc-modify`, `profile-add` | Device Config State Change (5019) |

The first 12 types are checked against real events. The last 16 are checked only against synthetic events built from Apple's Endpoint Security definitions; see `tests/cases/telemetry-v2/VALIDATION.md` in the source repository.

- Events with another `event_type_name` pass through unchanged with `jamf_ocsf_unsupported: true`.
- The pack has no sources, destinations or event breaking.
- Start with the `jamf_tv2_dispatch` pipeline. It lists the supported event types and the pipeline for each one.

## Deployment

1. Install the pack.
2. Create a route with a filter that selects Jamf Protect Telemetry V2 events. Set its pipeline to `pack:cc-jamf-protect-telemetry-v2-ocsf`.
3. Make sure each event has one telemetry JSON document in `_raw`.

Do not send Jamf Protect alerts or unified logs to this pack. Use `cc-jamf-protect-alerts-ocsf` for alerts.

## Release notes

### Version 0.1.0 - 2026-12-07

- First version: 28 Telemetry V2 event types. 12 are checked against real events; 16 are checked only against synthetic events.

## Contributing

See the source repository README for the test suite. The mapping rules are in `tests/cases/telemetry-v2/README.md`.

## License

MIT. See LICENSE.
