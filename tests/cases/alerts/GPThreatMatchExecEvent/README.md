# GPThreatMatchExecEvent golden cases

Jamf Protect sends a `GPThreatMatchExecEvent` alert when threat prevention matches a process (for example a malware signature) and stops it.

| Case | Input |
|---|---|
| `jamf-sample-threat-signature-blocked` | Jamf's published sample (Protect 5.x). No envelope. `related.binaries` is empty. |
| `synthetic-threat-signature-blocked` | **Synthetic** (see [../VALIDATION.md](../VALIDATION.md)). An unsigned stealer started by a script on a mounted DMG, blocked by a threat signature, in the Protect 8.24 envelope. Hashes are digests of a label, not of real malware. |

## Mapping rules

The rules for the blocked process and `evidences[0].data` are the same as for [GPPreventedExecutionEvent](../GPPreventedExecutionEvent/README.md). This table gives the additional rule.

| OCSF field | Rule |
|---|---|
| `malware` | When `match.event.matchType` is `Threat Signature`: one entry with `name` = `match.event.matchValue`, `classification_ids` = `[0]` (Unknown; Jamf gives no classification), `path` = the process `path`. |
