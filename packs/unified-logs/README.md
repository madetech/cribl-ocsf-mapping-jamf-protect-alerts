# Jamf Protect unified logs to OCSF (planned)

This folder is a placeholder. The pack does not exist yet.

- Pack ID: `cc-jamf-protect-unified-logs-ocsf`
- Source data: Jamf Protect unified log data: macOS unified log messages selected by the unified log filters in the Jamf Protect plan.
- Likely OCSF classes: Decided per filter: for example Detection Finding (2004) or an activity class.

## Before the pack starts

- Jamf publishes no unified log samples. Real, sanitised events, and the names of the filters in use, are needed before the pack starts.
- If a filter maps to a class other than Detection Finding (2004), switch the OCSF validator to the full OCSF 1.10.0 export first.

## To create the pack

1. Add `package.json` (`"name": "cc-jamf-protect-unified-logs-ocsf"`). The test harness treats `packs/unified-logs/` as a pack as soon as `package.json` exists, and then needs at least one golden case in `tests/cases/unified-logs/`.
2. Add `default/pipelines/route.yml` and a dispatcher pipeline with one Chain per event type, like `packs/alerts/`.
3. Each pack is self-contained: a Chain can target only pipelines of the same pack. Copy shared pipelines from `packs/alerts/` where needed.
4. Run `make pack-samples` and `make test`.
