# GPPreventedExecutionEvent golden cases

Jamf Protect sends a `GPPreventedExecutionEvent` alert when a Prevent List entry (for example a Signing ID or Team ID) stops a process from running.

| Case | Input |
|---|---|
| `jamf-sample-signing-id-blocked` | Jamf's published sample (Protect 5.x). No envelope. The binary is not validly signed and has empty hashes. |
| `synthetic-prevent-list-signing-id-blocked` | **Synthetic** (see [../VALIDATION.md](../VALIDATION.md)). A Developer ID signed app in `~/Downloads` blocked by Signing ID, in the Protect 8.24 envelope. |

## Mapping rules

The common rules are in [../auth-mount/README.md](../auth-mount/README.md), [../GPProcessEvent/README.md](../GPProcessEvent/README.md) and [../GPFSEvent/README.md](../GPFSEvent/README.md).

| OCSF field | Rule |
|---|---|
| `evidences[0].process` | The process in `match.event.process` (an embedded process object): the `related.processes` entry with the same `uuid`, else the embedded object. |
| `evidences[0].process.file.hashes` | Left out when `sha256hex` is empty (common rule). |
| `evidences[0].process.file.signatures` | `state_id` 1 Valid when `signingInfo.status` is 0, else 99 with `statusMessage`. `developer_uid` = `signingInfo.teamid` when not empty (common rule). |
| `evidences[0].data` | `blocked` = `match.event.blocked`; `match_type` = `match.event.matchType`; `match_value` = `match.event.matchValue`; `actions` = every `match.actions[].name`; `signing_info` = process `appid`, `cdhash`, `authorities`. |
| `action_id`, `disposition_id` | The alert has a `Prevented` action: 2 Denied, 2 Blocked (common rule). |
