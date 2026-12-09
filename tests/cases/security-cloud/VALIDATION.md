# Jamf Security Cloud cases: validation status

## Checked against real events

One sanitised real event per stream: `threat-events`, `network-traffic`, `device-data`, `app-insights`, `vulnerability-data`. The sanitising changed IDs, names, email addresses, IP addresses and the MAC address. It did not change the structure or the field names.

## Synthetic: ZTNA events

Jamf publishes no ZTNA Events Stream example. The two `synthetic-` cases come from the field list in Jamf's documentation ("Access Events Detected from Jamf Security Cloud", learn.jamf.com). Check the assumptions below against the first real ZTNA event, then replace the synthetic cases or add a `real-` case.

| Assumption | Source |
|---|---|
| `metadata.product` is "ZTNA Events Stream" and `metadata.schemaVersion` is "1.0". | Jamf documentation |
| The event is inside an `event` wrapper, as threat and network traffic events are. The pack accepts it with or without the wrapper. | Assumed |
| `account`, `device`, `user` have the same shape as in network traffic events. `device.os` is a string such as "MAC_OS 26.7.1". | Assumed |
| `signatureId` is {`id`, `name`}; the values "3" and "ZTNA Event" are invented. | Shape: Jamf documentation. Values: assumed |
| `action` is ALLOW or DENY. | Jamf documentation |
| `riskDetails` is {`deviceRiskIndex`, `appRiskIndexThreshold`} with string values. | Names: Jamf documentation. Types: assumed |
| `blockReason` is present only when `action` is DENY. The value RISK_BASED_ACCESS_APP_BLOCKED is from the documentation list. | Jamf documentation |
| `timestamp` is ISO 8601 with milliseconds and `Z`. | Assumed, as in the other wrapped streams |

## Notes on Jamf data

- The Jamf threat sample (`jamf-sample-sideloaded-app`) has `destination.ip: "ip"`, a placeholder that is not an IP address. The pack leaves an invalid IP out of `evidences[].dst_endpoint` and keeps the host name and port.
- The real vulnerability event has `consoleUrl` "https://radar.nullhttps://nvd.nist.gov/…". Jamf sends this broken URL. The pack keeps it unchanged in `unmapped.consoleUrl`, and uses `cve.consoleUrl` for `cve.references`.
- Jamf documents HTTP fields for the Network Traffic Stream. No HTTP example exists, so the pack maps only events with a `dns` object. Other network traffic events pass through with `jamf_ocsf_unsupported: true`.
