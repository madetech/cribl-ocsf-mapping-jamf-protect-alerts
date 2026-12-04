# GPClickEvent golden cases

Jamf Protect sends a `GPClickEvent` alert when a process sends a synthetic (programmatic) click to another process.

| Case | Input |
|---|---|
| `jamf-sample-screensharing-click` | Jamf's published sample (Protect 5.x). Screen Sharing helper clicking into Terminal. |
| `synthetic-osascript-click-system-settings` | **Synthetic** (see [../VALIDATION.md](../VALIDATION.md)). `osascript` started from Terminal clicks into System Settings, in the Protect 8.24 envelope. |

## Mapping rules

The common rules are in [../auth-mount/README.md](../auth-mount/README.md), [../GPProcessEvent/README.md](../GPProcessEvent/README.md) and [../GPFSEvent/README.md](../GPFSEvent/README.md). This table gives the rules for `GPClickEvent`.

| OCSF field | Rule |
|---|---|
| `evidences[0].process` | The `related.processes` entry with `pid` = `match.event.pid` (the clicking process), with its parent (common rule). |
| `evidences[0].data` | `click_type` = `match.event.clickType`; `target_pid` = `match.event.targetpid`; `target_name` and `target_path` from the `related.processes` entry with that pid; `actions` = every `match.actions[].name`. |
