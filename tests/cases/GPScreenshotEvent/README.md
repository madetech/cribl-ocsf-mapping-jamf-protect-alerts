# GPScreenshotEvent golden cases

Jamf Protect sends a `GPScreenshotEvent` alert when a screenshot file is written and matches an analytic.

| Case | Input |
|---|---|
| `jamf-sample-screenshot-taken` | Jamf's published sample (Protect 5.x). The fact text (`human`) is empty. |
| `synthetic-screenshot-taken` | **Synthetic** (see [../VALIDATION.md](../VALIDATION.md)). A screenshot on the Desktop, custom analytic tagged T1113 (Screen Capture), in the Protect 8.24 envelope. |

## Mapping rules

The common rules are in [../auth-mount/README.md](../auth-mount/README.md), [../GPProcessEvent/README.md](../GPProcessEvent/README.md) and [../GPFSEvent/README.md](../GPFSEvent/README.md). This table gives the rules for `GPScreenshotEvent`.

| OCSF field | Rule |
|---|---|
| `evidences[0].file` | The screenshot file at `match.event.path` (common rule). |
| `evidences[0].user` | The `related.users` entry with the file `uid` (the owner). |
| `evidences[0].data` | `is_screenshot` = file `isScreenShot`; `xattrs` = file `xattrs`; `actions` = every `match.actions[].name`. The alert has no process. |
