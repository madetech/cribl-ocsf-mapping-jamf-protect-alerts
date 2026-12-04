# GPUSBEvent golden cases

Jamf Protect sends a `GPUSBEvent` alert when a USB device is inserted and matches an analytic.

| Case | Input |
|---|---|
| `jamf-sample-usb-inserted` | Jamf's published sample (Protect 5.x). A whole disk (no volume name). No related records. |
| `synthetic-usb-inserted` | **Synthetic** (see [../VALIDATION.md](../VALIDATION.md)). A USB flash drive inserted, report only, in the Protect 8.24 envelope. Device fields as in the real auth-mount alert. |

## Mapping rules

The common rules are in [../auth-mount/README.md](../auth-mount/README.md), [../GPProcessEvent/README.md](../GPProcessEvent/README.md) and [../GPFSEvent/README.md](../GPFSEvent/README.md). This table gives the rules for `GPUSBEvent`.

| OCSF field | Rule |
|---|---|
| `resources[0]` | The device in `match.event.device` (common rule, shared with auth-mount). `name` = `volumeName`, else `mediaName`. |
| `evidences[0].data` | `usb_event_type` = `match.event.type`; `actions` = every `match.actions[].name`. The alert has no process. |
