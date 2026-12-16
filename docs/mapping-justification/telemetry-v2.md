# Telemetry V2 pack: why each event type maps to its class

Pack: `cc-jamf-protect-telemetry-v2-ocsf`. Field rules: `tests/cases/telemetry-v2/README.md`. General rules: [README.md](README.md).

## The events

Telemetry V2 is raw activity from the Mac. Most event types are **Apple Endpoint Security (ES)** messages: macOS sends them to Jamf Protect when a process does something, and Jamf forwards them as they are, with the Jamf envelope. The event type names and numbers are Apple's (`ESTypes.h`). A few types are **Jamf collection events** (9001–9004), which Jamf Protect itself creates, and **summary events**, which count similar events.

None of these events is a judgement by a security product, so nearly all of them map to activity classes (rule 2 of the general rules). The exception is XProtect, which is a detection by Apple's malware engine.

| OCSF class | Types | Section |
|---|---|---|
| Process Activity (1007) | 24 | [link](#process-activity-1007) |
| File System Activity (1001) | 18 | [link](#file-system-activity-1001) |
| Authentication (3002) | 12 | [link](#authentication-3002) |
| Account Change (3001) | 8 | [link](#account-change-3001) |
| Group Management (3006) | 5 | [link](#group-management-3006) |
| Device Config State Change (5019) | 5 | [link](#device-config-state-change-5019) |
| Authorize Session (3003) | 3 | [link](#authorize-session-3003) |
| Kernel Extension Activity (1002) | 2 | [link](#kernel-extension-activity-1002) |
| Scheduled Job Activity (1006) | 2 | [link](#scheduled-job-activity-1006) |
| Detection Finding (2004) | 2 | [link](#detection-finding-2004) |
| Device Inventory Info (5001) | 2 | [link](#device-inventory-info-5001) |
| Live Evidence Info (5040) | 2 | [link](#live-evidence-info-5040) |
| Base Event (0) | every `<type>_summary` | [link](#base-event-0-summary-events) |

---

## Process Activity (1007)

**OCSF definition:** "Process Activity events report when a process launches, injects, opens or terminates another process, successful or otherwise." Activities: Launch, Terminate, Open, Inject, Set User ID.

| Type | What it is, and when macOS sends it | Activity |
|---|---|---|
| `exec` | A process runs a new program (`execve`, `posix_spawn`). Sent for every program start. | Launch (1) |
| `fork` | A process makes a copy of itself (`fork`). Sent before the child runs a program. | Launch (1) |
| `exit` | A process ends. | Terminate (2) |
| `setuid`, `seteuid`, `setreuid` | A process changes its user ID, for example a setuid tool that drops or takes root. | Set User ID (5) |
| `setgid`, `setegid`, `setregid` | A process changes its group ID. | Other (99) "Set Group ID" |
| `get-task` | A process gets the task control port of another process. This gives full control of it; debuggers and injection tools do this. | Open (3) |
| `get-task-name`, `get-task-read`, `get-task-inspect` | A process gets a less powerful port of another process (name, read-only, inspect). | Open (3) |
| `remote-thread-create` | A process starts a thread inside another process: code injection. | Inject (4) |
| `trace` | A process attaches to another process to trace it (`ptrace`). | Other (99) "Trace" |
| `proc-suspend-resume` | A process suspends or resumes another process, or shuts down its sockets. | Other (99) "Suspend or Resume" |
| `signal` | A process sends a signal to another process (for example `kill`). | Other (99) "Signal" |
| `cs-invalidated` | The code signature of a running process becomes invalid, for example after its code pages change. | Other (99) "Code Signature Invalidated" |
| `pty-grant`, `pty-close` | A process gets or closes a pseudo-terminal: a terminal session starts or ends (Terminal, `sshd`, a reverse shell). | Other (99) "PTY Grant" / "PTY Close" |
| `chroot` | A process changes its root folder. | Other (99) "Change Root" |
| `xpc-connect` | A process connects to an XPC service (macOS inter-process communication). | Other (99) "XPC Connect" |
| `uipc-bind`, `uipc-connect` | A process binds or connects a UNIX domain socket (local communication through a socket file). | Other (99) "Socket Bind" / "Socket Connect" |

**Why this class:**

- In each event a process acts on a process: on another process (`get-task`, `remote-thread-create`, `signal`, `trace`), or on itself (`exit`, `setuid`, `chroot`).
- Process Activity is the class whose subject is a process (`actor.process`) and whose object is a process (`process`).
- OCSF's own activities match the most important types directly: Launch, Terminate, Open (as Windows `OpenProcess` gets a handle, `get-task` gets a port), Inject, and Set User ID.

**Why "Other" for some types:** the class fits, but OCSF 1.10.0 has no activity for a group ID change, a trace, a signal, a code-signature change, a pseudo-terminal, a root change or local communication. OCSF says to use 99 with a descriptive `activity_name` in this case. The details go to `unmapped` (for example `unmapped.ids`, `unmapped.signal.sig`).

**Why not:**

| Class | Why not |
|---|---|
| Kernel Activity (1003) | For a process that creates, reads or deletes a *kernel resource*. A task port is a kernel object, but the security fact is "process A got control of process B", and Process Activity holds both processes. |
| Memory Activity (1004) | For memory pages, buffer overflows and DEP. `remote-thread-create` injects code, and Process Activity has the activity Inject for that. |
| Script Activity (1009) | Needs the script content. `exec` has the command line, not the script. |
| Network Activity (4001) | For network connections. `xpc-connect` and `uipc-*` are local communication on the Mac, with no network endpoint. OCSF 1.10.0 has no class for communication between processes, so the process view is the nearest. |
| Detection Finding (2004) | `cs-invalidated`, `get-task` and `remote-thread-create` are signs of attack, but macOS reports the activity, not a detection. SIEM rules make the detection. |

---

## File System Activity (1001)

**OCSF definition:** "File System Activity events report when a process performs an action on a file or folder." Activities include Create, Update, Delete, Rename, Set Attributes, Set Security, Mount and Unmount.

| Type | What it is, and when macOS sends it | Activity |
|---|---|---|
| `create` | A file or folder is created. | Create (1) |
| `link` | A hard link (a second name for a file) is created. | Create (1) |
| `copyfile` | A file is copied with `copyfile` (Finder and many apps). | Create (1) |
| `clone` | A file is cloned (an APFS copy that shares storage). | Create (1) |
| `write` | A file is written. | Update (3) |
| `truncate` | A file is truncated (its size is cut). | Update (3) |
| `rename` | A file or folder is renamed or moved. | Rename (5) |
| `unlink` | A file is deleted. | Delete (4) |
| `setmode` | File permissions change (`chmod`), for example a setuid bit is set. | Set Security (7) |
| `setowner` | The file owner changes (`chown`). | Set Security (7) |
| `setacl` | The access control list of a file changes. | Set Security (7) |
| `setflags` | File flags change (`chflags`), for example "hidden" or "immutable". | Set Attributes (6) |
| `setextattr`, `deleteextattr` | An extended attribute is set or removed, for example `com.apple.quarantine`. | Set Attributes (6) |
| `exchangedata` | Two files swap their contents. | Other (99) "Exchange Data" |
| `mount` | A volume is mounted (a disk image, a USB drive, a network share). | Mount (12) |
| `unmount` | A volume is unmounted. | Unmount (13) |
| `remount` | A mounted volume is mounted again with other options. | Other (99) "Remount" |

**Why this class:**

- Each event is a process acting on a file, a folder or a volume mount point, which is the class definition.
- OCSF has activities that match closely:
  - ownership, permissions and ACLs are *security* properties (Set Security);
  - flags and extended attributes are other *attributes* (Set Attributes);
  - Mount and Unmount are activities of this class.

**Why Create for `link`, `copyfile` and `clone`:** each one makes a new file. The source file goes into `file`, and the new file into `file_result`.

**Why Update for `write` and `truncate`:** both change the content of a file that exists.

**Why not:**

| Class | Why not |
|---|---|
| Device Config State Change (5019) | Not for `mount`: a mount is a file system action. Removable media *policy* decisions come from the alerts pack (`auth-mount`, Device Control). |
| Datastore Activity (6005) | For cloud data stores such as S3 or RDS, not local files. |
| Detection Finding (2004) | Not for `deleteextattr` of `com.apple.quarantine`: removing the quarantine flag is a known evasion, but the event is an attribute change. A SIEM rule makes the detection. |

---

## Authentication (3002)

**OCSF definition:** "Authentication events report authentication session activities, including user attempts to log on or log off, regardless of success, as well as other key stages within the authentication process." Activities include Logon, Logoff and Account Switch.

| Type | What it is, and when macOS sends it | Activity |
|---|---|---|
| `authentication` | An authentication attempt: Open Directory password, Touch ID, a token (smart card) or Auto Unlock (Apple Watch). Sent for success and failure. | Logon (1) |
| `login-login`, `login-logout` | A login or logout through `/usr/bin/login` (a terminal login). See the note below. | Logon (1) / Logoff (2) |
| `lw-session-login`, `lw-session-logout` | A user logs in or out at the login window (a graphical session). | Logon (1) / Logoff (2) |
| `lw-session-unlock` | A user unlocks the screen. | Logon (1), logon type Unlock |
| `lw-session-lock` | The screen locks. | Other (99) "Lock" |
| `openssh-login`, `openssh-logout` | An SSH login or logout. | Logon (1) / Logoff (2) |
| `screensharing-attach`, `screensharing-detach` | A remote Screen Sharing session starts or ends. | Logon (1) / Logoff (2) |
| `su` | A user changes to another account with `su`. | Account Switch (7) |

**Why this class:**

- Each event is a logon, a logoff, or a step of authentication.
- OCSF has the fields that a SOC needs for this:
  - `logon_type` (Interactive, Remote Interactive, Unlock);
  - `service` (`loginwindow`, `sshd`, Screen Sharing, `su`);
  - `src_endpoint` (the remote IP for SSH and Screen Sharing);
  - `status` with success or failure.
- OCSF's own logon type 7 is "Unlock", so a screen unlock is a Logon with that type.
- Account Switch is the OCSF activity for `su`.

**Why "Other" for `lw-session-lock`:** a screen lock ends no session and authenticates nobody, but it belongs with the unlock in the same session history. OCSF has no Lock activity in this class.

**Why not:**

| Class | Why not |
|---|---|
| Authorize Session (3003) | Reports the privileges given to a session *after* login. These events are the logon itself. `sudo` is in that class; see below. |
| Account Change (3001) | Has Lock and Unlock activities, but those mean an *account* is locked out (for example after failed passwords), not a screen lock. |
| Network Activity (4001) | Would record only the SSH or Screen Sharing *connection*. The event is the user's authentication on that connection, and the source IP stays in `src_endpoint`. |

**Known issue:** Apple defines `login-login` as a login through `/usr/bin/login`, but the pack sets `service` to `loginwindow`, and the synthetic case uses the `loginwindow` process. The class and activity are correct; the service name is not. A fix is tracked separately.

---

## Account Change (3001)

**OCSF definition:** "Account Change events report when specific user account management tasks are performed, such as a user/role being created or role assigned, changed, deleted, renamed, disabled, enabled, locked out or unlocked."

| Type | What it is, and when macOS sends it | Activity |
|---|---|---|
| `od-create-user` | A local user account is created in Open Directory. | Create (1) |
| `od-delete-user` | A user account is deleted. | Delete (6) |
| `od-disable-user`, `od-enable-user` | A user account is disabled or enabled. | Disable (5) / Enable (2) |
| `od-modify-password` | A user's password changes. | Password Change (3) |
| `od-attribute-set` | An attribute of a user record is set, for example the full name or the login shell. | Other (99) "Set Attribute" |
| `od-attribute-value-add`, `od-attribute-value-remove` | A value is added to or removed from an attribute of a record. | Other (99) "Add Attribute Value" / "Remove Attribute Value" |

**Why this class:** the events are account management tasks in the class definition, and most have an OCSF activity of the same name (Create, Delete, Disable, Enable, Password Change). An attribute change is also an account change, but OCSF has no activity for it, so it uses Other with the Open Directory name.

**Why not:**

| Class | Why not |
|---|---|
| Entity Management (3004) | For actions at a *management console* or by a managed client on managed entities. These are changes to the Mac's own local directory. |
| User Access Management (3005) | For changes to a user's *privileges*. On macOS, administrator rights come from group membership, which is Group Management. |
| Group Management (3006) | The `od-attribute-value-*` events can target a group record as well as a user record. Most attribute changes concern users, so the pack keeps one class; the record type is in `unmapped.open_directory`. |

---

## Group Management (3006)

**OCSF definition:** "Group Management events report lifecycle management of a group, as well as privileges, roles, and resources associated with the group."

| Type | What it is, and when macOS sends it | Activity |
|---|---|---|
| `od-group-add` | A user is added to a local group, for example `admin`. | Add User (3) |
| `od-group-remove` | A user is removed from a group. | Remove User (4) |
| `od-group-set` | The whole member list of a group is replaced. | Update (9) |
| `od-create-group`, `od-delete-group` | A local group is created or deleted. | Create (6) / Delete (5) |

**Why this class:** these are group lifecycle and membership events, and OCSF has an activity for each one. OCSF says to use Update for a change of several members at one time, which is what `od-group-set` does.

**Why not:**

| Class | Why not |
|---|---|
| User Access Management (3005) | Adding a user to `admin` gives administrator rights, but OCSF models the event as a group membership change: the group and the user are both in the event. A SIEM rule on `group.name = admin` finds privilege grants. |
| Account Change (3001) | The user account itself does not change. |

---

## Authorize Session (3003)

**OCSF definition:** "Authorize Session events report privileges, groups or roles assigned to a new user session, usually at login time." Activities: Assign Privileges, Assign Groups, Assign Roles.

| Type | What it is, and when macOS sends it | Activity |
|---|---|---|
| `sudo` | A user runs a command as another user (usually root) with `sudo`. Sent for success and failure. | Assign Privileges (1) |
| `authorization-petition` | A process asks macOS Authorization Services for rights, for example an installer asks for `system.install.root.admin`. | Other (99) "Petition" |
| `authorization-judgement` | Authorization Services decides on the rights request: granted or denied, right by right. | Assign Privileges (1) |

**Why this class:**

- The security fact in each event is that *elevated privileges are given, or asked for, for one action or session*.
- The `privileges` field holds the rights: the target account for `sudo`, the right names for Authorization Services.
- The status holds whether the system gave them.
- A petition is the request before the decision. It is not a grant, so it uses Other "Petition".

**Why not:**

| Class | Why not |
|---|---|
| Authentication (3002) | `sudo` asks for a password, but the event is about the privilege, not the logon. `su` is in Authentication (Account Switch), because it changes the user of the session; `sudo` runs one command with other privileges. |
| User Access Management (3005) | Reports a *lasting* change to a user's privileges. A `sudo` grant applies to one command. |
| Process Activity (1007) | The command that `sudo` runs is also reported as an `exec`. This event adds who gave which privilege. |

---

## Device Config State Change (5019)

**OCSF definition:** "Device Config State Change events report state changes that impact the security of the device." Activities: Log, Collect.

| Type | What it is, and when macOS sends it | Activity |
|---|---|---|
| `tcc-modify` | A **TCC** (Transparency, Consent and Control) permission changes. TCC is the macOS privacy database that decides which apps may use the camera, microphone, screen recording, Accessibility, Full Disk Access and other protected resources. Sent when a permission is granted, denied or reset: by a user at a prompt or in System Settings, by an MDM privacy (PPPC) profile, or with `tccutil`. | Log (1) |
| `profile-add`, `profile-remove` | A configuration profile is installed, updated or removed. Profiles set device settings and security policy, for example Wi-Fi, FileVault, firewall or privacy permissions. | Log (1) |
| `gatekeeper-user-override` | A user tells Gatekeeper to open a file that it blocked ("Open Anyway"). | Log (1) |
| `settime` | The system clock is set. | Log (1) |

**Why this class:**

- Each event changes the security state of the Mac:
  - giving an app Full Disk Access or Accessibility widens what that app can do;
  - a profile can turn controls on or off;
  - a Gatekeeper override lets unchecked code run;
  - a clock change affects certificate checks, time-based controls and log order.
- None of these is an action on a file or a process. Each is a change of device configuration that matters for security, which is the definition of 5019.
- The class has `actor` (who made the change) and `message`. For profiles it also has `policy`, which holds the profile name and identifier.

**Why activity Log:** macOS reports each change when it happens. Collect is for state that a tool *collects* on a schedule.

**Why not, for `tcc-modify`:**

| Class | Why not |
|---|---|
| Authorize Session (3003) | Reports privileges given to a *user session at login*. A TCC permission belongs to an *app*, lasts after logout, and is not part of a login. |
| User Access Management (3005) | Reports changes to a *user's* privileges. TCC grants a permission to an app identity (bundle ID, path or signing requirement), not to a user account. |
| Account Change (3001) / Entity Management (3004) | No account changes, and no management console action is reported. An MDM may have sent the PPPC profile, but the event is the change on the Mac. |
| Application Lifecycle (6002) | Reports install, remove, start and stop of an app. The app's permission changes, not the app. |
| File System Activity (1001) | macOS stores TCC in a database file, but Endpoint Security reports the meaning of the change (service, right, app), not a file write. |
| Detection Finding (2004) | Nothing detected anything. A grant of Full Disk Access to an unknown app is a strong signal, but the detection is a SIEM rule on this event. |

**Why not, for the other types:**

| Class | Why not |
|---|---|
| Device Config State (5002) | Reports a *snapshot* or assessment of configuration (for example CIS results). These events are *changes*. |
| Application Lifecycle (6002) | A configuration profile is not an application. |
| Detection Finding (2004) | A Gatekeeper override is a user decision, not a detection; Gatekeeper's own block comes from the alerts pack (`GPGatekeeperEvent`). |
| Base Event (0) | `settime` fits 5019, because the clock is part of the device's security state. |

---

## Kernel Extension Activity (1002)

**OCSF definition:** "Kernel Extension events report when a driver/extension is loaded or unloaded into the kernel." Activities: Load, Unload.

| Type | What it is, and when macOS sends it | Activity |
|---|---|---|
| `kextload`, `kextunload` | A kernel extension (kext) is loaded into or unloaded from the macOS kernel. | Load (1) / Unload (2) |

**Why this class:** the class has exactly this definition and these two activities.

**Why not:**

| Class | Why not |
|---|---|
| Module Activity (1005) | For modules (libraries) that a process loads in user space. |
| Kernel Activity (1003) | For a process acting on kernel *resources*, not for loading code into the kernel. |

---

## Scheduled Job Activity (1006)

**OCSF definition:** "Scheduled Job Activity events report activities related to scheduled jobs or tasks." Activities include Create and Delete.

| Type | What it is, and when macOS sends it | Activity |
|---|---|---|
| `btm-launch-item-add` | Background Task Management (macOS 13 and later) registers a login item, launch agent or launch daemon: a program that `launchd` starts at login, at boot or on a schedule. | Create (1) |
| `btm-launch-item-remove` | Such an item is removed. | Delete (3) |

**Why this class:**

- Launch agents and daemons are the macOS way to run a job at start-up or on a schedule. They are also the most common persistence method for macOS malware.
- OCSF's `job` object has the type Launchd (`type_id` 4) for these jobs.
- The event gives the job name and its plist file.

**Why not:**

| Class | Why not |
|---|---|
| File System Activity (1001) | The plist file is written too, and a `create` event reports that. This event reports the *registration* of the job, which is the persistence. |
| Application Lifecycle (6002) | Reports install and remove of an application, not the registration of a background job. |

---

## Detection Finding (2004)

**OCSF definition:** "A Detection Finding describes detections or alerts generated by security products using correlation engines, detection engines or other methodologies."

| Type | What it is, and when macOS sends it | Activity |
|---|---|---|
| `xp-malware-detected` | XProtect, Apple's built-in malware engine, detects malware in a file. | Create (1) |
| `xp-malware-remediated` | XProtect removes the malware, or fails to. | Create (1) |

**Why this class:**

- XProtect is a security product with a detection engine (signatures), and these events are its judgements, which is the class definition.
- The finding has the analytic (XProtect, with the signature version), the `malware` object and the file as evidence.

**Why not:**

| Class | Why not |
|---|---|
| File System Activity (1001) | No file action is reported, only the verdict. |
| A Create, then Update or Close of one finding | Apple sends detection and remediation as two events, and the pack does not join them. So each is its own finding. The remediation's status is Resolved when it succeeded. |

---

## Device Inventory Info (5001)

**OCSF definition:** "Device Inventory Info events report device inventory data that is either logged or proactively collected." Activities: Log, Collect.

| Type | What it is, and when Jamf sends it | Activity |
|---|---|---|
| `bios_uefi` (Jamf 9004) | Jamf Protect collects the Mac's firmware version and CPU architecture. | Collect (2) |
| `system_performance` (Jamf 9001) | Jamf Protect collects the hardware model and performance figures (tasks, memory pages). | Collect (2) |

**Why this class:**

- Jamf Protect collects these facts about the device itself, which is the class definition.
- The OCSF `device` object has fields for them: `hw_info.bios_ver`, `cpu_architecture`, `model`.
- The activity is Collect because Jamf gathers the data, not a change event.

**Why not:**

| Class | Why not |
|---|---|
| Device Config State (5002) | For configuration and compliance assessments. Firmware version and model are inventory. |
| A performance class | OCSF 1.10.0 has no class for system performance. The figures stay in `unmapped.system_performance`, with the device. |

---

## Live Evidence Info (5040)

**OCSF definition:** "Data collected directly from devices that represents forensic information pulled, queried, or discovered from devices that may indicate malicious activity. … When mapping raw telemetry data users should select Query Evidence and then the appropriate child object that best matches the evidence type." Activity: Query.

| Type | What it is, and when Jamf sends it | Activity |
|---|---|---|
| `file_collection` (Jamf 9002) | Jamf Protect collects the contents of a file from the Mac, for example a crash report or a diagnostic report, as the plan's collection settings ask. | Query (1) |
| `log_collection` (Jamf 9003) | Jamf Protect collects lines from log files on the Mac. | Query (1) |

**Why this class:**

- These are evidence pulled from the device for investigation, which is the class definition.
- OCSF says to use `query_evidence` with the matching child object: here a File (query type 2), with the path, size and contents.

**Why not:**

| Class | Why not |
|---|---|
| File System Activity (1001) | No process acted on the file; Jamf collected it. |
| Event Log Activity (1008) | Reports actions on the logging *service* (clear, stop, rotate), not log content. |
| Device Inventory Info (5001) | The content is evidence about events, not facts about the device. |

---

## Base Event (0): summary events

**OCSF definition:** "The base event is a generic and concrete event … it could be used to log events that are not otherwise defined by the schema."

| Type | What it is, and when Jamf sends it | Activity |
|---|---|---|
| `<type>_summary`, for example `exec_summary`, `sudo_summary`, `system_performance_summary` | Jamf Protect "summarizes materially similar events" to limit volume. Instead of many events of one type with the same key values (for example the same signing ID), it sends one summary with `count`, the time window (`start`, `end`), the key values and the ID of the last event. The number is the base type's number + 10000. | Other (99), `activity_name` = the summary name |

**Why this class:**

- A summary describes *many* events, not one, and it has no process, file or user object of its own: only the key values that Jamf chose.
- Base Event has the OCSF fields for aggregates (`count`, `start_time`, `end_time`), and it needs no object that the summary cannot fill.
- One pipeline maps every summary type, so a summary of any type, mapped or not, gives valid OCSF.

**Why not the class of the summarized type** (for example Process Activity for `exec_summary`):

- That class would say that *one* process started, at one time.
- Process Activity requires a `process` with a process ID, and the summary has none. The output would not be valid OCSF unless the pack invented an ID.
- The link to the real events stays: `metadata.correlation_uid` holds the ID of the last summarized event.
