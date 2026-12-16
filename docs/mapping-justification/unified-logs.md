# Unified logs pack: why every event maps to Base Event

Pack: `cc-jamf-protect-unified-logs-ocsf`. Field rules: `tests/cases/unified-logs/README.md`. General rules: [README.md](README.md).

## The event

macOS writes most system and app logging to the **unified log**. A **unified log filter** in the Jamf Protect plan is a name, optional tags, and a predicate in the syntax of the macOS `log` command, for example `subsystem == "com.apple.networkextension" AND process == "nehelper"`. Filters come from Jamf's public filter library, or an administrator writes them.

When a log entry on a Mac matches a filter, Jamf Protect sends it as a `GPUnifiedLogEvent`. The event has:
- the entry: message, subsystem, category, process, log level and time;
- the filter that matched: name, tags and ID;
- the action `Report` and severity 0.

Examples from real data:
- "Lockdown - Lock Screen Unlock Failure": a wrong password at the lock screen;
- "Lockdown - DNS Settings Modified": a DNS settings configuration was turned on in the network settings.

| Jamf `eventType` | OCSF class | Activity |
|---|---|---|
| `GPUnifiedLogEvent`, every filter | Base Event (0) | Other (99), `activity_name` = the filter name |

## Base Event (0) as a log record

**OCSF definition:** "The base event is a generic and concrete event … it could be used to log events that are not otherwise defined by the schema."

**Why this class:**

- The event is a *log record*: a line of text that a filter selected. The pack maps it as a record, with each OCSF field that a log record has:
  - `message` = the log message, unchanged;
  - `actor.process` = the process that wrote the entry;
  - `metadata.log_provider` "macOS Unified Log", `metadata.log_source` = the subsystem, `metadata.log_level` = the log level;
  - `metadata.labels` = the filter tags;
  - `activity_name` = the filter name, so that a SIEM search by filter is simple.
- **The meaning depends on the filter.** A filter can select anything: lock screen failures, firewall log lines, Jamf Connect privilege elevation, AirDrop transfers, or a custom filter that nobody has seen. One fixed class could not be correct for every filter.
- **Base Event makes no claim about the meaning.** Every log entry fills it without the pack parsing the message.

**Why not:**

| Class | Why not |
|---|---|
| Detection Finding (2004) | A filter match is not a detection: every real event had severity 0 and the action `Report`, and filters are collection rules, not analytics. As findings, routine log lines (for example each DNS settings message) would fill the SIEM's finding views. The alerts pack keeps `GPUnifiedLogEvent` as a finding when it arrives in the *alert* stream with an analytic, see [alerts.md](alerts.md). |
| Event Log Activity (1008) | Reports actions on the logging *service* itself (clear, stop, rotate, export logs), not the content of a log entry. |
| A class for each filter, for example Authentication for "Lock Screen Unlock Failure" | Each rule would depend on a filter name and on the message text, which Apple can change. A new or custom filter would have no mapping and would be dropped. Also, the message does not have the fields that those classes need (for example the user for Authentication). |
| The Telemetry V2 classes | Jamf has removed filters for activity that Telemetry V2 now reports (for example login window, sudo and Gatekeeper). Where both exist, Telemetry V2 gives the structured event in its activity class, and the unified log gives the raw log line. |

**What a SIEM rule can do with it:** filter on `activity_name` (the filter), `metadata.labels` (its tags), `metadata.log_source` and `message`. To raise a detection from a filter, for example many lock screen failures on one Mac, write the rule on these fields.
