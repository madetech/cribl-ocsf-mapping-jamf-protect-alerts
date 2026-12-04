# Cribl OCSF mapping for Jamf Protect alerts

This repository holds a Cribl Stream pack that maps Jamf Protect alerts to OCSF 1.10.0 Detection Finding (2004). It also holds a test suite that runs the pack in a local Cribl container and checks the output against golden files and the OCSF schema.

The pack has no sources, destinations or event breaking. Put it on a route that receives one Jamf Protect alert JSON per event in `_raw`.

| Jamf `eventType` | OCSF class | Pipeline | Status |
|---|---|---|---|
| `auth-mount` | Detection Finding (2004) | `jamf_auth_mount_to_ocsf_2004` | Supported (real data) |
| `GPProcessEvent` | Detection Finding (2004) | `jamf_gp_process_event_to_ocsf_2004` | Supported (real data) |
| `GPFSEvent` | Detection Finding (2004) | `jamf_gp_fs_event_to_ocsf_2004` | Supported (real data) |
| `GPPreventedExecutionEvent` | Detection Finding (2004) | `jamf_gp_prevented_execution_event_to_ocsf_2004` | Supported (synthetic and Jamf sample only) |
| `GPThreatMatchExecEvent` | Detection Finding (2004) | `jamf_gp_threat_match_exec_event_to_ocsf_2004` | Supported (synthetic and Jamf sample only) |
| `GPUSBEvent` | Detection Finding (2004) | `jamf_gp_usb_event_to_ocsf_2004` | Supported (synthetic and Jamf sample only) |
| `GPGatekeeperEvent` | Detection Finding (2004) | `jamf_gp_gatekeeper_event_to_ocsf_2004` | Supported (synthetic and Jamf sample only) |
| `GPUnifiedLogEvent` | Detection Finding (2004) | `jamf_gp_unified_log_event_to_ocsf_2004` | Supported (synthetic and Jamf sample only) |
| `GPDownloadEvent` | Detection Finding (2004) | `jamf_gp_download_event_to_ocsf_2004` | Supported (synthetic and Jamf sample only) |
| `GPScreenshotEvent` | Detection Finding (2004) | `jamf_gp_screenshot_event_to_ocsf_2004` | Supported (synthetic and Jamf sample only) |
| `GPClickEvent` | Detection Finding (2004) | `jamf_gp_click_event_to_ocsf_2004` | Supported (synthetic and Jamf sample only) |
| Any other type | — | — | Pass through unchanged with `jamf_ocsf_unsupported: true` |

## Quick start

