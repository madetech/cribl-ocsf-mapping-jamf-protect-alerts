# GPDownloadEvent golden cases

Jamf Protect sends a `GPDownloadEvent` alert when a new downloaded file matches an analytic.

| Case | Input |
|---|---|
| `jamf-sample-signed-dmg-downloaded` | Jamf's published sample (Protect 5.x). A Developer ID signed disk image. The fact text (`human`) is empty. |
| `synthetic-unsigned-dmg-downloaded` | **Synthetic** (see [../VALIDATION.md](../VALIDATION.md)). An unsigned disk image from an unknown site, in the Protect 8.24 envelope. |

## Mapping rules

The common rules are in [../auth-mount/README.md](../auth-mount/README.md), [../GPProcessEvent/README.md](../GPProcessEvent/README.md) and [../GPFSEvent/README.md](../GPFSEvent/README.md). This table gives the rules for `GPDownloadEvent`.

| OCSF field | Rule |
|---|---|
| `evidences[0].file` | The file at `match.event.path` (common rule). `signatures` only when the file is validly signed (`signingInfo.status` 0), with `developer_uid` = Team ID. |
| `evidences[0].user` | The `related.users` entry with the file `uid` (the owner). |
| `evidences[0].data` | `is_download` = file `isDownload`; `downloaded_from` = file `downloadedFrom`; `xattrs` = file `xattrs`; `actions` = every `match.actions[].name`. The alert has no process. |
| `message`, `finding_info.desc` | When the fact `human` is empty: `message` = the fact `name`; `desc` is left out (common rule). |
