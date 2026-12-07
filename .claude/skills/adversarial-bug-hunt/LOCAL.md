# Project facts for adversarial-bug-hunt

This file gives the project facts for the `<fill in>` markers in `SKILL.md` and `bug-classes.md`. `scripts/sync_skills.sh` does not write this file.

## Stack facts every Hunter must know

- The product is a set of Cribl Stream packs in `packs/<name>/`, one per Jamf source. Today only `packs/alerts/` is a pack: it maps Jamf Protect alert JSON to OCSF 1.10.0 Detection Finding (2004). `telemetry-v2`, `unified-logs` and `web-protection` are planned (README only).
- Pack logic is Cribl YAML: `packs/<name>/default/pipelines/route.yml` and `packs/<name>/default/pipelines/<id>/conf.yml`. Mapping expressions are Cribl JavaScript expressions inside Eval functions. The pack uses no Code functions.
- Event flow: `route.yml` → `jamf_protect_dispatch` → one Chain per `eventType` → `jamf_<eventType>_to_ocsf_<class_uid>` → Chain `jamf_common_detection_finding` and `jamf_common_finalise`.
- Source data sits under the `jamf.*` field. Forwarded alerts can arrive wrapped as `{caid, certid, input:{...}}`. The dispatcher unwraps `input`.
- The test harness is Python 3 + uv + pytest in `tests/`. It runs a local `cribl/cribl` Docker container (single instance), installs the pack through the REST API, and runs events through `POST /api/v1/preview`.
- Generated or fetched files: `dist/*.crbl` (built), `docs/mapping/` (generated), `reference/` (pinned upstream Jamf samples and OCSF schema).

## Classes to hunt

Hunt these classes. Skip the others: no concurrency, no database transactions, no authorization layer, no front end.

| Class | Local hotspots |
|---|---|
| non-determinism | Array order in `related.processes`, `related.binaries`, `match.facts`, `match.actions`. Expressions that take `[0]` and assume an order. Object key order in golden-file comparison. |
| date-time | Jamf timestamps are epoch seconds (`match.event.timestamp`, `startTimestamp`). OCSF `time` is epoch milliseconds. `_time` set by Cribl. Mach timestamps (`machTimestamp`, `deadline`) are not wall-clock time. |
| error-handling | Events with an unsupported `eventType` must pass through flagged, not be dropped. Eval expressions on missing optional fields. Harness code that catches an exception and continues. Preview responses that return NDJSON or an empty `items` list. |
| boundary/contract | OCSF schema `additionalProperties: false`. Integer versus string types (`class_uid`, `severity_id`, `pid`). Jamf fields that are `null` or an empty string (`pgid`, `user.name`). Cribl REST endpoints that are not in the public OpenAPI spec (`/preview`). |
| resource-leak | Docker containers left running. Samples and packs left installed in Cribl between test runs. Temporary `.crbl` files. |
