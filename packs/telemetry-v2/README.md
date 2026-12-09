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

The first 12 types are checked against real events. The other 73 are checked only against synthetic events built from Apple's Endpoint Security definitions; see `tests/cases/telemetry-v2/VALIDATION.md` in the source repository.

- Events with another `event_type_name` pass through unchanged with `jamf_ocsf_unsupported: true`.
- The pack has no sources, destinations or event breaking.
- Start with the `jamf_tv2_dispatch` pipeline. It lists the supported event types and the pipeline for each one.

## Deployment

1. Install the pack.
2. Create a route with a filter that selects Jamf Protect Telemetry V2 events. Set its pipeline to `pack:cc-jamf-protect-telemetry-v2-ocsf`.
3. Make sure each event has one telemetry JSON document in `_raw`.

Do not send Jamf Protect alerts or unified logs to this pack. Use `cc-jamf-protect-alerts-ocsf` for alerts.

## Release notes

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
