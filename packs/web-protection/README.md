# Jamf web protection to OCSF (planned)

This folder is a placeholder. The pack does not exist yet.

- Pack ID: `cc-jamf-protect-web-protection-ocsf`
- Source data: Jamf Security Cloud data streams (web protection) from macOS and iOS devices: `NetworkTrafficStream` (DNS and network traffic) and `ThreatEventsStream` (threat detections).
- Likely OCSF classes: `NetworkTrafficStream`: DNS Activity (4003) or Network Activity (4001). `ThreatEventsStream`: Detection Finding (2004).

## Before the pack starts

- `reference/jamfprotect/web_protection/samples/` holds Jamf's two published samples (schema 1.0, 2020). They can be the first `jamf-sample-` cases. Real, sanitised events are needed to confirm the current format. The device fields include iOS, so the device mapping differs from the macOS-only packs.
- DNS Activity and Network Activity are not Detection Finding: switch the OCSF validator to the full OCSF 1.10.0 export before the first `NetworkTrafficStream` case.

## To create the pack

1. Add `package.json` (`"name": "cc-jamf-protect-web-protection-ocsf"`). The test harness treats `packs/web-protection/` as a pack as soon as `package.json` exists, and then needs at least one golden case in `tests/cases/web-protection/`.
2. Add `default/pipelines/route.yml` and a dispatcher pipeline with one Chain per event type, like `packs/alerts/`.
3. Each pack is self-contained: a Chain can target only pipelines of the same pack. Copy shared pipelines from `packs/alerts/` where needed.
4. Run `make pack-samples` and `make test`.
