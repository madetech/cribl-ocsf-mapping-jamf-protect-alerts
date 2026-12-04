# auth-mount golden cases

Jamf Protect sends an `auth-mount` alert when the macOS Endpoint Security `auth-mount` check matches an analytic. In these cases a Device Control policy stops a USB removable storage device from mounting.

| Case | Input |
|---|---|
| `real-usb-blocked` | A sanitised real alert (Protect 8.24) in the forwarding envelope `{caid, certid, input, version, context, queue, topicType, timestamp}`. Its `match.event` includes the mount and device fields. |
| `jamf-sample-usb-blocked` | Jamf's published sample, `reference/jamfprotect/alerts/samples/auth-mount.json` (Protect 5.1). It has no envelope and no mount or device fields. `match.event.process` matches no entry in `related.processes`. |

Each `expected.json` is the exact OCSF 1.10.0 Detection Finding (2004) that the pack must output.

## Mapping rules

These rules define both `expected.json` files. Most rules are common to every alert type; [../GPProcessEvent/README.md](../GPProcessEvent/README.md) adds MITRE ATT&CK `attacks`.

| OCSF field | Rule |
|---|---|
| `activity_id`, `category_uid`, `class_uid`, `type_uid` | Constant: 1 Create, 2 Findings, 2004 Detection Finding, 200401. |
| `time` | `match.event.timestamp` × 1000, rounded down (Jamf uses epoch seconds, sometimes with a fraction). |
| `severity_id` | `match.severity` + 1: 0 → 1 Informational, 1 → 2 Low, 2 → 3 Medium, 3 → 4 High. |
| `status_id` | Constant: 1 New. |
| `action_id`, `disposition_id` | If a `match.actions[].name` is `Prevented`: 2 Denied, 2 Blocked. Otherwise: 1 Allowed, 17 Logged. |
| `message` | `parameters.message` of the `DisplayMessage` action in `match.actions`, else the last fact `human`, else the last fact `name`. |
| `metadata.uid` | `match.event.uuid`. |
| `metadata.logged_time` | Envelope `timestamp` (epoch ms). Only when the envelope is present. |
| `metadata.product.version` | `host.protectVersion`. |
| `metadata.profiles` | Constant: `["security_control"]`, because the event sets `action_id` and `disposition_id`. |
| `finding_info.uid` | `match.uuid`. |
| `finding_info.title`, `desc`, `analytic` | From the **last** entry in `match.facts`: `name`, `human`, and `{uid, name, version}`. `analytic.type_id` is 1 Rule. |
| `finding_info.types` | `eventType`, then the `match.tags` values in alphabetical order. |
| `device` | `hostname`; `ip` = first `host.ips` value; `uid` = `provisioningUDID`; `uid_alt` and `hw_info.serial_number` = `serial`; `os` = macOS (300) with `version` = `host.os`; `type_id` 0 Unknown. |
| `resources[0]` | Only when `match.event.device` is present. `name` = `volumeName`, else `mediaName`; `uid` = `serialNumber` with control characters removed; `type` = "USB Storage"; `data` = the vendor, product, protocol, BSD name, volume kind, size, encryption and removable fields. |
| `evidences[0].process` | The `related.processes` entry whose `uuid` equals `match.event.process`, else the entry whose `pid` equals `match.event.pid`, else the first entry. `cmd_line` = `args` joined by spaces, omitted when `args` is empty. `created_time` = `startTimestamp` × 1000. |
| `evidences[0].process.parent_process` | The `related.processes` entry whose `pid` equals the process `ppid`, with the same fields as the process (including `user` and `file`). Only `{pid}` when the parent is not in `related.processes`. |
| `evidences[0].process.user` | The `related.users` entry. `uid` and group `uid` are strings. An empty `name` is omitted. |
| `evidences[0].process.file` | The `related.binaries` entry with the same `path` as the process: hashes (SHA-1 = 2, SHA-256 = 3) when `sha256hex` is not empty, times × 1000, `type_id` 1 Regular File. `signatures[0].state_id` 1 Valid when `signingInfo.status` is 0, else 99 with `statusMessage` (no signature when that is empty); `developer_uid` = `teamid` when not empty. |
| `evidences[0].data` | `mount_from`, `mount_on`, `fs_type`, `is_read_only` from `match.event` when present; `facts` = all `match.facts[].name`; `signing_info` = `appid`, `cdhash`, `authorities` of the process. |
| `observables` | `device.hostname` (1), `device.ip` (2), the process file SHA-256 (8), the parent process file SHA-256 (8) when present. |
| `unmapped` | Envelope `caid`, `certid`, `queue`, `topicType`, `topic`, `region`, `context.identity.claims.hd` and `.clientid`, and `host.planId`. Omitted when none is present. |
