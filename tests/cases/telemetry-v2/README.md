# Telemetry V2 golden cases

Golden cases for the pack `cc-jamf-protect-telemetry-v2-ocsf` (`packs/telemetry-v2/`). Each case is `<event_type_name>/<prefix>-<name>/` with `input.json` (one Telemetry V2 event) and `expected.json` (the exact OCSF 1.10.0 output).

| Prefix | Input |
|---|---|
| `real-` | A sanitised event from a real Jamf Protect 8.24 environment |
| `synthetic-` | Written for this repository from Apple's Endpoint Security definitions; assumptions in [VALIDATION.md](VALIDATION.md) |

Jamf publishes no Telemetry V2 samples (its public `telemetry` samples are the legacy BSM format), so there are no `jamf-sample-` cases.

## Input format

A Telemetry V2 event is one Apple Endpoint Security (ES) message, or one Jamf collection event, with the Jamf envelope at the top level:

- `event_type`: Apple's `es_event_type_t` number (for example exec = 9) or a Jamf collection number (9001–9004). `event_type_name`: its name (`exec`, `btm-launch-item-remove`, `bios_uefi`, ...). The dispatcher routes on `event_type_name`.
- `event.<name>`: the event payload (ES field names in snake case). `process`: the ES process of the message. `thread`, `seq_num`, `mach_time`, `action`/`action_type` (1 `notify`).
- `host`, `caid`, `certid`, `context`, `timestamp` (receive time, epoch ms), `time` (event time, ISO 8601), `uuid`.

## Rules common to every event

| OCSF field | Rule |
|---|---|
| `class_uid`, `activity_id`, names | Per event type (table below). `type_uid` = `class_uid` × 100 + `activity_id`. |
| `time` | `time` (ISO 8601) as epoch ms. |
| `severity_id` | Constant: 1 Informational. |
| `metadata` | `version` 1.10.0, `profiles` `["host"]`, `uid` = `uuid`, `event_code` = `event_type_name`, `logged_time` = `timestamp`, `product` Jamf Protect with `version` = `host.protectVersion` and `feature.name` "Telemetry V2". |
| `device` | From `host`, as in the alerts pack: `hostname`, first `ips` value, `uid` = `provisioningUDID`, `uid_alt` and `hw_info.serial_number` = `serial`, `os` macOS (300). |
| `actor` | ES events only. The process that caused the event: the event's `instigator` where the event has one (Open Directory, launch items), else the message `process`. `actor.user` = the process user. `actor.process.tid` = `thread.thread_id`. |
| Process objects (`actor.process`, `process`) | `pid` and `uid` from `audit_token` (`pid`, `uuid`); `path` = `executable.path` (else `audit_token.exec_path`); `name` = last part of `path`; `cmd_line` = `audit_token.command_line`; `created_time` = `start_time`; `user` = `{name: e_username, uid: euid}`; `xattributes` = `signing_id`, `team_id`, `cdhash`, `is_platform_binary`; `file` = the executable with size and SHA-1/SHA-256 hashes; `parent_process` from `parent_audit_token`. |
| `unmapped` | `caid`, `certid`, `planId`, `context_hd`, `context_clientid`, `event_type` (the number), plus event-specific extras (table below). |

## Rules per event type

