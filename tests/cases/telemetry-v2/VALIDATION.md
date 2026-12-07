# Validation backlog for synthetic Telemetry V2 cases

The 16 `synthetic-` cases were written for this repository. Jamf publishes no Telemetry V2 samples, and its V2 data model is behind a login. Each synthetic input copies the envelope, host and process layout of the real events in this folder. The event payload uses the field names of Apple's Endpoint Security structs (`ESMessage.h`, macOS SDK) in snake case, as the real events do.

## Assumptions common to every synthetic case

| Assumption | Basis | Confirm with a real event |
|---|---|---|
| `event_type` numbers | Apple `ESTypes.h` `es_event_type_t` (fork 11, exit 15, create 13, rename 25, unlink 32, setuid 103, authentication 111, xp-malware-detected 112, xp-malware-remediated 113, screensharing-attach 118, openssh-login 120, login-login 122, login-logout 123, btm-launch-item-add 124, profile-add 126, tcc-modify 147). The real events (9, 22, 23, 125, 132, 135, 140, 141) match the same header. | `event_type` |
| `event_type_name` spellings | Jamf style seen in real events: plain names for older events (`exec`, `mount`), hyphens for newer ones (`btm-launch-item-remove`, `od-group-add`). | `event_type_name` |
| Payload key | `event.<event_type_name with - replaced by _>`, as in `event.btm_launch_item_remove`. | `event` keys |
| Payload fields | ES struct fields in snake case; `es_file_t` as `{path, path_truncated, stat}`; `es_process_t` as in the real `process`; enum values as numbers. | The payload |

## Per event type

| `event_type_name` | Case | Specific assumptions |
|---|---|---|
| `fork` | `synthetic-zsh-forks-child` | `event.fork.child` is a full process object. |
| `exit` | `synthetic-curl-exits` | `event.exit.stat` is the raw wait status; mapped as `exit_code` without decoding. |
| `setuid` | `synthetic-sshd-session-sets-uid` | `event.setuid.uid` is the new user ID. |
| `create` | `synthetic-launch-agent-plist-created` | `destination_type` 1 (new path) gives `destination.new_path.{dir, filename, mode}`; 0 gives `destination.existing_file`. |
| `rename` | `synthetic-helper-moved-to-hidden-folder` | `source` and `destination` as for `create`. |
| `unlink` | `synthetic-shell-history-deleted` | `target` and `parent_dir`. |
| `btm-launch-item-add` | `synthetic-launch-agent-added` | Same `item` layout as the real `btm-launch-item-remove`; `item_type` 3 = agent, `executable_path` present. |
| `authentication` | `synthetic-open-directory-auth-success` | `type` 0 = Open Directory; payload under `data.od`. Touch ID, token and auto-unlock variants are not covered. |
| `login-login` / `login-logout` | `synthetic-console-login` / `synthetic-console-logout` | `uid` is `{uid: n}` when `has_uid` (login) and a plain number (logout), as in the structs. |
| `openssh-login` | `synthetic-ssh-password-failure` | `result_type` 4 = password failure; `source_address_type` 1 = IPv4. |
| `screensharing-attach` | `synthetic-screen-sharing-attached` | Field names as in the struct; `authentication_type` "VNC" is invented. |
| `xp-malware-detected` / `xp-malware-remediated` | `synthetic-adload-detected` / `synthetic-adload-remediated` | The malware identifier and signature version are invented. Severity is a pack decision: High for a detection, Low for a successful remediation. |
| `tcc-modify` | `synthetic-screen-recording-allowed` | `update_type`, `right`, `reason` as enum numbers; message text built by the pack. |
| `profile-add` | `synthetic-wifi-profile-installed` | `profile` layout from `es_profile_t`; mapped to `policy`, which needs the `security_control` profile. |
