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