| `event_type_name` | OCSF class (activity) | Event-specific rules |
|---|---|---|
| `exec` | Process Activity 1007 (Launch 1) | `process` = `event.exec.target`; `cmd_line` = `event.exec.args` joined with spaces; `working_directory` = `event.exec.cwd.path`. |
| `mount` / `unmount` | File System Activity 1001 (Mount 12 / Unmount 13) | `file` = the mount point `statfs.f_mntonname` as a Folder (`type_id` 2), `volume` = `device.volume_name`. `unmapped.mount` = mount source, file system type, device model, media name, protocol, removable, network volume. |
| `btm-launch-item-remove` | Scheduled Job Activity 1006 (Delete 3) | `job` = the launch item: `name` = plist file name from `item.item_url`, `type_id` 4 Launchd, `file` = the plist. `unmapped.btm_item` = item type, legacy, managed, app URL. |
| `od-create-user` | Account Change 3001 (Create 1) | `user.name` = `user_name`. |
| `od-modify-password` | Account Change 3001 (Password Change 3) | `user.name` = `account_name`. No password data exists in the event. |
| `od-attribute-set` | Account Change 3001 (Other 99, "Set Attribute") | `user.name` = `record_name`; `user.full_name` = the value when the attribute is `dsAttrTypeStandard:RealName`. The attribute name and values go to `unmapped.open_directory`. |
| `od-group-add` | Group Management 3006 (Add User 3) | `group.name` = `group_name`; `user.name` = `member.member_value`. |
| All `od-*` | | `status_id` 1 Success when `error_code` is 0, else 2 Failure; `status_code` = `error_code`. `unmapped.open_directory` = node name and database path. |
| `bios_uefi` (9004) | Device Inventory Info 5001 (Collect 2) | `device.hw_info.bios_ver` = `bios.system-firmware-version`; `cpu_architecture_id` 2 ARM for `arm64`, 1 x86 for `x86_64`. `unmapped.bios_uefi.firmware_version`. |
| `system_performance` (9001) | Device Inventory Info 5001 (Collect 2) | `device.model` = `metrics.hw_model`. The task metrics and page go to `unmapped.system_performance`. |
| `file_collection` (9002) | Live Evidence Info 5040 (Query 1) | `query_evidence` = File (2) with the collected file path and size; `query_result_id` 1 Exists. The file contents go to `unmapped.file_collection.contents`. |
| `log_collection` (9003) | Live Evidence Info 5040 (Query 1) | `query_evidence` = File (2) with the first log path; `query_result_id` 1 Exists. The paths and lines go to `unmapped.log_collection`. |

### Synthetic event types

Input assumptions: [VALIDATION.md](VALIDATION.md).

| `event_type_name` | OCSF class (activity) | Event-specific rules |
|---|---|---|
| `fork` | Process Activity 1007 (Launch 1) | `process` = `event.fork.child`; `actor` = the parent (message process). |
| `exit` | Process Activity 1007 (Terminate 2) | `process` = the message process; `exit_code` = `event.exit.stat`. |
| `setuid` | Process Activity 1007 (Set User ID 5) | `process` = the message process with `user.uid` = the new `event.setuid.uid`. |
| `create` | File System Activity 1001 (Create 1) | `file` = `destination.existing_file`, or `destination.new_path` dir + filename. |
| `rename` | File System Activity 1001 (Rename 5) | `file` = `source`; `file_result` = the destination. |
| `unlink` | File System Activity 1001 (Delete 4) | `file` = `target`, `parent_folder` = `parent_dir`. |
| `btm-launch-item-add` | Scheduled Job Activity 1006 (Create 1) | As `btm-launch-item-remove`; `unmapped.btm_item.executable_path`. |
| `authentication` | Authentication 3002 (Logon 1) | `user.name` = Open Directory `record_name`; `service.name` from `type` (Open Directory, Touch ID, Token, Auto Unlock); status from `success`; actor = the Open Directory instigator. |
| `login-login` / `login-logout` | Authentication 3002 (Logon 1 / Logoff 2) | `user` = `username`, `uid`; `service` loginwindow; `logon_type_id` 2 Interactive; failure message as `status_detail`. |
| `openssh-login` | Authentication 3002 (Logon 1) | `service` sshd; `logon_type_id` 10 Remote Interactive; `is_remote`; `src_endpoint.ip` for IPv4/IPv6 sources; `status_code` = `result_type` with its meaning in `status_detail`. |
| `screensharing-attach` | Authentication 3002 (Logon 1) | `service` Screen Sharing; `user` = authentication user (else session user); remote interactive; source IP; session details in `unmapped.screensharing`. |
| `xp-malware-detected` | Detection Finding 2004 (Create 1) | `finding_info.uid` = `incident_identifier`, title "XProtect detected …", analytic XProtect (Rule, signature version); `malware`, `evidences[0].file` = the detected path; severity High; status New. |
| `xp-malware-remediated` | Detection Finding 2004 (Create 1) | As detected, with the remediated path; severity Low and status Resolved when `success`, else High and New. |
| `tcc-modify` | Device Config State Change 5019 (Log 1) | `message` = "TCC <change>: <service> <right> for <identity>"; the raw TCC fields in `unmapped.tcc`; actor = the instigator. |
| `profile-add` | Device Config State Change 5019 (Log 1) | `policy` = the profile (`display_name`, `identifier`), which adds the `security_control` profile to `metadata.profiles`; `message` installed/updated; other profile fields in `unmapped.profile`. |

An event with an `event_type_name` that has no pipeline passes through unchanged with `jamf_ocsf_unsupported: true`.
