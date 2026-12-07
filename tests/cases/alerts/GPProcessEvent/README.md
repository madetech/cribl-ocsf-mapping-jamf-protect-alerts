# GPProcessEvent golden cases

Jamf Protect sends a `GPProcessEvent` alert when a process event (for example a process start) matches an analytic.

| Case | Input |
|---|---|
| `real-lockdown-service-unloaded` | A sanitised real alert (Protect 8.24) in the forwarding envelope. The custom analytic "Lockdown - Service Unloaded via launchctl" matched `launchctl unload -w /System/Library/LaunchDaemons/com.apple.smbd.plist`. The only action is `Report`. The input was sanitised to the test values in `expected.json`. |
| `synthetic-lockdown-service-unload-prevented` | **Synthetic** (see [../VALIDATION.md](../VALIDATION.md)). The real case with a `Prevented` action added. It tests action 2 Denied and disposition 2 Blocked on a process alert. |

`expected.json` is the exact OCSF 1.10.0 Detection Finding (2004) that the pack must output.

## Mapping rules

The rules common to every alert type are in [../auth-mount/README.md](../auth-mount/README.md). This table gives the rules for `GPProcessEvent` and the rules that this case added to the common set.

| OCSF field | Rule |
|---|---|
| `time` | `match.event.timestamp` × 1000, rounded down. GPProcessEvent timestamps have fractional seconds. |
| `action_id`, `disposition_id` | No `Prevented` action: 1 Allowed, 17 Logged. |
| `finding_info.types` | `eventType`, then the `match.tags` values in alphabetical order. |
| `finding_info.attacks` | One entry for each `match.tags` value that is a MITRE ATT&CK technique ID, looked up in ATT&CK v18.1: `tactic`, `technique` and, for a sub-technique, `sub_technique` (`uid` and `name`). A technique with more than one tactic gives one entry for each tactic. |
| `evidences[0].process` | The `related.processes` entry with `pid` = `match.event.pid` (GPProcessEvent has no `match.event.process`). |
| `evidences[0].process.parent_process` | The `related.processes` entry with `pid` = the process `ppid`, with the same fields as the process (uid, pid, name, cmd_line, created_time, user, file). Only `{pid}` when the parent is not in `related.processes`. |
| `evidences[0].data` | `custom_analytic` = `match.custom`; `exit_code` = process `exitCode`; `event_type` = `match.event.type`; `event_sub_type` = `match.event.subType`; `parent_ppid` = parent `ppid`; `signing_info` = process `appid`, `cdhash`, `authorities`. |
| `observables` | Also the SHA-256 of the parent process file, as `evidences.process.parent_process.file.hashes.value`. |
| `unmapped` | Also the envelope `topic` and `region`. |
