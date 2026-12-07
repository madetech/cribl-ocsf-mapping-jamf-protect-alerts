# Cribl OCSF mapping for Jamf Protect alerts

[![Test](https://github.com/madetech/cribl-ocsf-mapping-jamf-protect-alerts/actions/workflows/test.yml/badge.svg)](https://github.com/madetech/cribl-ocsf-mapping-jamf-protect-alerts/actions/workflows/test.yml)

Cribl Stream packs that turn Jamf Protect data into OCSF 1.10.0, plus a test suite that proves each mapping in a real (local) Cribl.

The packs only map. They have no sources, destinations or event breaking: put a pack on a route that gets one Jamf event JSON per event in `_raw`.

| Pack | Folder | Source data | Status |
|---|---|---|---|
| `cc-jamf-protect-alerts-ocsf` | [packs/alerts](packs/alerts) | Jamf Protect alerts → Detection Finding (2004) | Done |
| `cc-jamf-protect-telemetry-v2-ocsf` | [packs/telemetry-v2](packs/telemetry-v2) | Telemetry V2 (Endpoint Security and Jamf collection events) → Process, File System, Kernel Extension, Scheduled Job, Account Change, Group Management, Authentication, Authorize Session, Device Inventory, Device Config State Change, Live Evidence Info, Detection Finding | Done: 12 types real, 73 synthetic ([rules](tests/cases/telemetry-v2/README.md)) |
| `cc-jamf-protect-unified-logs-ocsf` | [packs/unified-logs](packs/unified-logs) | Unified log filter events | Planned: needs real samples |
| `cc-jamf-protect-web-protection-ocsf` | [packs/web-protection](packs/web-protection) | Jamf Security Cloud network traffic and threat events | Planned |

## What the alerts pack supports

All 11 alert types in Jamf's published samples map to Detection Finding. Any other type passes through unchanged, with `jamf_ocsf_unsupported: true`.

| Jamf `eventType` | Checked against |
|---|---|
| `auth-mount`, `GPProcessEvent`, `GPFSEvent` | Real alerts, Jamf samples |
| `GPPreventedExecutionEvent`, `GPThreatMatchExecEvent`, `GPUSBEvent`, `GPGatekeeperEvent`, `GPUnifiedLogEvent`, `GPDownloadEvent`, `GPScreenshotEvent`, `GPClickEvent` | Jamf samples and synthetic alerts only — see [tests/cases/alerts/VALIDATION.md](tests/cases/alerts/VALIDATION.md) |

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
| `make test-static` | Unit and static tests. No Docker, about a second. |
| `make test` | Every test, including every pack in the local Cribl. |
| `make cribl-up` / `make cribl-down` | Start / stop the local Cribl. |
| `make cribl-reset` | Recreate the local Cribl from scratch. |
| `make pack` | Build `dist/<pack id>-<version>.crbl` for every pack, to import into a Cribl. |
| `make mapping-docs` | Write `docs/mapping/<pack>/<pipeline>.md`: every OCSF field and its source, per event type. |
| `make pack-samples` | Rebuild the packs' Data Preview samples after you change a test case. |
| `PACK=<name>` | Add to `make pack`, `pack-samples` or `mapping-docs` to work on one pack, for example `make pack PACK=alerts`. |
| `make help` | List all targets. |

## Look at the pack in Cribl

After `make test`, open <http://localhost:9000> and log in as `admin` with `CRIBL_PASSWORD`. Go to **Processing → Packs → cc-jamf-protect-alerts-ocsf**, start at the `jamf_protect_dispatch` pipeline, and run the pack samples in **Data Preview**.

The local Cribl needs no manual setup:

- **No internet access.** Cribl sits on a Docker network with no route out, so its AI features, telemetry and update checks cannot send data anywhere. A tiny `socat` container forwards `127.0.0.1:9000` to it.
- **No first-login steps.** A start-up script sets the password and registers the free licence through Cribl's local API, so there is no password prompt and no registration form. This accepts the Cribl free licence for the local container.
- **Two worker processes.** A start-up script sets 2 Cribl worker processes. The Cribl default (one per CPU minus 2) loads every pipeline in every worker, and used all the Docker memory with the Telemetry V2 pack.
- **Nothing is kept.** There is no volume. `make cribl-reset` gives you a fresh Cribl; anything you change in the UI is lost unless you copy it into `packs/<name>/`.
- **Version Control shows pending changes.** That is Cribl's own config repo inside the container, recording the pack install and setup. Ignore it.

## Use the pack in your Cribl

1. Run `make pack` and import `dist/cc-jamf-protect-alerts-ocsf-<version>.crbl` (**Processing → Packs → Add Pack → Import from file**).
2. Add a route whose filter selects your Jamf Protect alerts and whose pipeline is `pack:cc-jamf-protect-alerts-ocsf`.
3. Send only the **alerts** data stream. Jamf telemetry and unified-log streams are different formats and pass through as unsupported.

Alerts can arrive with or without Jamf's forwarding envelope (`{caid, certid, input, …}`); the pack handles both.

## How the alerts pack works

```
route.yml ─► jamf_protect_dispatch         parse _raw, remove the forwarding envelope,
               │                           one Chain per supported eventType
               ▼
             jamf_<eventType>_to_ocsf_2004
               ├─ jamf_common_detection_finding    fields every alert has (incl. MITRE ATT&CK)
               ├─ jamf_common_*_evidence           process / file / unified-log evidence
               ├─ event-specific Eval functions
               └─ jamf_common_finalise             remove source and working fields
```

- **Start at `jamf_protect_dispatch`**: it lists every supported event type and where it goes.
- **One Eval function per OCSF object**, each with a description. The row name is the OCSF field, the value is the Jamf source.
- **Two small Code functions** do what Eval cannot (search and loop over arrays): `jamf_common_select_records` picks records such as "the process with this pid", and `jamf_common_mitre_attack` looks up ATT&CK tags. Neither sets OCSF fields.
- **MITRE ATT&CK v18.1** is a pack variable (`packs/alerts/default/vars.yml`), one line per technique ID. v18.1 matches the IDs Jamf's analytics use.

## Review a mapping

1. Read the rules: `tests/cases/<pack>/<eventType>/README.md`.
2. Compare `input.json` with `expected.json` in each case folder. `expected.json` is the exact pack output.
3. Run `make mapping-docs` and read `docs/mapping/<pack>/<pipeline>.md`.

Case folder names say where the input came from:

| Prefix | Input |
|---|---|
| `real-` | A sanitised alert from a real Jamf Protect environment |
| `jamf-sample-` | Jamf's published 2023 sample |
| `synthetic-` | Written for this repo; **not yet checked against a real alert** |

## Tests

| Suite | Docker | Checks |
|---|---|---|
| `tests/unit/` | No | The OCSF validator, pack archive builder and JSON diff |
| `tests/static/` | No | Every `expected.json` is valid OCSF; pack structure; Cribl expression limits |
| `tests/integration/` | Yes | Each case's pack output equals `expected.json` and is valid OCSF |

GitHub Actions ([.github/workflows/test.yml](.github/workflows/test.yml)) runs the unit and static tests and the full suite in Cribl on every push to `main` and every pull request.

OCSF validation uses the full OCSF 1.10.0 schema export in `reference/ocsf/1.10.0/` (the class comes from `class_uid`, the profiles from `metadata.profiles`) plus rules a schema cannot express, such as `type_uid = class_uid × 100 + activity_id` and times in milliseconds. A failing integration test lists each differing field, for example `device.hostname: expected 'A', got 'B'`.

## Add or change an event type (alerts pack)

1. Add `tests/cases/<pack>/<eventType>/<prefix>-<name>/input.json` and `expected.json`, plus a `README.md` with the rules. Sanitise real data first.
2. `make test-static` until `expected.json` is valid OCSF.
3. Add a Chain for the type to `jamf_protect_dispatch`, and a `jamf_<eventType>_to_ocsf_2004` pipeline (copy an existing one).
4. `make pack-samples`, then `make test` until it passes.

Cribl's expression language has traps (no arrow functions, no `?.` or `??`, and more). Read **Stack rules** in [CLAUDE.md](CLAUDE.md) before writing Eval expressions. The static tests catch most of them.

## Repository layout

| Path | Contents |
|---|---|
| `packs/<name>/` | One pack per source. A folder with `package.json` is a pack; the test harness finds it automatically. Folders with only a `README.md` are planned packs. Only the pack folder goes into its `.crbl`. |
| `tests/cases/<name>/` | Golden cases for `packs/<name>/`. |
| `tests/` | Harness, unit / static / integration tests (they run for every pack). |
| `reference/` | Pinned upstream inputs: Jamf samples (alerts, legacy telemetry, web protection), OCSF schema, ATT&CK source. Changed only by `make fetch-reference`. |
| `scripts/` | Build, fetch and container scripts. |
| `.claude/skills/` | Claude Code skills, synced by `make sync-skills`. |

## Pinned versions

| Input | Version |
|---|---|
| Cribl Stream (tests) | `cribl/cribl:4.21.0` |
| OCSF | 1.10.0, profiles `host` and `security_control` |
| Jamf samples | `jamf/jamfprotect` @ `999823472492` |
| MITRE ATT&CK Enterprise | v18.1 |