Requirements: Docker, [uv](https://docs.astral.sh/uv/), `make`.

```sh
make setup        # install the Python environment and create .env from .env.example
make test-static  # unit and static tests, no Docker
make test         # start Cribl 4.21.0 in Docker, install the pack, run every test
make pack         # write dist/cc-jamf-protect-ocsf-<version>.crbl
make mapping-docs # write docs/mapping/<pipeline>.md, one mapping table per event type
make cribl-down   # stop the Cribl container
make cribl-reset  # recreate the Cribl container
```

To see the pack in the Cribl UI after `make test`, open http://localhost:9000. Log in as `admin` with the `CRIBL_PASSWORD` value from `.env`. Go to **Processing → Packs → cc-jamf-protect-ocsf**, open a pipeline, and use the pack samples in **Data Preview**.

The local Cribl container:
- **Has no internet access.** It is only on a Docker `internal` network, so Cribl (including its AI features, telemetry and update checks) cannot send data out. A `socat` container (`cribl-port`) forwards `127.0.0.1:9000` on this computer to Cribl; it forwards only that port.
- **Needs no first-login steps.** A fresh container starts with `admin`/`admin`, forces a password change, and shows a registration form. `scripts/cribl_after_start.sh` (run by `CRIBL_AFTER_START_CMD_1`) sets the `.env` password and registers the free licence with `CRIBL_REGISTRATION_EMAIL` through the local API. The registration form in the UI would send your name and email from the browser to Cribl; the API call stores the email only in the container. Running the script means accepting the Cribl free licence for this local container.
- **Keeps nothing.** It has no volume. `make cribl-reset` starts it again from new; this also fixes a password changed by hand in the UI.

## How the pack works

```
route.yml ──► jamf_protect_dispatch            parse _raw, remove the forwarding envelope
                 │ Chain when eventType == 'auth-mount'       ─► jamf_auth_mount_to_ocsf_2004
                 │ Chain when eventType == 'GPProcessEvent'   ─► jamf_gp_process_event_to_ocsf_2004
                 │ Chain when eventType == 'GPFSEvent'        ─► jamf_gp_fs_event_to_ocsf_2004
                 │ Chain ... one per supported eventType
                 ▼
              jamf_<eventType>_to_ocsf_2004
                 ├─ Chain ► jamf_common_detection_finding   fields every alert has
                 │            ├─ Chain ► jamf_common_select_records   select process, parent, binaries, users, actions, facts
                 │            └─ Chain ► jamf_common_mitre_attack     finding_info.attacks from ATT&CK tags
                 ├─ Chain ► jamf_common_process_evidence    evidences[0].process with parent, hash observables
                 ├─ Chain ► jamf_common_file_evidence       evidences[0].file (file event types)
                 ├─ Chain ► jamf_common_usb_device_resource resources[0] (USB device types)
                 ├─ Chain ► jamf_common_unified_log_evidence evidences[0].data.unified_log (log types)
                 ├─ Eval: event-specific fields (auth-mount: USB device resource, mount details)
                 └─ Chain ► jamf_common_finalise            remove source and working fields
```

- `jamf_protect_dispatch` is the list of supported event types. It has one Chain function per Jamf `eventType`.
- Each Eval function sets one OCSF object and has a description. The field name is the OCSF field and the value is the Jamf source expression.
- Eval cannot search or loop over arrays, so two pipelines have one Code function each. `jamf_common_select_records` selects records (for example, the process with `pid == match.event.pid`) into `__jamf`. `jamf_common_mitre_attack` joins the ATT&CK tags to the ATT&CK table. Neither sets OCSF fields; Eval rows do.
- The MITRE ATT&CK table (v18.1) is the pack global variable `mitre_attack_enterprise` in `pack/default/vars.yml`, one line per technique ID.
- The mapping rules for each event type are in `tests/cases/<eventType>/README.md`.

## How to review a mapping

1. Read `tests/cases/<eventType>/README.md` for the rules.
2. Compare each `input.json` with its `expected.json` in `tests/cases/<eventType>/<case>/`. `expected.json` is the exact pack output.
3. Run `make mapping-docs` and read `docs/mapping/<pipeline>.md`. It lists every OCSF field with its source expression, in pipeline order.

Each case folder name says where its input came from:

| Prefix | Input |
|---|---|
| `real-` | A sanitised alert from a real Jamf Protect environment. |
| `jamf-sample-` | Jamf's published sample (`reference/jamfprotect/alerts/samples/`, Protect 5.x). |
| `synthetic-` | Written for this repository. **Not checked against a real alert.** [tests/cases/VALIDATION.md](tests/cases/VALIDATION.md) lists the assumptions to confirm. |

## Tests

| Suite | Directory | Docker | Checks |
|---|---|---|---|
| Unit | `tests/unit/` | No | OCSF validator, pack archive, JSON diff |
| Static | `tests/static/` | No | Every `expected.json` is valid OCSF; pack structure; Cribl expression limits; pack samples match the cases |
| Integration | `tests/integration/` | Yes | For each case, the pack output equals `expected.json` and is valid OCSF; unsupported types pass through |

OCSF validation (`tests/harness/validate_ocsf_event.py`) uses the pinned JSON Schema in `reference/ocsf/1.10.0/` and these extra rules: `type_uid == class_uid * 100 + activity_id`, `metadata.version` is `1.10.0`, `metadata.profiles` is declared and known, an `*_id` of 99 has its name, and times are epoch milliseconds.

The integration tests fail when Cribl writes an error to the preview `stderr`. A Cribl function that fails to load does not stop the event, so this check is necessary.

## Add an event type

1. Add a case folder: `tests/cases/<eventType>/<case>/input.json` and `expected.json`. Use `reference/jamfprotect/alerts/samples/<eventType>.json` as an input. Add `tests/cases/<eventType>/README.md` with the mapping rules.
2. Run `make test-static`. Fix `expected.json` until it is valid OCSF.
3. Add a Chain to `pack/default/pipelines/jamf_protect_dispatch/conf.yml` with `filter: "jamf.eventType == '<eventType>'"`.
4. Add `pack/default/pipelines/jamf_<eventType>_to_ocsf_<class_uid>/conf.yml`. Copy the structure of `jamf_auth_mount_to_ocsf_2004`.
5. Run `make pack-samples`, then `make test` until it passes.

Read the Cribl expression limits in [CLAUDE.md](CLAUDE.md) (section "Stack rules") before you write Eval expressions.

## Repository layout

| Path | Contents |
|---|---|
| `pack/` | The pack. Only these files go into the `.crbl`. |
| `tests/` | Test harness (`harness/`), golden cases (`cases/`), unit, static and integration tests. |
| `reference/` | Pinned inputs: Jamf alert samples and schemas, OCSF schema, ATT&CK source notes. Only `make fetch-reference` changes them (and `pack/default/vars.yml`). |
| `scripts/` | Build, sync and render scripts. |
| `.claude/skills/` | Claude Code skills. Only `make sync-skills` changes the upstream files. |

## Versions

| Input | Version |
|---|---|
| Cribl Stream (tests) | `cribl/cribl:4.21.0` (`CRIBL_VERSION` in `docker-compose.yml`) |
| OCSF | 1.10.0, profiles `host`, `security_control` |
| Jamf samples | `jamf/jamfprotect` @ `999823472492` |
| MITRE ATT&CK Enterprise | v18.1 (`mitre-attack/attack-stix-data` @ `7ad8a86f41ed`) |
