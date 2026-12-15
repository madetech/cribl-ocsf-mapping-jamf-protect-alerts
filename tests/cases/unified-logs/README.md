# Jamf Protect unified log golden cases

Golden cases for the pack `cc-jamf-protect-unified-logs-ocsf` (`packs/unified-logs/`). Each case is `GPUnifiedLogEvent/<prefix>-<name>/` with `input.json` (one unified log event) and `expected.json` (the exact OCSF 1.10.0 output).

| Prefix | Input |
|---|---|
| `real-` | A sanitised event from a real Jamf Protect 8.24 or 8.25 environment |
| `jamf-sample-` | Jamf's published `GPUnifiedLogEvent` sample (`reference/jamfprotect/alerts/samples/`, Protect 5.x) |
| `synthetic-` | Written for this repository from a real case; assumptions in [VALIDATION.md](VALIDATION.md) |

## Input format

A unified log filter (Jamf's [filter library](https://github.com/jamf/jamfprotect/tree/main/unified_log_filters) or custom: a name, tags and a `log` predicate) selects macOS unified log entries. Jamf sends each entry in the alert layout:

- `input.eventType`: `GPUnifiedLogEvent`. The dispatcher routes on it.
- `input.match.event`: the log entry: `subsystem`, `category` (can be empty), `process`, `processIdentifier`, `processImagePath`, `sender`, `senderImagePath`, `composedMessage`, `logLevel` (for example `DEFAULT`; not in Jamf's 2023 schema or sample), `timestamp` (epoch seconds with a fraction), `uuid`, `name` and `tags` (the filter's).
- `input.match.facts`: the filters that matched (usually one): `name`, `human`, `uuid`, `tags`, `severity`, `actions`, `matchReason`.
- `input.match`: `uuid`, `severity`, `tags`, `actions` (`Report`), `custom`, `context`, `version`.
- `input.host`: the Mac. `ips` can be an empty list.
- The forwarding envelope: `caid`, `certid`, and in Protect 8.x also `version`, `context` and `timestamp`.

The type is not the filter: every filter gives the same structure, so the pack has one pipeline for every filter and no rule depends on a filter name.

## Mapping rules

| OCSF field | Rule |
|---|---|
| `class_uid`, names | Base Event 0, category 0 Uncategorized, activity 99 Other. `activity_name` = `match.facts[0].name`, else `match.event.name`, else "Unified Log Entry". `type_uid` 99, `type_name` "Base Event: <activity_name>". |
| `time` | `match.event.timestamp` × 1000, rounded down. |
| `severity_id` | From `match.severity`: 0 Informational, 1 Low, 2 Medium, 3 High, else 0 Unknown. |
| `message` | `match.event.composedMessage`, unchanged. |
| `metadata` | `version` 1.10.0, `profiles` `["host"]`, `uid` = `match.event.uuid`, `event_code` = `eventType`, `logged_time` = envelope `timestamp` (when present), `product` Jamf Protect with `version` = `host.protectVersion` and `feature.name` "Unified Logging", `log_provider` "macOS Unified Log", `log_source` = `subsystem` (when not empty), `log_level` = `logLevel` (when present), `labels` = `match.tags` (when not empty). |
| `device` | From `host`, as in the alerts pack: `hostname`, first `ips` value (none when `ips` is empty or missing), `uid` = `provisioningUDID`, `uid_alt` and `hw_info.serial_number` = `serial`, `os` macOS (300) with `version` = `host.os`. |
| `actor.process` | Only when `processIdentifier` is present: `name` = `process`, `pid` = `processIdentifier`, `file` = `processImagePath` (Regular File). |
| `observables` | `device.hostname`, and `device.ip` when there is one. |
| `unmapped` | `caid`, `certid`, `planId`, `context_hd`, `context_clientid` (when present), `match_uuid`, `filters` = `match.facts` as Jamf sends them, `unified_log` = `category` (when not empty), `sender`, `sender_image_path`, `name`. |

## Cases

| Case | Filter | What it covers |
|---|---|---|
| `real-dns-settings-enabled` | Lockdown - DNS Settings Modified | Protect 8.25, with IP, empty `category` |
| `real-dns-settings-enabled-protect-8-24` | Lockdown - DNS Settings Modified | Protect 8.24 |
| `real-dns-settings-enabled-no-ip` | Lockdown - DNS Settings Modified | `ips: []` |
| `real-dns-settings-enabled-no-ip-protect-8-24` | Lockdown - DNS Settings Modified | `ips: []`, Protect 8.24 |
| `real-lock-screen-unlock-failure` | Lockdown - Lock Screen Unlock Failure | Category `Standard`, message `authFailWithMessage:` |
| `real-lock-screen-unlock-failure-attempt-count` | Lockdown - Lock Screen Unlock Failure | Message `authFailWithMessage:numFailedAttempts:` |
| `real-lock-screen-unlock-failure-attempt-count-no-ip` | Lockdown - Lock Screen Unlock Failure | `ips: []` |
| `real-lock-screen-unlock-failure-protect-8-24` | Lockdown - Lock Screen Unlock Failure | Protect 8.24 |
| `jamf-sample-xprotect-scan` | XProtect Remediator Scan Activity | JSON text message; envelope `{caid, certid, input}` only; no `logLevel`, no `planId` |
| `synthetic-two-filters-matched` | Lock Screen Unlock Failure + a custom filter | Two `facts`: the first gives `activity_name`, both stay in `unmapped.filters` |
| `synthetic-filter-without-tags` | A custom filter | `tags: []`: no `metadata.labels` |
| `synthetic-ips-field-missing` | DNS Settings Modified | No `ips` field: no `device.ip` |
| `synthetic-log-level-error` | DNS Settings Modified (second predicate branch, `nesessionmanager`) | `logLevel` `ERROR` |
