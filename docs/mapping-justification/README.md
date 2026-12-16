# Why each Jamf event maps to its OCSF class

These reports explain, for each pack, what each Jamf event is, when it is sent, which OCSF 1.10.0 class it maps to, and why that class and not a near alternative. The field-by-field rules are in `tests/cases/<pack>/README.md`; these reports give the reasons.

| Pack | Report | Classes used |
|---|---|---|
| `cc-jamf-protect-alerts-ocsf` | [alerts.md](alerts.md) | Detection Finding (2004) |
| `cc-jamf-protect-telemetry-v2-ocsf` | [telemetry-v2.md](telemetry-v2.md) | 13 classes, plus Base Event (0) for summaries |
| `cc-jamf-security-cloud-ocsf` | [security-cloud.md](security-cloud.md) | Detection Finding, DNS Activity, Device Inventory Info, Software Inventory Info, Vulnerability Finding, Network Activity |
| `cc-jamf-protect-unified-logs-ocsf` | [unified-logs.md](unified-logs.md) | Base Event (0) |

## How the classes were chosen

The same six rules apply in every pack.

1. **First decide what kind of record the event is.** OCSF puts each class in a category, and the category follows from the event:
   - *something that happened on the device*, for example a process started or a file changed: System Activity (1xxx), Identity & Access Management (3xxx) or Network Activity (4xxx);
   - *a decision by a security product*, for example "this file is malware": Findings (2xxx);
   - *a description of the device as it is*, for example its model or its installed apps: Discovery (5xxx).
2. **A finding needs a detection.** An event is a finding only when a security product (a Jamf analytic, Apple XProtect, the Jamf Security Cloud threat engine, a vulnerability scan) made a judgement. Raw activity is never a finding, even when it is security-relevant: detections on raw activity are the job of the SIEM rules.
3. **Use the most specific class whose definition matches, then its activity.** When the class fits but has no matching activity, use activity 99 "Other" with a descriptive `activity_name`, as OCSF requires. Example: OCSF Process Activity has "Set User ID" but no "Set Group ID", so `setgid` is Process Activity, activity 99 "Set Group ID".
4. **The output must be valid OCSF 1.10.0 without invented data.** When a class requires an object that the Jamf event cannot fill, that class is not possible. Example: a summary of exec events has no process ID, and Process Activity requires a process with a process ID.
5. **Base Event (0) when no class fits.** OCSF describes Base Event as "a generic event … used to log events that are not otherwise defined by the schema". The packs use it for Telemetry V2 summaries and for unified log records.
6. **The same kind of data gets the same class in every pack.** For example, Device Inventory Info (5001) is used for device data from both Telemetry V2 and Jamf Security Cloud, and Detection Finding (2004) for every security product detection.

The class definitions quoted in the reports come from the OCSF 1.10.0 schema in `reference/ocsf/1.10.0/schema.json`.
