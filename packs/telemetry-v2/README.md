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
| `lw-session-*`, `openssh-logout`, `screensharing-detach`, `su` | Authentication (3002) |
| `sudo`, `authorization-petition`, `authorization-judgement` | Authorize Session (3003) |
| `setgid`, `seteuid`, `setegid`, `setreuid`, `setregid`, `cs-invalidated`, `get-task*`, `remote-thread-create`, `trace`, `proc-suspend-resume`, `signal`, `pty-grant`, `pty-close`, `chroot`, `xpc-connect`, `uipc-bind`, `uipc-connect` | Process Activity (1007) |
| `od-group-remove`, `od-group-set`, `od-create-group`, `od-delete-group` | Group Management (3006) |
| `od-disable-user`, `od-enable-user`, `od-delete-user`, `od-attribute-value-add`, `od-attribute-value-remove` | Account Change (3001) |
| `profile-remove`, `gatekeeper-user-override`, `settime` | Device Config State Change (5019) |
| `kextload`, `kextunload` | Kernel Extension Activity (1002) |
| `write`, `truncate`, `link`, `copyfile`, `clone`, `setmode`, `setowner`, `setacl`, `setflags`, `setextattr`, `deleteextattr`, `exchangedata`, `remount` | File System Activity (1001) |
| Every `<type>_summary` (for example `exec_summary`, `sudo_summary`, `system_performance_summary`), also for types that the pack does not map | Base Event (0), activity Other (99) with `activity_name` = the summary name, and `count`, `start_time` and `end_time` |

12 types are checked against real events. The other 73 are checked only against synthetic events built from Apple's Endpoint Security definitions. Summary events are checked against 7 real summary types and 4 synthetic summary shapes, and the tests run a summary of every type through the pack; see `tests/cases/telemetry-v2/VALIDATION.md` in the source repository.

- Events with another `event_type_name`, and events that are not JSON, pass through unchanged with `jamf_ocsf_unsupported: true` and `jamf_ocsf_unsupported_reason`: `invalid_json` when `_raw` is not JSON (for example an event that the source event breaker cut), else `unsupported_event_type`.
- The pack has no sources, destinations or event breaking.
- Start with the `jamf_tv2_dispatch` pipeline. It lists the supported event types and the pipeline for each one.

## Deployment

1. Install the pack.
2. Create a route with a filter that selects Jamf Protect Telemetry V2 events. Set its pipeline to `pack:cc-jamf-protect-telemetry-v2-ocsf`.
3. Make sure each event has one telemetry JSON document in `_raw`.

**Warning:** `file_collection` events hold a whole file, and a real event was 74 KB. Set **Max event bytes** on the source event breaker above your largest event, for example 1048576. The Cribl default is 51,200 bytes. A larger event arrives cut into pieces; each piece is not JSON, so the pack passes it through with `jamf_ocsf_unsupported_reason: invalid_json`, and the output has more events than the input.

Do not send Jamf Protect alerts or unified logs to this pack. Use `cc-jamf-protect-alerts-ocsf` for alerts.

## Release notes

### Version 0.4.1 - 2026-12-16

- `login-login` and `login-logout`: `service.name` is now `login` (was `loginwindow`). Apple sends these events for a login through `/usr/bin/login`, for example a new Terminal window, not for the login window. Login window sessions are the `lw-session-*` types, with `service.name` `loginwindow`.

### Version 0.4.0 - 2026-12-14

- Every summary event type (`<type>_summary`, `event_type` = the type number + 10000) maps to Base Event (0). Before, only `exec_summary` mapped, and other summaries were unsupported. New real types: `authentication_summary`, `sudo_summary`, `od-group-set_summary`, `tcc-modify_summary`, `system_performance_summary`, `log_collection_summary`.
- **Change for `exec_summary`:** `activity_name` is now `exec_summary` (was "Exec Summary"), the summary is in `unmapped.summary` (was `unmapped.exec_summary`), and the message shows text values without quotes. Change searches and rules that use the old names.
- A summary with a missing or wrong-type field still gives valid OCSF: the field is left out.

### Version 0.3.0 - 2026-12-11

- New event type `exec_summary` (Jamf event 10009): a count of exec events with the same key values (for example signing IDs) in a time window. It maps to Base Event (0) with `count`, `start_time`, `end_time`, and `metadata.correlation_uid` = the last exec message. It has no process ID, so it cannot be a valid Process Activity. Checked against a real event.
- `file_collection`: a second real case, with a plain-text diagnostic report in `contents`. The mapping does not change: `contents` was already copied as text.
- Unsupported events have a new field `jamf_ocsf_unsupported_reason`: `invalid_json` when `_raw` is not JSON (for example an event that the source event breaker cut at its Max event bytes), else `unsupported_event_type`.
- Deployment: set the source event breaker's Max event bytes above the largest event. The Cribl default (51,200 bytes) cuts large `file_collection` events.
- The pack now has 86 event types.

### Version 0.2.1 - 2026-12-09

- Installs on Cribl 4.19.2 and newer (was 4.21.0). The tests run on Cribl 4.19.2 and 4.21.0.
- No mapping changes.

### Version 0.2.0 - 2026-12-07

- Adds 57 security-relevant Endpoint Security event types: sessions, privilege use, Open Directory, configuration and security controls, kernel extensions, process tampering, file changes and communication between processes. All 57 are checked only against synthetic events.
- The pack now has 85 event types.

### Version 0.1.0 - 2026-12-07

- First version: 28 Telemetry V2 event types. 12 are checked against real events; 16 are checked only against synthetic events.

## Contributing

See the source repository README for the test suite. The mapping rules are in `tests/cases/telemetry-v2/README.md`.

## License

MIT. See LICENSE.
