# Cribl OCSF mapping for Jamf Protect data — Claude Code instructions

## What this repository is

This repository holds Cribl Stream packs that map Jamf Protect and Jamf Security Cloud data to OCSF: one pack per source (alerts, Telemetry V2, unified logs, Security Cloud data streams). Use the packs in Cribl where it is necessary.

The packs do not define sources or destinations. The packs do not do other processing, for example event breaking.

The repository also holds a test suite. The test suite builds every pack, installs them in a local Cribl container, runs a set of events through each, and checks that the output is valid OCSF.

Avoid the JavaScript/npm ecosystem as much as possible. Cribl expressions inside the pack are the only JavaScript.

## Before ANY work — settle the working tree first

Do this **before** you read code for a task, plan, edit a file, run a build, or start an audit. It comes before every other step, including exploration.

1. Fetch the base branch this repo ships from: `git fetch origin main`.
2. Measure: `git rev-parse --abbrev-ref HEAD`, `git rev-list --left-right --count origin/main...HEAD`, `git status --porcelain`.
3. **Classify the request**, then follow that branch. Read-only and write requests get different treatment.

**Read-only** — the deliverable is an answer and nothing changes: explain, describe, summarise, review, audit, find, trace, compare, diagnose, "why does…", "where is…".

**Write** — the deliverable is a change: fix, add, implement, refactor, rename, remove, migrate, generate, deploy, "make it…".

**Ambiguity means write.** "Look at the login bug" is read-only; "look at the login bug and sort it" is write. A read-only task that turns into a write asks the question at that moment, before the first edit.

### Read-only: do not ask. State one line and start.

There is nothing to decide — the working copy is what the user is asking about.

```
Read-only request, so using the local working copy as it stands.
FACT: on <branch>, 0 behind / 2 ahead of origin/main.
```

Add a **WARNING** line only where it changes what the answer is worth:

```
WARNING: this branch is 5 commits behind origin/main — findings may already be fixed upstream.
WARNING: 3 uncommitted files in the tree, so this is not what is on any branch.
```

Nothing extra when the branch is current and the tree is clean. Do not offer to update the branch.

### Write: ask with the interface's question control, not with text

