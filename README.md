# Cribl OCSF mapping for Jamf data

[![Test](https://github.com/madetech/cribl-ocsf-mapping-jamf-protect-alerts/actions/workflows/test.yml/badge.svg)](https://github.com/madetech/cribl-ocsf-mapping-jamf-protect-alerts/actions/workflows/test.yml)

Cribl Stream packs that turn Jamf Protect and Jamf Security Cloud data into OCSF 1.10.0, plus a test suite that proves each mapping in a real (local) Cribl.

The packs only map. They have no sources, destinations or event breaking: put a pack on a route that gets one Jamf event JSON per event in `_raw`.

## Packs

| Pack ID | Folder | Source data | OCSF classes | Version |
|---|---|---|---|---|
| `cc-jamf-protect-alerts-ocsf` | [packs/alerts](packs/alerts) | Jamf Protect (macOS) alerts: 11 alert types | Detection Finding (2004) | 0.7.0 |
| `cc-jamf-protect-telemetry-v2-ocsf` | [packs/telemetry-v2](packs/telemetry-v2) | Jamf Protect Telemetry V2: 85 Apple Endpoint Security and Jamf collection event types, and every summary type | 13 classes (below) | 0.4.0 |
| `cc-jamf-security-cloud-ocsf` | [packs/security-cloud](packs/security-cloud) | Jamf Security Cloud data streams: 6 streams | 6 classes (below) | 0.2.0 |
| `cc-jamf-protect-unified-logs-ocsf` | [packs/unified-logs](packs/unified-logs) | Jamf Protect unified log filter events (`GPUnifiedLogEvent`, every filter) | Base Event (0), as a log record | 0.1.0 |

Each pack README has the deployment steps and the release notes. Each pack passes events that it does not map through unchanged, with `jamf_ocsf_unsupported: true` and `jamf_ocsf_unsupported_reason`: `invalid_json` when `_raw` is not JSON (for example an event that the source event breaker cut), else `unsupported_event_type`.

### Alerts

All 11 alert types in Jamf's published samples map to Detection Finding (2004), with MITRE ATT&CK v18.1 techniques from the alert tags. The pack accepts the alert with or without Jamf's forwarding envelope (`{caid, certid, input, …}`).

| Jamf `eventType` | Checked against |
|---|---|
| `auth-mount`, `GPFSEvent` | Real alerts, Jamf samples |
| `GPProcessEvent` | Real alerts, synthetic alerts |
| `GPPreventedExecutionEvent`, `GPThreatMatchExecEvent`, `GPUSBEvent`, `GPGatekeeperEvent`, `GPUnifiedLogEvent`, `GPDownloadEvent`, `GPScreenshotEvent`, `GPClickEvent` | Jamf samples and synthetic alerts only: see [VALIDATION.md](tests/cases/alerts/VALIDATION.md) |

### Telemetry V2

| OCSF class | Event types |
|---|---|
| Process Activity (1007) | 24: `exec`, `fork`, `exit`, the `set*id` family, `signal`, `get-task*`, `xpc-connect`, … |
| File System Activity (1001) | 18: `create`, `rename`, `unlink`, `write`, `mount`, `setextattr`, … |
| Authentication (3002) | 12: `authentication`, `login-*`, `openssh-*`, `screensharing-*`, `lw-session-*`, `su` |
| Account Change (3001) | 8: `od-create-user`, `od-modify-password`, … |
| Group Management (3006) | 5: `od-group-add`, `od-create-group`, … |
| Device Config State Change (5019) | 5: `tcc-modify`, `profile-add`, `profile-remove`, `gatekeeper-user-override`, `settime` |
| Authorize Session (3003) | 3: `sudo`, `authorization-petition`, `authorization-judgement` |
| Kernel Extension Activity (1002) | 2: `kextload`, `kextunload` |
| Scheduled Job Activity (1006) | 2: `btm-launch-item-add`, `btm-launch-item-remove` |
| Detection Finding (2004) | 2: `xp-malware-detected`, `xp-malware-remediated` |
| Device Inventory Info (5001) | 2: `bios_uefi`, `system_performance` |
| Live Evidence Info (5040) | 2: `file_collection`, `log_collection` |
| Base Event (0) | Every `<type>_summary`: a count of similar events of one type in a time window, for example `exec_summary`, `sudo_summary` |

12 types and 7 summary types are checked against real events. The other 73 are checked only against synthetic events built from Apple's Endpoint Security definitions: see [VALIDATION.md](tests/cases/telemetry-v2/VALIDATION.md). The full list and the rules are in [tests/cases/telemetry-v2/README.md](tests/cases/telemetry-v2/README.md).

### Security Cloud

| Data stream | OCSF class | Checked against |
|---|---|---|
| Threat Events | Detection Finding (2004) | Real event, Jamf sample |
| Network Traffic (DNS lookups) | DNS Activity (4003) | Real event, Jamf sample |
| Device Data | Device Inventory Info (5001) | Real event |
| App Insights | Software Inventory Info (5020), one OCSF event per app | Real event |
| Vulnerability Data | Vulnerability Finding (2002) | Real event |
| ZTNA Events | Network Activity (4001) | Synthetic events only: see [VALIDATION.md](tests/cases/security-cloud/VALIDATION.md) |

Network traffic events without a `dns` object (HTTP traffic) are not mapped yet. The rules are in [tests/cases/security-cloud/README.md](tests/cases/security-cloud/README.md).

### Unified logs

A unified log filter in the Jamf Protect plan (from Jamf's [filter library](https://github.com/jamf/jamfprotect/tree/main/unified_log_filters) or custom) selects macOS unified log entries. Jamf sends each one as a `GPUnifiedLogEvent`. Every filter gives the same structure, so one pipeline maps them all, to Base Event (0) as a log record: `activity_name` = the filter name, `message` = the log message, `actor.process` = the process that wrote the entry, and `metadata.log_provider`, `log_source` (subsystem), `log_level` and `labels` (filter tags).

Checked against 8 real events from 2 filters, Jamf's XProtect sample and 4 synthetic events: see [VALIDATION.md](tests/cases/unified-logs/VALIDATION.md). The rules are in [tests/cases/unified-logs/README.md](tests/cases/unified-logs/README.md). The alerts pack also maps `GPUnifiedLogEvent`, as a Detection Finding, for the alerts source.

## Requirements

| Tool | Why | Notes |
|---|---|---|
| macOS or Linux | | Windows is not tested. |
| [Docker](https://docs.docker.com/get-docker/) with Compose v2 | Runs the local Cribl for the integration tests | Docker Desktop is fine. First run pulls about 670 MB of images. |
| [uv](https://docs.astral.sh/uv/getting-started/installation/) | Python environment and dependencies | uv installs Python 3.12+ itself if you do not have it. |
| `make`, `git`, `bash`, `curl` | Entry points and scripts | Already on macOS (Xcode command line tools) and most Linux systems. |

No Node.js or npm is needed.

## Setup

```sh
git clone git@github.com:madetech/cribl-ocsf-mapping-jamf-protect-alerts.git
cd cribl-ocsf-mapping-jamf-protect-alerts
make setup   # creates .venv and .env (from .env.example)
make test    # starts Cribl in Docker, installs every pack, runs every test
```

`.env` holds local settings only and is not committed. The defaults work as they are:

| Setting | Default | Use |
|---|---|---|
| `CRIBL_PASSWORD` | `local-Cribl-9x` | Admin password of the local Cribl. Cribl wants 3 of: lowercase, uppercase (not first), number (not last), symbol. |
| `CRIBL_REGISTRATION_EMAIL` | `local-test@example.invalid` | Registers the free licence inside the container. It is not sent to Cribl. |

## Everyday commands

| Command | What it does |
|---|---|
| `make test-static` | Unit and static tests. No Docker, a few seconds. |
| `make test` | Every test, including every pack in the local Cribl. |
| `make cribl-up` / `make cribl-down` | Start / stop the local Cribl. |
| `make cribl-reset` | Recreate the local Cribl from scratch. |
| `make pack` | Build `dist/<pack id>-<version>.crbl` for every pack, to import into a Cribl. |
| `make mapping-docs` | Write `docs/mapping/<pack>/<pipeline>.md`: every OCSF field and its source, per pipeline. |
| `make pack-samples` | Rebuild the packs' Data Preview samples after you change a test case. |
| `PACK=<name>` | Add to `make pack`, `pack-samples` or `mapping-docs` to work on one pack, for example `make pack PACK=security-cloud`. |
| `make help` | List all targets. |

## Look at the packs in Cribl

After `make test`, open <http://localhost:9000> and log in as `admin` with `CRIBL_PASSWORD`. Go to **Processing → Packs**, open a pack, start at its dispatcher pipeline, and run the pack samples in **Data Preview**.

| Pack | Dispatcher pipeline |
|---|---|
| `cc-jamf-protect-alerts-ocsf` | `jamf_protect_dispatch` |
| `cc-jamf-protect-telemetry-v2-ocsf` | `jamf_tv2_dispatch` |
| `cc-jamf-security-cloud-ocsf` | `jamf_sc_dispatch` |
| `cc-jamf-protect-unified-logs-ocsf` | `jamf_ul_dispatch` |

The local Cribl needs no manual setup:

- **No internet access.** Cribl sits on a Docker network with no route out, so its AI features, telemetry and update checks cannot send data anywhere. A tiny `socat` container forwards `127.0.0.1:9000` to it.
- **No first-login steps.** A start-up script sets the password and registers the free licence through Cribl's local API, so there is no password prompt and no registration form. This accepts the Cribl free licence for the local container.
- **Two worker processes.** A start-up script sets 2 Cribl worker processes. The Cribl default (one per CPU minus 2) loads every pipeline in every worker, and used all the Docker memory with the Telemetry V2 pack.
- **Nothing is kept.** There is no volume. `make cribl-reset` gives you a fresh Cribl; anything you change in the UI is lost unless you copy it into `packs/<name>/`.
- **Version Control shows pending changes.** That is Cribl's own config repo inside the container, recording the pack install and setup. Ignore it.

## Use a pack in your Cribl

Use a released pack. Each release is a GitHub Release with the tag `<pack>-v<version>` (for example `telemetry-v2-v0.2.0`) and two files: `<pack id>-<version>.crbl` and its `.sha256` file. See [Releases](https://github.com/madetech/cribl-ocsf-mapping-jamf-protect-alerts/releases).

In another project, pin the tag, download the pack and check it before you install it:

```bash
TAG=telemetry-v2-v0.2.0
ASSET=cc-jamf-protect-telemetry-v2-ocsf-0.2.0.crbl
BASE=https://github.com/madetech/cribl-ocsf-mapping-jamf-protect-alerts/releases/download/$TAG
curl -fsSLO "$BASE/$ASSET" -O "$BASE/$ASSET.sha256"
sha256sum -c "$ASSET.sha256"        # macOS: shasum -a 256 -c "$ASSET.sha256"
```

The build is reproducible: `make pack PACK=<pack>` on the tagged commit gives the same SHA-256.

Install the `.crbl` in one of these ways:

- **UI:** **Processing → Packs → Add Pack → Import from file** (or **Import from URL** with the release URL). In a distributed Cribl, do this in the worker group, then commit and deploy.
- **API:** upload the file with `PUT /api/v1/packs?filename=<asset>`, then install it with `POST /api/v1/packs` and `{"source": "<source from the upload>", "id": "<pack id>"}`. Prefix the paths with `/m/<worker group>` in a distributed Cribl. `tests/harness/cribl_gateway.py` does the same against the local container.

Then route the data to the pack:

1. Add a route whose filter selects one Jamf source and whose pipeline is `pack:<pack id>`, for example `pack:cc-jamf-security-cloud-ocsf`.
2. Send each pack only its own source: alerts to the alerts pack, Telemetry V2 to the Telemetry V2 pack, Security Cloud data streams to the Security Cloud pack, unified logs to the unified logs pack. Events of another format pass through with `jamf_ocsf_unsupported: true`.
3. **Warning:** set **Max event bytes** on the source event breaker above your largest event, for example 1048576. The Cribl default is 51,200 bytes. A larger event arrives cut into pieces; each piece is not JSON, so the pack passes it through with `jamf_ocsf_unsupported_reason: invalid_json`, and the output has more events than the input.

To try an unreleased change, run `make pack` and import the file from `dist/`.

## Release a pack

A push to `main` releases each pack whose version has no release yet. Nothing else starts a release, so a push that does not change a version releases nothing.

1. In the change, increase `version` in `packs/<pack>/package.json` and add a `### Version <version> - <date>` section to the release notes in `packs/<pack>/README.md`.
2. Push or merge the change to `main`.

The `release` job in [.github/workflows/test.yml](.github/workflows/test.yml) runs after every test job passed on that commit, on each supported Cribl version. For each pack whose tag `<pack>-v<version>` does not exist, it builds the pack and its SHA-256 file and creates the tag and the GitHub Release with the release notes. A version `0.x` is a pre-release.

- **Missing release notes:** the job fails, and creates no release for that pack. Add the notes and push again.
- **A pack changed, but its version did not:** the job shows a warning that names the pack, and releases nothing for it.
- **Release again after a failure:** in GitHub, re-run the failed job, or start **Actions → Test → Run workflow** on `main`. The job releases only the versions that have no tag yet.
- **See what a push would release:** `uv run python scripts/release_plan.py` lists each pack and its release decision.

## How the packs work

Every pack has the same structure:

```
route.yml ─► <dispatcher>                  parse _raw into jamf, find the event type,
               │                           one Chain per supported type
               ▼
             <one pipeline per type>       sets the OCSF class and activity, then chains:
               ├─ common pipelines         fields that many types share (base, device, process, …)
               ├─ type-specific Eval functions
               └─ <common finalise>        remove source and working fields, set _time
```

| | Alerts | Telemetry V2 | Security Cloud | Unified logs |
|---|---|---|---|---|
| Type comes from | `eventType` | `event_type_name` | `metadata.product` (the stream) | `eventType` |
| Pipeline per type (type in snake case) | `jamf_<type>_to_ocsf_2004`, for example `jamf_gp_click_event_to_ocsf_2004` | `jamf_tv2_<type>_to_ocsf_<class_uid>`, for example `jamf_tv2_exec_to_ocsf_1007` | `jamf_sc_<stream>_to_ocsf_<class_uid>`, for example `jamf_sc_threat_events_to_ocsf_2004` | `jamf_ul_unified_log_to_ocsf_0` (one pipeline for every filter) |
| Common pipelines | `jamf_common_detection_finding`, `jamf_common_*_evidence`, `jamf_common_usb_device_resource`, `jamf_common_finalise` | `jamf_tv2_common_base`, `jamf_tv2_common_actor`, `jamf_tv2_common_process_object`, `jamf_tv2_common_finalise` | `jamf_sc_common_base`, `jamf_sc_common_device`, `jamf_sc_common_finalise` | `jamf_ul_common_finalise` |
| Code functions | `jamf_common_select_records` (picks records such as "the process with this pid"), `jamf_common_mitre_attack` (looks up ATT&CK tags) | none | `jamf_sc_network_traffic_to_ocsf_4003` (one DNS answer per IP address) | none |
| Other | MITRE ATT&CK v18.1 is a pack variable (`packs/alerts/default/vars.yml`) | | App Insights uses the Unroll function: one event per app | One structure for every filter: no rule depends on a filter name |

- **Start at the dispatcher**: it lists every supported type and where it goes.
- **One Eval function per OCSF object**, each with a description. The row name is the OCSF field, the value is the Jamf source.
- **Code functions only where Eval cannot loop over or search an array.** A static test allows them only in the pipelines in the table. They set no OCSF fields; Eval rows assign them.
- **Each pack is self-contained.** A Chain can target only pipelines of the same pack, so shared logic is copied, not referenced.

## Review a mapping

1. Read the rules: `tests/cases/alerts/<eventType>/README.md`, `tests/cases/telemetry-v2/README.md` or `tests/cases/security-cloud/README.md`.
2. Compare `input.json` with `expected.json` in each case folder. `expected.json` is the exact pack output. When one input gives several OCSF events (App Insights), `expected.json` is a list.
3. Run `make mapping-docs` and read `docs/mapping/<pack>/<pipeline>.md`.

Case folders are `tests/cases/<pack>/<type>/<prefix>-<name>/`. The prefix says where the input came from:

| Prefix | Input |
|---|---|
| `real-` | A sanitised event from a real Jamf environment |
| `jamf-sample-` | Jamf's published sample (`reference/jamfprotect/`) |
| `synthetic-` | Written for this repo; **not yet checked against a real event**. Each pack lists the assumptions in its `VALIDATION.md` |

| Pack | Real | Jamf sample | Synthetic | Cases |
|---|---|---|---|---|
| Alerts | 3 types | 10 types | 9 types | 22 |
| Telemetry V2 | 12 types, 7 summary types | none (Jamf publishes no Telemetry V2 samples) | 73 types, 4 summary shapes | 97 |
| Security Cloud | 5 streams | 2 streams | 1 stream (ZTNA) | 9 |
| Unified logs | 8 events, 2 filters | 1 (XProtect) | 4 edge cases | 13 |

## Tests

| Suite | Docker | Checks |
|---|---|---|
| `tests/unit/` | No | The OCSF validator, case loader, release helpers, pack archive builder and JSON diff |
| `tests/static/` | No | Every `expected.json` is valid OCSF; pack structure; Cribl expression limits (one test per Eval row); release job guards |
| `tests/integration/` | Yes | Each case's pack output equals `expected.json` and is valid OCSF |

GitHub Actions ([.github/workflows/test.yml](.github/workflows/test.yml)) runs the unit and static tests, and the full suite in Cribl 4.19.2 and 4.21.0, on every push to `main` and every pull request.

OCSF validation uses the full OCSF 1.10.0 schema export in `reference/ocsf/1.10.0/` (the class comes from `class_uid`, the profiles from `metadata.profiles`) plus rules a schema cannot express, such as `type_uid = class_uid × 100 + activity_id` and times in milliseconds. A failing integration test lists each differing field, for example `device.hostname: expected 'A', got 'B'`, with `event <n>:` in front when the case has several events.

## Add or change an event type

1. Add `tests/cases/<pack>/<type>/<prefix>-<name>/input.json` and `expected.json`. Sanitise real data first. Write the rules in the pack's case `README.md`, and synthetic assumptions in its `VALIDATION.md`.
2. `make test-static` until `expected.json` is valid OCSF.
3. Add a Chain for the type to the pack's dispatcher, and a pipeline for the type (copy an existing one of the same pack).
4. `make pack-samples`, then `make test` until it passes.

Cribl's expression language has traps (no arrow functions, no `?.` or `??`, and more). Read **Stack rules** in [CLAUDE.md](CLAUDE.md) before writing Eval expressions. The static tests catch most of them.

## Repository layout

| Path | Contents |
|---|---|
| `packs/<name>/` | One pack per source. A folder with `package.json` is a pack; the test harness finds it automatically. Folders with only a `README.md` are planned packs. Only the pack folder goes into its `.crbl`. |
| `tests/cases/<name>/` | Golden cases for `packs/<name>/`. |
| `tests/` | Harness, unit / static / integration tests (they run for every pack). |
| `reference/` | Pinned upstream inputs: Jamf samples (alerts, legacy telemetry, Security Cloud in `web_protection/`), OCSF schema, ATT&CK source. Changed only by `make fetch-reference`. |
| `scripts/` | Build, fetch, release and container scripts. |
| `.claude/skills/` | Claude Code skills, synced by `make sync-skills`. |

## Pinned versions

| Input | Version |
|---|---|
| Cribl Stream (packs) | 4.19.2 or newer (`minLogStreamVersion` in each `package.json`) |
| Cribl Stream (tests) | `cribl/cribl:4.21.0` by default; CI also runs every test on `cribl/cribl:4.19.2`, before any release |
| OCSF | 1.10.0, profiles `host` and `security_control` |
| Jamf samples | `jamf/jamfprotect` @ `999823472492` |
| MITRE ATT&CK Enterprise | v18.1 (alerts pack) |

To run the tests on the lowest supported Cribl version, run `CRIBL_VERSION=4.19.2 make test`. The container is recreated with that image. Run `make cribl-reset` to go back to the default.

To support another Cribl version, add it to the `cribl-version` matrix in `.github/workflows/test.yml`. The lowest version must equal `minLogStreamVersion` in every `package.json`. A guard test checks this.
