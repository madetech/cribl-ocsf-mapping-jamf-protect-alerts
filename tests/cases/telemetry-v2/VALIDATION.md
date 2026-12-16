# Validation backlog for synthetic Telemetry V2 cases

The `synthetic-` cases were written for this repository. Jamf publishes no Telemetry V2 samples, and its V2 data model is behind a login. Each synthetic input copies the envelope, host and process layout of the real events in this folder. The event payload uses the field names of Apple's Endpoint Security structs (`ESMessage.h`, macOS SDK) in snake case, as the real events do.

## Assumptions common to every synthetic case

| Assumption | Basis | Confirm with a real event |
|---|---|---|
| `event_type` numbers | Apple `ESTypes.h` `es_event_type_t` (fork 11, exit 15, create 13, rename 25, unlink 32, setuid 103, authentication 111, xp-malware-detected 112, xp-malware-remediated 113, screensharing-attach 118, openssh-login 120, login-login 122, login-logout 123, btm-launch-item-add 124, profile-add 126, tcc-modify 147; for the security-relevant types: lw-session-login 114, lw-session-logout 115, lw-session-lock 116, lw-session-unlock 117, screensharing-detach 119, openssh-logout 121, su 128, sudo 131, authorization-petition 129, authorization-judgement 130, setgid 104, seteuid 105, setegid 106, setreuid 107, setregid 108, od-group-remove 133, od-group-set 134, od-disable-user 136, od-enable-user 137, od-attribute-value-add 138, od-attribute-value-remove 139, od-create-group 142, od-delete-user 143, od-delete-group 144, profile-remove 127, gatekeeper-user-override 146, settime 75, cs-invalidated 94, kextload 17, kextunload 18, get-task 16, get-task-name 95, get-task-read 101, get-task-inspect 102, remote-thread-create 97, trace 96, proc-suspend-resume 93, signal 31, pty-grant 83, pty-close 84, write 33, truncate 41, link 19, copyfile 110, clone 61, setmode 29, setowner 30, setacl 82, setflags 28, setextattr 27, deleteextattr 70, exchangedata 14, remount 99, chroot 57, xpc-connect 145, uipc-bind 76, uipc-connect 78). The real events (9, 22, 23, 125, 132, 135, 140, 141) match the same header. | `event_type` |
| `event_type_name` spellings | Jamf style seen in real events: plain names for older events (`exec`, `mount`), hyphens for newer ones (`btm-launch-item-remove`, `od-group-add`). The security-relevant types use the ES name with `_` replaced by `-` (`get-task-read`, `uipc-connect`); a real Jamf name can be different, for example `deleteextattr` versus `delete-extattr`. | `event_type_name` |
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
| `login-login` / `login-logout` | `synthetic-console-login` / `synthetic-console-logout` | `uid` is `{uid: n}` when `has_uid` (login) and a plain number (logout), as in the structs. The message process is `/usr/bin/login` (Apple: "authenticated login event from /usr/bin/login"), started by Terminal for a new window; its hashes, size and code directory hash are invented. |
| `openssh-login` | `synthetic-ssh-password-failure` | `result_type` 4 = password failure; `source_address_type` 1 = IPv4. |
| `screensharing-attach` | `synthetic-screen-sharing-attached` | Field names as in the struct; `authentication_type` "VNC" is invented. |
| `xp-malware-detected` / `xp-malware-remediated` | `synthetic-adload-detected` / `synthetic-adload-remediated` | The malware identifier and signature version are invented. Severity is a pack decision: High for a detection, Low for a successful remediation. |
| `tcc-modify` | `synthetic-screen-recording-allowed` | `update_type`, `right`, `reason` as enum numbers; message text built by the pack. |
| `profile-add` | `synthetic-wifi-profile-installed` | `profile` layout from `es_profile_t`; mapped to `policy`, which needs the `security_control` profile. |

## Security-relevant event types

One `synthetic-` case per type. The input values (paths, user names, process names) are invented, and show the security case that the type is for.