Use `AskUserQuestion` (or the harness's equivalent structured-choice control). **Do not print the numbered list as prose when a question control exists** — a text list scrolls away, is easy to answer ambiguously, and does not show the user that the session is blocked on them. Print options as text only where the harness has no such control.

- **Header:** `Working tree`
- **Question:** `What working tree? <branch> is <N> commits behind main.`

| # | Option | Commands |
|---|---|---|
| 1 | New branch from latest `main` | `git fetch origin main && git checkout -b <work branch> origin/main` |
| 2 | Pull latest `main` and work here | `git pull --ff-only` on the current branch |
| 3 | Work on the existing files as they are | Change nothing about the branch. State the behind-count once and carry on. |
| 4 | New work tree from latest `main` | `git worktree add <path> -b <work branch> origin/main`, then work in that path |
| 5 | Other | The user names the branch, ref or arrangement. Do what they say. |

Ask it once per task, not every turn, in fixed order. Wait for the answer — do not pick a default and continue. Uncommitted changes are a second question in the same message: name the files.

**An option that fails is not an answer.** `git pull --ff-only` refuses on a diverged branch; `git checkout -b` fails on an existing name. Print the exact error, print `git log --oneline origin/main..HEAD`, and ask again. Never choose a merge, rebase or reset yourself to make the option work.

Never merge, rebase, force-push, reset, stash or discard the user's work to "get current" without the user's explicit word.

Report the state in the first message of the task: `FACT: on <branch>, 0 behind / 3 ahead of origin/main.`

## How to write (applies to EVERY response and document)

Write all text you produce for the user in **ASD-STE100 (Simplified Technical English)**. This covers chat replies, explanations, hand-overs, status updates, commit and PR bodies, specs, docs, skill files, code comments, issues and chat messages.

Rules:

- **One word, one meaning.** Use the same word for the same thing every time. Do not vary words for style: "start" stays "start" — never "kick off", "initiate", "spin up", "fire up".
- **Use short, common words.** Write "use" not "utilise", "fix" not "remediate", "before" not "prior to".
- **One instruction per sentence.** Instruction sentences about 20 words; descriptive sentences about 25.
- **Active voice, present tense.** Name the actor: "the operation writes the row", not "the row is written".
- **No ambiguous pronouns.** Repeat the noun: "the migration failed", not "it failed".
- **No noun stacks longer than three words.**
- **No idioms, metaphors, jokes-as-explanation, or vague verbs.** Do not write "handles", "deals with", "takes care of", "stuff". Say what the code does.
- **Warnings first.** Put a caution before the instruction it applies to.
- **Quote technical content exactly.** Identifiers, paths, commands, error text, SQL and code blocks stay verbatim.
- **Never mention the style in your output.** No disclaimer, no header, no footer. This rule is the one place the standard is named.
- **No editorialising. Report the fact, do not dramatise it.** Give the fact and the measured impact, then stop. No superlatives about a finding, no contrast frames ("that is the difference between X and Y"), no restatement for emphasis, no graded asides.
- **No confession, no preamble. Use a label.** Start the line with one label, then the fact: `FACT:` `CONCERN:` `WARNING:` `MISTAKE:` `BLOCKED:` `UNKNOWN:` `REGRESSION:` `IMPLEMENTATION FAULT:` `EXISTING BUG:`.
  - Fixed shape: `LABEL: <one sentence that says what is wrong>: <what you will change to fix it>.` Then make the fix. Do not explain how you found it, do not rate the severity, do not summarise after the fix.
  - **Never cite the rule you broke.** Banned in any wording: "that is the exact failure the rule exists to prevent", "this is why the rule says X", "the doc warns about this".
  - Banned openers in any wording: "I have to be honest", "full transparency", "I should flag that", "I want to be upfront", "I need to own this", "in the interest of honesty".
- **Never tell the user they were right, and never grade their wording.** Banned: "You were right", "Good catch", "Correct", "Exactly", "Fair point". When the user corrects you, make the change and state the new fact with a label.
- **Never narrate your own behaviour, and never announce the answer before you give it.** Banned: "Let me check", "Here is what I found", "Getting the actual detail", "Now doing it correctly". Do the research, then open with `FACT:`.
- **The word "live" means Production only.** For anything else write "present", "visible", "still there", "reproduces", or name the environment.
- **Never write "wedged", "hung", "stuck".** Name the observed symptom: "no output since `<time>`", "the endpoint returns HTTP 500", "exited with code `<n>`". If you did not check, write `UNKNOWN:`.
- **Never write "landed".** Name the exact state: "Pushed to `<branch>`", "PR open", "Merged to `main`", "Deployed to staging", "Deployed to Production".
- **Never write "cut" about a branch.** Write "branched from `main`", not "cut from `main`". Same for "cut a ticket" and "cut a release": write "created the issue", "tagged the release".
- **Use the plain verb.** "the fix sets `-1`", not "the fix stamps `-1`". Repeating a plain word is correct.

**Fixed word list.** Use the left column every time. Never use the right column. Add a row when a new drift word appears.

| Use | Never use |
| --- | --- |
| set, write | stamp, brand, imprint, bake in, slap on |
| present, visible, still there, reproduces | live (unless Production), in the wild, alive, in play |
| start | kick off, initiate, spin up, fire up |
| run | drive, exercise, hammer, throw at |
| fix | remediate, address, sort out, patch up |
| check | interrogate, eyeball, poke at, sanity-check |
| change | tweak, massage, mutate (unless the real API term) |
| fail, failure | blow up, fall over, die, go pop |
| show | paint, dress up, light up |
| no output, exited with code `<n>`, returns HTTP 500 | wedged, hung, stuck, jammed |
| FACT:, CONCERN:, WARNING:, MISTAKE: | I owe you, to be honest, full transparency, I should flag |
| (delete the sentence) | you were right, good catch, exactly, fair point, correct |
| (state the fix only) | that is the exact failure X exists to prevent, this is why the rule says |
| (do the research, then FACT: …) | let me check, here is what I found, now doing it correctly |
| merged to `main`, deployed to staging | landed, shipped (unless Production), went out |
| branched from `main`, created the issue, tagged the release | cut from, cut a branch, cut a ticket, cut a release |

**Exceptions — do NOT apply ASD-STE100 to:** UI copy and translation strings, mock-ups and design content, marketing or customer-facing text, seed and test data. Write those to suit the product and its audience.

## Working discipline (NON-NEGOTIABLE)

Override default instinct. Every turn.

- **NEVER give time or effort estimates.** No "heavy", "~mins", "big job", "could take a while" — anywhere. State *what* you are doing, never how long.
- **NEVER stop partway because it "feels like a checkpoint".** Finish what was asked. The only legitimate stop is a genuine blocker (missing credential, a user-only decision, an external system down). "I've done a lot" is not a reason.
- **NEVER hand-edit schema / create tables / drop constraints** to work around a missing-object or FK error. Schema lives in the migration tool. Missing object = stale database; re-run migrations. FK violation = fix the migration, repository or seed. Destructive migrations need explicit user instruction.
- **NEVER report success — "passing", "deployed", "✅" — when anything is failing.** A non-2xx, red CI check, failed test, thrown error, or tripped error gate = FAILURE. Fix it, or report it plainly at the TOP: what failed, the exact status/error, what you tried. Partially broken is reported as broken.
- **NEVER bless an absurd timing.** A runtime out of proportion to the work is a defect (N+1, sync-over-async, un-batched per-item calls, work inside a transaction). Fix it or surface it with the measured number.

## Background-task monitoring

When starting any long-running background job — a subagent, a background shell command, a workflow — ALWAYS also schedule a backup wakeup that fires regardless of completion notifications. Completion notifications sometimes fail to arrive; without a backup the work stops until the user prompts.

- Backup wakeup at roughly `expected_runtime * 1.5`, capped at 1800s. Parallel agents: use the slowest.
- **On wake:** check whether the task is still running (output file last-modified time). Silent for more than 5 minutes, or past the expected runtime → read the last 200 lines, identify the last call, name the cause in your next response, then stop and retry with a tighter timeout if it is safe.
- After diagnosing, always write a follow-up improvement (shorter timeout, better error message, a fake instead of a real network call) so the same stop cannot happen twice.
- Do not wait silently with no backup. Do not ask the user "is it done yet".

## Stack rules / how-to

- One pack per Jamf source in `packs/<name>/`: `alerts`, `telemetry-v2`, `security-cloud` and `unified-logs` (done). A folder is a pack when it has `package.json`; the harness discovers packs from `packs/*/package.json` (`tests/harness/config.py`). Pack IDs are `cc-jamf-<product>-<name>-ocsf`: `cc-jamf-protect-alerts-ocsf`, `cc-jamf-protect-telemetry-v2-ocsf`, `cc-jamf-security-cloud-ocsf`, `cc-jamf-protect-unified-logs-ocsf`.
- `packs/<name>/` holds exactly what ships in that pack's `.crbl`. Nothing else goes in it.
- Each pack is self-contained: a Chain can target only pipelines of the same pack. Copy shared pipelines between packs; do not reference another pack.
- Pack logic is Cribl YAML. In the alerts pack, `packs/alerts/default/pipelines/route.yml` sends every event to the `jamf_protect_dispatch` pipeline. The dispatcher has one Chain per Jamf `eventType` to a pipeline named `jamf_<eventType>_to_ocsf_<class_uid>`. New packs follow the same pattern.
- Set OCSF fields only with Eval functions: one Eval per OCSF object, each with a description. Use object literals for small enums. Use a CSV lookup only for tables that users must edit.
- Code functions are allowed only where Eval cannot loop over or search an array, and only in the pipelines listed per pack in `CODE_ALLOWED_IN` (`tests/static/test_pack_structure.py`). In the alerts pack: `jamf_common_select_records` (selects source records into `__jamf`) and `jamf_common_mitre_attack` (joins ATT&CK tags to the ATT&CK table into `__jamf_attacks`). In the Telemetry V2 pack: `jamf_tv2_summary_to_ocsf_0` (reads a summary's `values` into `__sum`). Code functions set no OCSF fields; Eval rows assign them.
- The MITRE ATT&CK table is the pack global variable `mitre_attack_enterprise` in `packs/alerts/default/vars.yml`, generated by `make fetch-reference`. Keep ATT&CK at v18.1 until Jamf analytics use v19+ IDs.
- Cribl expression limits, found on 4.21; the packs avoid them on every supported version (the static tests in `tests/static/test_pack_structure.py` check them):
  - Eval rejects `=>`, `?.`, `??` and spread `...`. Code accepts `=>` but rejects `?.` and `??`. Code cannot use the name `process`.
  - In Eval, `map[field]` with a bare field name gives `undefined`. Use a dotted path: `map[jamf.match.severity]`.
  - A dotted Eval name such as `device.hostname` needs its parent: set `device` to `{}` in an earlier row.
  - An expression that gives `undefined` leaves the field out of the output. `null` stays in the output.
  - Never test `!class_uid`: OCSF Base Event has `class_uid` 0. Use `class_uid == null`.
  - When `_raw` is not JSON, the Serde function sets the destination field to `{}`, not `undefined`.
  - Any `C.Lookup()` call makes every Data Preview wait for its full timeout (about 10 seconds). Use `C.vars` or the Lookup function.
  - Do not set `final: true` on any function. It sets `__final` on the event and stops every remaining function in every pipeline, including a customer pipeline that chains into the pack. Only `route.yml` may use `final`.
  - A function that fails to load does not stop the event. The harness fails the test on every `level: error` line in the preview `stderr`.
  - Eval cannot loop. To read one field from each item of an array, match the field in the JSON text: see `privileges` in `jamf_tv2_authorization_judgement_to_ocsf_3003`.
  - Every Cribl worker process loads every pipeline, with one instance per Chain. The local container runs 2 workers (`scripts/cribl_before_start.sh`); the default count used all the Docker memory.
- Each dispatcher passes an event that no pipeline maps through unchanged, with `jamf_ocsf_unsupported: true` and `jamf_ocsf_unsupported_reason` (`invalid_json` or `unsupported_event_type`). The integration tests check both reasons for every pack.
- Target OCSF 1.10.0. Alerts map to Detection Finding (2004). Telemetry V2 maps per event type (rules in `tests/cases/telemetry-v2/README.md`). Security Cloud maps per data stream (rules in `tests/cases/security-cloud/README.md`). Unified logs map every `GPUnifiedLogEvent` to Base Event as a log record (rules in `tests/cases/unified-logs/README.md`).
- The OCSF validator uses the full OCSF 1.10.0 export (`reference/ocsf/1.10.0/schema.json`) with `ocsf-json-schema`: the class comes from `class_uid` and the profiles from `metadata.profiles`. An attribute that belongs to a profile (for example `policy`, `action_id` from `security_control`) needs that profile in `metadata.profiles`.
- Telemetry V2 pipelines (`packs/telemetry-v2`): the event pipeline sets the class and activity rows, then chains `jamf_tv2_common_base`; ES events chain `jamf_tv2_common_actor`; any ES process becomes an OCSF process through `jamf_tv2_common_process_object` (set `__proc_src`, chain, use `__proc`). Synthetic ES events use Apple's `ESTypes.h` / `ESMessage.h` (macOS SDK) for numbers and field names; list assumptions in `tests/cases/telemetry-v2/VALIDATION.md`.
- Telemetry V2 summary events (`<type>_summary`, `event_type` = type number + 10000) are one family. One dispatcher Chain (`/_summary$/`) sends all of them to `jamf_tv2_summary_to_ocsf_0` (Base Event). Do not add a Chain per summary type. The static Chain test accepts any `*_summary` case through that Chain, and an integration test runs a summary of every base type.
- Security Cloud pipelines (`packs/security-cloud`): the dispatcher sets `__sc` (the event inside the optional `event` wrapper) and `__stream` (from `metadata.product`), and chains one pipeline per stream. A stream pipeline sets the class rows, chains `jamf_sc_common_base`, sets `__dev` and chains `jamf_sc_common_device`, then chains `jamf_sc_common_finalise`. The case folder is the stream name without " Stream" in kebab case (`tests/harness/cases.py`). App Insights uses the Unroll function: one OCSF event per app, and `expected.json` is a list. Build new objects after Unroll, because the copies can share objects.
- Unified logs pipelines (`packs/unified-logs`): a unified log filter is user data (Jamf's library or custom), not an event type. One pipeline, `jamf_ul_unified_log_to_ocsf_0`, maps every filter; never add a rule or Chain per filter name. The filter name goes to `activity_name`, the filters to `unmapped.filters`. Synthetic cases change one real case each; list them in `tests/cases/unified-logs/VALIDATION.md`.
- `docs/mapping-justification/<pack>.md` explains, for each event type, what it is, its OCSF class and why not a near class. Update it in the same change when a mapping or a class changes.
- Tooling is Python 3, uv and pytest. Use `make` targets as the entry points. Do not add npm packages.
- Golden cases live in `tests/cases/<pack>/<eventType>/<case>/input.json` and `expected.json`. Case names start with `real-`, `jamf-sample-` or `synthetic-`. The pack output must equal `expected.json` exactly. `expected.json` must be valid OCSF. When one input gives several OCSF events, `expected.json` is a list of them in output order.
- `reference/` holds pinned upstream inputs (Jamf alerts, legacy telemetry and web protection samples and schemas; OCSF schema; ATT&CK source). Jamf's `telemetry/` samples are the legacy format, not Telemetry V2. Only `scripts/fetch_reference.sh` changes `reference/`.
- `.claude/skills/` is synced by `scripts/sync_skills.sh`. Put project facts in each skill's `LOCAL.md`, not in upstream files.
- Supported Cribl versions: 4.19.2 and 4.21.0. `minLogStreamVersion` in each `package.json` is the lowest tested version. A change to the supported versions changes the `test.yml` matrix and `minLogStreamVersion` together (guard test). Run `CRIBL_VERSION=4.19.2 make test` before you use a Cribl feature that may be new.
- Releases: one GitHub Release per pack version, tag `<pack>-v<version>`, created only by the `release` job in `.github/workflows/test.yml`. On `main`, after every test job passed, the job releases each pack whose version has no tag yet (`scripts/release_plan.py`, `plan_releases` in `tests/harness/release.py`), and warns about a pack that changed without a version increase. Do not create tags or releases by hand. A pack change that people will use needs a version increase in `package.json` and a `### Version <version>` section in the pack README; the job fails without that section. A push of a version increase to `main` releases that version.
- Commit at each small, logical step. Do not push unless the user asks.
- Conflict order: user instruction → this file → the `clean-architecture` and `decent-architecture` skills → tooling defaults.

## Skills (`.claude/skills/`)

- **clean-architecture** — use cases, gateways, fake gateways and ATDD for the Python harness in `tests/` and `scripts/`. Triggers: write or change Python code, decide how to test it. Not for pack YAML.
- **decent-architecture** — dependency rule, layout, composition, unit and guard tests, decision records, pinned build inputs. Triggers: plan or review structure, tests, generated files, version pins. Run `scripts/sync_skills.sh` first if its `docs/` folder is missing.
- **adversarial-bug-hunt** — hunt latent bugs in a scope via Hunter → Skeptic → Referee subagents. Reports, never fixes. Triggers: "find bugs in X", "what could go wrong", "/bug-hunt".
- **e2e-coverage-validation** — prove each alert type and mapping branch has a golden case; list the gaps. Read-only audit. Triggers: "validate coverage", "find test gaps".
- **problem-options** — turn a list of open questions (for example mapping decisions) into numbered cards with lettered options, answered as "1B, 2A". Triggers: "give me options for each", "/problem-options".

## End-of-turn rule

After any work touching files, end with a one-line git note:
`Pushed to <branch>.` · `Committed locally, not pushed.` · `Uncommitted changes.` · `No file changes.`
