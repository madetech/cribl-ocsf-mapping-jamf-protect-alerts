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