| `event_type_name` | Case | Specific assumptions |
|---|---|---|
| `lw-session-*` | `synthetic-user-session-login`, `-logout`, `synthetic-screen-locked`, `synthetic-screen-unlocked` | `username`, `graphical_session_id`. |
| `openssh-logout` | `synthetic-ssh-logout` | `uid` is a plain number (not `{uid: n}`), as in the struct. |
| `screensharing-detach` | `synthetic-screen-sharing-detached` | `viewer_appleid` is empty, so `user.name` is "unknown". Check what a real event has. |
| `su` | `synthetic-su-to-admin` | `to_uid` is `{uid: n}` when `has_to_uid`; `from_uid` is a plain number. |
| `sudo` | `synthetic-sudo-disables-gatekeeper` | `reject_info` is null on success; `from_uid` and `to_uid` are `{uid: n}`. |
| `authorization-petition` / `-judgement` | `synthetic-installer-asks-for-rights` / `synthetic-installer-rights-granted` | `instigator` and `petitioner` are full process objects; `results` items have `right_name`, `rule_class`, `granted`. |
| `setgid`, `seteuid`, `setegid`, `setreuid`, `setregid` | `synthetic-process-sets-*` | The new IDs as plain numbers. |
| New `od-*` | `synthetic-user-removed-from-admin`, `synthetic-admin-members-set`, `synthetic-user-disabled`, `-enabled`, `-deleted`, `synthetic-group-created`, `-deleted`, `synthetic-attribute-value-added`, `-removed` | Same envelope as the real `od-*` events; `members` as `{member_type, member_count, member_array}`. |
| `profile-remove` | `synthetic-wifi-profile-removed` | Same `profile` layout as `profile-add`. |
| `gatekeeper-user-override` | `synthetic-gatekeeper-override` | `file_type` 1 gives `file` as an `es_file_t`; `file_type` 0 (a path only, read from `file.file_path`) is not covered. |
| `settime` | `synthetic-system-time-changed` | Empty payload. |
| `cs-invalidated` | `synthetic-code-signature-invalidated` | Empty payload; the message process is the process. |
| `kextload` / `kextunload` | `synthetic-kext-loaded` / `synthetic-kext-unloaded` | `identifier` only. |
| `get-task*` | `synthetic-task-*-port-requested` | `target` is a full process object; `type` 0. |
| `remote-thread-create`, `trace`, `proc-suspend-resume`, `signal` | `synthetic-remote-thread-created`, `synthetic-debugger-attached`, `synthetic-process-suspended`, `synthetic-process-killed` | `target` (and `signal.instigator`) are full process objects. |
| `pty-grant` / `pty-close` | `synthetic-pty-granted` / `synthetic-pty-closed` | `dev` as a number. |
| File types | `synthetic-hosts-file-written`, `synthetic-hard-link-created`, `synthetic-tool-copied`, `synthetic-log-truncated`, `synthetic-file-cloned`, `synthetic-setuid-bit-set`, `synthetic-owner-set-to-root`, `synthetic-file-hidden`, `synthetic-acl-set`, `synthetic-extended-attribute-set`, `synthetic-quarantine-removed`, `synthetic-files-exchanged`, `synthetic-volume-remounted` | `es_file_t` as for the core types. `copyfile.target_file` is null (new file). `setacl.acl` is not decoded. `remount.statfs` has only the mount names and file system type. |
| `chroot`, `xpc-connect`, `uipc-bind`, `uipc-connect` | `synthetic-process-changes-root`, `synthetic-xpc-service-connected`, `synthetic-unix-socket-bound`, `synthetic-unix-socket-connected` | Field names as in the structs. |

## Synthetic summary events

The 7 real summary events (`exec`, `authentication`, `sudo`, `od-group-set`, `tcc-modify`, `system_performance`, `log_collection`) all have the same shape: the body is `event.<event_type_name>` with `count` (integer), `start`, `end`, `last_message_uuid` (text) and `values` (0 to 3 text values; the keys are field paths of the base event). Jamf's summary field definitions are behind a login. The 4 synthetic cases use the envelope of the real `sudo_summary` and check shapes that the real events do not show.

| `event_type_name` | Case | Assumption or edge case | Confirm with a real event |
|---|---|---|---|
| `exit_summary` (10015) | `synthetic-number-and-boolean-values` | `values` can hold a number and a Boolean. | Value types in `values` |
| `open_summary` (10010) | `synthetic-base-type-not-mapped` | Jamf can summarize a type that the pack does not map. A text value with `"`, `:` and `,`. | That Jamf summarizes `open` |
| `bios_uefi_summary` (19004) | `synthetic-missing-fields` | No `end`, `last_message_uuid` or `values`. | Whether a field can be missing |
| `file_collection_summary` (19002) | `synthetic-count-as-text` | `count` as text (`"5"`). | The type of `count` |

The integration test `test_a_summary_of_every_telemetry_type_maps_to_base_event` also builds one summary for each base type in these cases and for 3 types that the pack does not map, and checks each in Cribl.
