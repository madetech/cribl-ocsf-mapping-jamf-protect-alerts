# Jamf Protect alerts to OCSF

## About this pack

This pack maps Jamf Protect alerts to OCSF 1.10.0 Detection Finding (2004).

- Supported Jamf `eventType` values: `auth-mount`.
- Alerts with another `eventType` pass through unchanged with `jamf_ocsf_unsupported: true`.
- The pack accepts the alert JSON with or without the Jamf forwarding envelope (`{caid, certid, input, ...}`).
- The pack has no sources, destinations or event breaking.

Start with the `jamf_protect_dispatch` pipeline. It lists the supported event types and the pipeline for each one.

## Deployment

1. Install the pack.
2. Create a route with a filter that selects Jamf Protect alerts. Set its pipeline to `pack:cc-jamf-protect-ocsf`.
3. Make sure each event has one alert JSON document in `_raw`.

The output event contains only OCSF fields. `_time` is set from the OCSF `time`.

## Release notes

### Version 0.1.0 - 2026-12-04

- First version: `auth-mount` alerts to Detection Finding (2004).

## Contributing

See the source repository README for the test suite and the steps to add an event type.

## License

MIT. See LICENSE.
