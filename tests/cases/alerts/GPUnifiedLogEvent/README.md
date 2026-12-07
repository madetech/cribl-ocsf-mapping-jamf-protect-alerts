# GPUnifiedLogEvent golden cases

Jamf Protect sends a `GPUnifiedLogEvent` alert when a macOS unified log message (for example from XProtect Remediator) matches an analytic.

| Case | Input |
|---|---|
| `jamf-sample-xprotect-scan` | Jamf's published sample (Protect 5.x). Wrapped in `{caid, certid, input}` only. No `related` records. The fact has no `version`. |
| `synthetic-xprotect-threat-remediated` | **Synthetic** (see [../VALIDATION.md](../VALIDATION.md)). XProtect Remediator removed a threat (custom analytic, severity Medium), in the Protect 8.24 envelope. |

## Mapping rules

The common rules are in [../auth-mount/README.md](../auth-mount/README.md), [../GPProcessEvent/README.md](../GPProcessEvent/README.md) and [../GPFSEvent/README.md](../GPFSEvent/README.md). This table gives the rules for `GPUnifiedLogEvent`.

| OCSF field | Rule |
|---|---|
| `evidences[0].process` | The process that wrote the message, from `match.event`: `name` = `process`, `pid` = `processIdentifier`, `file` = `processImagePath` (type 1 Regular File). Only when `processImagePath` is present. |
| `evidences[0].data.unified_log` | From `match.event`: `sender`, `sender_image_path` (`senderImagePath`), `process`, `process_image_path` (`processImagePath`), `category` and `subsystem` (left out when empty), `message` (`composedMessage`). |
| `evidences[0].data.actions` | Every `match.actions[].name`. |
| `finding_info.analytic.version` | Left out when the fact has no `version` (common rule). |
