# Unified log cases: validation status

## Checked against real events

8 sanitised real events from 2 filters of Jamf's filter library (Lock Screen Unlock Failure and Modification of DNS Settings, named "Lockdown - …" in the source plan), chosen from 222 real events: one event per combination of filter, IP present or not, Protect version and message form. All 222 events were `GPUnifiedLogEvent`, matched 1 filter, had severity 0, action Report, `logLevel` `DEFAULT` and a plain-text message.

## Jamf sample

`jamf-sample-xprotect-scan` is Jamf's published sample (Protect 5.x, 2023). Jamf has since removed the XProtect Remediator filter from its library, because Telemetry now reports that activity.

## Synthetic cases

Each synthetic case changes one real case. They test paths that the real events do not take.

| Case | Change from the real case | Assumption | Confirm with a real event |
|---|---|---|---|
| `synthetic-two-filters-matched` | A second fact (a custom filter with tags `custom`, `authentication`); `match.tags` holds the tags of both filters. | One entry can match two filters and Jamf sends one event with two facts. | `match.facts` length and `match.tags` |
| `synthetic-filter-without-tags` | A custom filter with `tags: []` in the event, the fact and the match. | A filter with no tags gives empty lists. | `tags` of a filter with no tags |
| `synthetic-ips-field-missing` | No `host.ips` field. | Jamf can leave out `ips` (the real events have `ips: []`). | `host.ips` |
| `synthetic-log-level-error` | `logLevel` `ERROR`, process `nesessionmanager` and a message from the second branch of the DNS Settings filter predicate. | Jamf writes the other macOS log levels in upper case like `DEFAULT` (`INFO`, `DEBUG`, `ERROR`, `FAULT`). | `logLevel` values |
