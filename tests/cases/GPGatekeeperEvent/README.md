# GPGatekeeperEvent golden cases

Jamf Protect sends a `GPGatekeeperEvent` alert when a Gatekeeper (AppleSystemPolicy) unified log message about a blocked app matches an analytic.

| Case | Input |
|---|---|
| `jamf-sample-gatekeeper-blocked` | Jamf's published sample (Protect 5.x). No envelope. |
| `synthetic-gatekeeper-blocked` | **Synthetic** (see [../VALIDATION.md](../VALIDATION.md)). A Developer ID signed app that is not notarized, in the Protect 8.24 envelope. |

## Mapping rules

The common rules are in [../auth-mount/README.md](../auth-mount/README.md), [../GPProcessEvent/README.md](../GPProcessEvent/README.md) and [../GPFSEvent/README.md](../GPFSEvent/README.md). This table gives the rules for `GPGatekeeperEvent`.

| OCSF field | Rule |
|---|---|
| `evidences[0].process` | The `related.processes` entry with `pid` = `match.event.pid` (the blocked app), with its parent (common rule). |
| `evidences[0].data.unified_log` | From `match.event`: `sender`, `sender_image_path` (`senderImagePath`), `process`, `process_image_path` (`processImagePath`), `category` and `subsystem` (left out when empty), `message` (`composedMessage`). |
| `evidences[0].data.actions` | Every `match.actions[].name`. |
| `action_id`, `disposition_id` | From Jamf's actions (common rule). The alerts have only `Report`, so 1 Allowed and 17 Logged. |

**Decision to confirm:** macOS Gatekeeper blocked the app, but Jamf Protect only reported it. `action` and `disposition` describe Jamf's action (Allowed/Logged), not the macOS block. The block is visible in `finding_info.title` (`GatekeeperBlockedSigned`) and `evidences[0].data.unified_log.message`.
