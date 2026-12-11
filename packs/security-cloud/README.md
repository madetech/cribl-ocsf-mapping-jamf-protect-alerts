# Jamf Security Cloud to OCSF

## About this pack

This pack maps the Jamf Security Cloud **data streams** to OCSF 1.10.0. Jamf Security Cloud (Jamf Protect for mobile, network threat prevention and Jamf Connect ZTNA) sends these streams from macOS, iOS, iPadOS, Android and Windows devices.

| Data stream (`metadata.product`) | OCSF class (activity) |
|---|---|
| Threat Events Stream | Detection Finding (2004), Create |
| Network Traffic Stream, DNS lookups | DNS Activity (4003), Traffic |
| Device Data Stream | Device Inventory Info (5001), Collect |
| App Insights Stream | Software Inventory Info (5020), Collect: **one OCSF event per app** |
| Vulnerability Data Stream | Vulnerability Finding (2002): Create, Update or Close |
| ZTNA Events Stream | Network Activity (4001): Open (allowed) or Refuse (denied) |

Threat events, network traffic, device data, app insights and vulnerability data are checked against real events. ZTNA events are checked only against synthetic events, because Jamf publishes no ZTNA example; see `tests/cases/security-cloud/VALIDATION.md` in the source repository.

- An App Insights event with 77 apps gives 77 OCSF events. Each event has the device, one `package` (name, bundle ID, version) and that app's threats and permissions in `unmapped.app`.
- Threat severity: Jamf sends 2, 4, 6, 8 or 10. The pack sets `severity_id` to the value divided by 2 (2 is Informational, 10 is Critical).
- Network traffic events without a `dns` object, events from other streams, and events that are not JSON pass through unchanged with `jamf_ocsf_unsupported: true` and `jamf_ocsf_unsupported_reason`: `invalid_json` when `_raw` is not JSON (for example an event that the source event breaker cut), else `unsupported_event_type`.
- The pack has no sources, destinations or event breaking.
- Start with the `jamf_sc_dispatch` pipeline. It lists the supported streams and the pipeline for each one.

## Deployment

1. Install the pack.
2. Create a route with a filter that selects Jamf Security Cloud data stream events. Set its pipeline to `pack:cc-jamf-security-cloud-ocsf`.
3. Make sure each event has one data stream JSON document in `_raw`. The pack accepts the event with or without the `event` wrapper that Jamf adds to threat, network traffic and ZTNA events.

**Warning:** set **Max event bytes** on the source event breaker above your largest event, for example 1048576. The Cribl default is 51,200 bytes. A larger event arrives cut into pieces; each piece is not JSON, so the pack passes it through with `jamf_ocsf_unsupported_reason: invalid_json`, and the output has more events than the input.

Do not send Jamf Protect (macOS) alerts or Telemetry V2 events to this pack. Use `cc-jamf-protect-alerts-ocsf` and `cc-jamf-protect-telemetry-v2-ocsf`.

## Release notes

### Version 0.2.0 - 2026-12-11

- Unsupported events have a new field `jamf_ocsf_unsupported_reason`: `invalid_json` when `_raw` is not JSON (for example an event that the source event breaker cut at its Max event bytes), else `unsupported_event_type`.
- No mapping changes.

### Version 0.1.0 - 2026-12-09

- First version: six Jamf Security Cloud data streams. Five are checked against real events; ZTNA events are checked only against synthetic events.

## Contributing

See the source repository README for the test suite. The mapping rules are in `tests/cases/security-cloud/README.md`.

## License

MIT. See LICENSE.
