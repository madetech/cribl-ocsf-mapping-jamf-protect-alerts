# Jamf Protect unified logs to OCSF

## About this pack

This pack maps Jamf Protect **unified log** events to OCSF 1.10.0. A unified log filter in the Jamf Protect plan selects macOS unified log entries (a name, tags and a `log` predicate). Jamf sends each matched entry as an event with `eventType` `GPUnifiedLogEvent`.

| Jamf `eventType` | OCSF class |
|---|---|
| `GPUnifiedLogEvent` (every filter: Jamf's filter library or custom) | Base Event (0), activity Other (99), `activity_name` = the filter name |

A unified log entry is a log record, not a detection, so the pack does not make it a finding. Each output event has:

- `message`: the log message (`composedMessage`), as Jamf sends it: plain text, JSON text, or `<private>` where macOS redacted it.
- `actor.process`: the process that wrote the entry (name, PID, executable).
- `metadata.log_provider` "macOS Unified Log", `metadata.log_source` = the subsystem, `metadata.log_level` = the log level (for example `DEFAULT`), `metadata.labels` = the filter tags.
- `device`: the Mac.
- `unmapped.filters`: the filters that matched, as Jamf sends them (name, ID, tags, severity, actions).

Severity comes from the Jamf match severity (0 is Informational).

Checked against 8 real events from 2 filters (Lock Screen Unlock Failure, DNS Settings Modified), Jamf's published XProtect sample, and 4 synthetic events (two filters, no tags, no IP field, log level `ERROR`); see `tests/cases/unified-logs/VALIDATION.md` in the source repository.

- Events with another `eventType`, and events that are not JSON, pass through unchanged with `jamf_ocsf_unsupported: true` and `jamf_ocsf_unsupported_reason` (`unsupported_event_type` or `invalid_json`).
- The pack has no sources, destinations or event breaking.
- Start with the `jamf_ul_dispatch` pipeline.

## Deployment

1. Install the pack.
2. Create a route with a filter that selects the Jamf Protect unified log events, for example from a source that reads only the unified log folder. Set its pipeline to `pack:cc-jamf-protect-unified-logs-ocsf`.
3. Make sure each event has one JSON document in `_raw`. The pack accepts the event with or without the Jamf forwarding envelope (`{caid, certid, input, …}`).

**Warning:** set **Max event bytes** on the source event breaker above your largest event, for example 1048576. The Cribl default is 51,200 bytes. A larger event arrives cut into pieces; each piece is not JSON, so the pack passes it through with `jamf_ocsf_unsupported_reason: invalid_json`.

Do not send Jamf Protect alerts or Telemetry V2 events to this pack. Use `cc-jamf-protect-alerts-ocsf` and `cc-jamf-protect-telemetry-v2-ocsf`. The alerts pack also maps `GPUnifiedLogEvent`, as a Detection Finding, for a unified log event that arrives with the alerts.

## Release notes

### Version 0.1.0 - 2026-12-15

- First version: every Jamf Protect unified log filter event (`GPUnifiedLogEvent`) to OCSF Base Event as a log record. Checked against real events from 2 filters, Jamf's XProtect sample, and 4 synthetic events.

## Contributing

See the source repository README for the test suite. The mapping rules are in `tests/cases/unified-logs/README.md`.

## License

MIT. See LICENSE.
