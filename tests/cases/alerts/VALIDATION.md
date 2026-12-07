# Validation backlog for synthetic cases

A `synthetic-` case was written for this repository. Its input is not a real Jamf Protect alert, so the pack output for it is checked only against our own reading of Jamf's format. Each entry below lists the assumptions in the input and what a real alert must show to confirm them.

To validate a case:
1. Get a real alert of the same kind from a Jamf Protect environment.
2. Sanitise it and add it as a `real-` case with its expected output.
3. Compare it with the assumptions below. Fix the pipeline and the `synthetic-` case where they differ.
4. Remove the `synthetic-` case when the `real-` case covers the same branches, and remove its entry here.

## GPProcessEvent/synthetic-lockdown-service-unload-prevented

Source: `GPProcessEvent/real-lockdown-service-unloaded` with a `Prevented` action added to `match.actions` and to the fact's `actions`, and with new `match.uuid`, `match.event.uuid` and times.

| Assumption | Confirm with a real alert |
|---|---|
| A `GPProcessEvent` alert can carry a `Prevented` action. Jamf may block executions only through `GPPreventedExecutionEvent` and `GPThreatMatchExecEvent`, and never send this combination. | A real GPProcessEvent alert from an analytic with a prevent action, or Jamf documentation that says this cannot happen. If it cannot happen, delete this case. |
| `Prevented` is the action name, as in the auth-mount alerts. | The action name in the real alert. |
| No other field changes when the process is blocked (for example `exitCode`). | The process fields in the real alert. |

## GPPreventedExecutionEvent/synthetic-prevent-list-signing-id-blocked

Source: the field set of Jamf's 2023 sample, with the Protect 8.24 envelope, host and process fields from the real alerts.

| Assumption | Confirm with a real alert |
|---|---|
| `match.event` still has `blocked`, `matchType`, `matchValue` and an embedded `process` object in Protect 8.24. | The `match.event` keys. |
| The embedded process uses the 8.24 process fields (`groupLeaderPID`, `isPlatformBinary`, `objectType`), like `related.processes`. | The embedded process keys. |
| `matchType` for a Signing ID entry is `signingID` (from the 2023 sample). Other Prevent List types (Team ID, file hash) use other values. | The `matchType` values for each Prevent List type. |
| A Developer ID signature has `signingInfo.status` 0 and a non-empty `teamid`. | `signingInfo` of a blocked, signed app. |
| The fact name and text are `PreventedExecution` / "A process has been denied execution." (from the 2023 sample). | `match.facts`. |

## GPThreatMatchExecEvent/synthetic-threat-signature-blocked

Source: the field set of Jamf's 2023 sample, with the Protect 8.24 envelope, host and process fields from the real alerts.

| Assumption | Confirm with a real alert |
|---|---|
| `match.event` still has `blocked`, `matchType` (`Threat Signature`), `matchValue` and an embedded `process` object. | The `match.event` keys and the `matchType` values. |
| `matchValue` is a signature name like `atomic_stealer_amos_b` (the 2023 sample has `applejeus_jmt_a`). The name in the case is invented. | A real signature name. |
| `related.binaries` has the blocked binary when Jamf could read it (the 2023 sample has none). | `related.binaries`. |
| An unsigned binary has `signingInfo.status` -67062 and `statusMessage` "code object is not signed at all". | `signingInfo` of an unsigned blocked binary. |
| Threat alerts carry no MITRE ATT&CK tags (the 2023 sample has only `ThreatMatchExecEvent`). | `match.tags`. |
| Severity 3 (High) for threat signatures (from the 2023 sample). | `match.severity`. |

## GPUSBEvent/synthetic-usb-inserted

Source: the field set of Jamf's 2023 sample, with the Protect 8.24 envelope, host and process fields from the real alerts.

| Assumption | Confirm with a real alert |
|---|---|
| `match.event` still has `type`, `uuid`, `timestamp` and a `device` object in Protect 8.24, and `device` has the same fields as in the real auth-mount alert. | The `match.event` and `device` keys. |
| The fact is `USBInserted` / "USB device inserted", tag `Visibility`, severity 0, action `Report` (from the 2023 sample). | `match.facts`, `match.tags`, `match.actions`. |
| `related` has only empty lists. | `related`. |

## GPGatekeeperEvent/synthetic-gatekeeper-blocked

Source: the field set of Jamf's 2023 sample, with the Protect 8.24 envelope, host and process fields from the real alerts.

| Assumption | Confirm with a real alert |
|---|---|
| `match.event` still has the unified log fields (`sender`, `composedMessage`, `processImagePath`) and `pid`, `name`, `path` of the blocked app. | The `match.event` keys. |
| A not-notarized Developer ID app gives fact `GatekeeperBlockedSigned`. Unsigned apps may give another fact name. | `match.facts` for signed and unsigned apps. |
| Jamf's action is only `Report`, so the finding says Allowed/Logged although macOS blocked the app (see the README decision). | Whether the security team wants Gatekeeper blocks shown as Denied/Blocked. |

## GPUnifiedLogEvent/synthetic-xprotect-threat-remediated

Source: the field set of Jamf's 2023 sample, with the Protect 8.24 envelope, host and process fields from the real alerts.

| Assumption | Confirm with a real alert |
|---|---|
| A custom analytic on XProtect Remediator logs can match `status_message` `ThreatsRemediated`, and the `composedMessage` is the JSON shown. | A real XProtect Remediator remediation alert. |
| Unified log alerts have no `related` records in Protect 8.24 (the 2023 sample has no `related` key). | `related`. |
| The analytic name, text and severity (Medium) are invented for the case. | The real custom analytic. |

## GPDownloadEvent/synthetic-unsigned-dmg-downloaded

Source: the field set of Jamf's 2023 sample, with the Protect 8.24 envelope, host and process fields from the real alerts.

| Assumption | Confirm with a real alert |
|---|---|
| `related.files` has the downloaded file with `downloadedFrom`, `xattrs` and `signingInfo` (from the 2023 sample). | The file keys. |
| Download alerts have no process in `related.processes`. | `related.processes`. |
| The URLs and the analytic text are invented. | A real download alert. |

## GPScreenshotEvent/synthetic-screenshot-taken

Source: the field set of Jamf's 2023 sample, with the Protect 8.24 envelope, host and process fields from the real alerts.

| Assumption | Confirm with a real alert |
|---|---|
| A custom screenshot analytic can carry the ATT&CK tag `T1113` and the tag `Collection`. The 2023 sample has no tags. | `match.tags` of the real analytic. |
| `related.files` has the screenshot with `isScreenShot` and the screen capture `xattrs`. | The file keys. |
| Screenshot alerts have no process (the 2023 sample has none, so the process that took the screenshot is not known). | `related.processes`. |

## GPClickEvent/synthetic-osascript-click-system-settings

Source: the field set of Jamf's 2023 sample, with the Protect 8.24 envelope, host and process fields from the real alerts.

| Assumption | Confirm with a real alert |
|---|---|
| `match.event` still has `pid`, `targetpid`, `clickType`, `uid`, `gid` in Protect 8.24. | The `match.event` keys. |
| `related.processes` has the clicking process, its parent and the target process. | `related.processes`. |
| `clickType` 1 is a left click. The meaning of the codes is not documented. | Jamf documentation or several real alerts. |
| The fact is `SyntheticClick`, tag `Visibility`, severity 0 (from the 2023 sample). | `match.facts`, `match.tags`. |
