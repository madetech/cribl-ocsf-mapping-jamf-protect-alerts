# GPFSEvent golden cases

Jamf Protect sends a `GPFSEvent` alert when a file system event (for example a file created or deleted) matches an analytic.

| Case | Input |
|---|---|
| `real-launchdaemon-deleted` | A sanitised real alert (Protect 8.24) in the forwarding envelope. The custom analytic "Lockdown - LaunchDaemon Deleted" matched `/bin/rm` deleting `/Library/LaunchDaemons/com.jamf.setupmanager.finished.plist`. Actions `Report` and `CacheFile`. The target file has empty hashes. The input was sanitised to the test values in `expected.json`. |
| `jamf-sample-launchdaemon-created` | Jamf's published sample, `reference/jamfprotect/alerts/samples/GPFSEvent.json` (Protect 5.0). No envelope. The target file has hashes. Two ATT&CK tags, each with two tactics. |

`expected.json` is the exact OCSF 1.10.0 Detection Finding (2004) that the pack must output.

## Mapping rules

The common rules are in [../auth-mount/README.md](../auth-mount/README.md) and [../GPProcessEvent/README.md](../GPProcessEvent/README.md). This table gives the rules for `GPFSEvent`.

| OCSF field | Rule |
|---|---|
| `evidences[0].process` | The `related.processes` entry with `pid` = `match.event.pid`, with its parent (common rule). |
| `evidences[0].file` | The file at `match.event.path`: `name`, `path`, `parent_folder`. From the `related.files` entry with the same `path`: `type_id` (2 Folder when `isDirectory`, else 1 Regular File), `size`, `created_time`, `modified_time`, `accessed_time` (× 1000), and `hashes` when `sha256hex` is not empty. `type_id` 0 Unknown when `related.files` has no entry for the path. |
| `evidences[0].data` | `custom_analytic` = `match.custom`; `fs_event_type` = `match.event.type`; `fs_event_id` = `match.event.eventID`; `inode` = `match.event.iNode`; `actions` = every `match.actions[].name`; `parent_ppid` = parent `ppid`; `signing_info` = process `appid`, `cdhash`, `authorities`. |
| `finding_info.attacks` | One entry for each tactic of each ATT&CK tag (common rule). T1543.004 and T1547 each give two entries (Persistence, Privilege Escalation). |
| `observables` | Also the SHA-256 of the evidence file, as `evidences.file.hashes.value`, when present. |
