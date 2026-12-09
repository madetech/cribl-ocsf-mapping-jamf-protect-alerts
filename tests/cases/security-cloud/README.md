# Jamf Security Cloud golden cases

Golden cases for the pack `cc-jamf-security-cloud-ocsf` (`packs/security-cloud/`). Each case is `<stream>/<prefix>-<name>/` with `input.json` (one data stream event) and `expected.json` (the exact OCSF 1.10.0 output). For App Insights, `expected.json` is a list with one OCSF event per app.

| Prefix | Input |
|---|---|
| `real-` | A sanitised event from a real Jamf Security Cloud environment (one per stream) |
| `jamf-sample-` | Jamf's published sample from `reference/jamfprotect/web_protection/samples/` (schema 1.0, 2020) |
| `synthetic-` | Written for this repository from Jamf's data dictionary; assumptions in [VALIDATION.md](VALIDATION.md) |

## Input format

The stream comes from `metadata.product`. The case folder is that name without " Stream", in kebab case: `Threat Events Stream` → `threat-events`.

| Folder | Stream | Wrapper |
|---|---|---|
| `threat-events` | Threat Events Stream | `event` |
| `network-traffic` | Network Traffic Stream | `event` |
| `device-data` | Device Data Stream | none |
| `app-insights` | App Insights Stream | none |
| `vulnerability-data` | Vulnerability Data Stream | none |
| `ztna-events` | ZTNA Events Stream | `event` (assumed) |

The dispatcher sets `__sc` to `jamf.event` when that object has `metadata`, else to the whole event.

## Rules common to every stream

| OCSF field | Rule |
|---|---|
| `type_uid`, names | `type_uid` = `class_uid` × 100 + `activity_id`. |
| `metadata` | `version` 1.10.0; `product` {`vendor_name` Jamf, `name` "Jamf Security Cloud", `feature.name` = `metadata.product`}. `profiles` per stream. |
| `device.uid`, `device.uid_alt` | `deviceId`, `externalId`. |
| `device.hostname` | `userDeviceName` (threat events) or `deviceName` (device data, vulnerability data). Network traffic and ZTNA events have no host name. |
| `device.os` | From `os` ("MAC_OS 26.7.1") or `osType`. MAC_OS → macOS 300, IOS → iOS 301, IPADOS → iPadOS 302, ANDROID → Android 201, WINDOWS → Windows 100, LINUX → Linux 200, UNKNOWN or empty → Unknown 0, any other value → Other 99 with `name` = the value. `version` = the second word of `os`, else the number in brackets at the end of `deviceName`. |
| `device.owner` | `name` and `email_addr` from `user.name` and `user.email`; vulnerability data uses `user.userName` and `user.userEmail`; device data uses `device.user` and also sets `uid` = `device.user.id`. |
| `unmapped` | `schemaVersion` and the account or customer IDs, plus extras per stream. |

## Rules per stream

| Stream | OCSF class (activity) | Rules |
|---|---|---|
| `threat-events` | Detection Finding 2004 (Create 1) | `time` = `timestamp`. `severity_id` = `severity` ÷ 2. `action`: Detected → action 3 Observed, disposition 15 Detected; Blocked → 2 Denied, 2 Blocked; Resolved → 3 Observed, 11 Corrected. `status` Resolved when `action` is Resolved or `remediated` is true, else New. `metadata.uid` and `finding_info.uid` = `alertId`. `finding_info` {`title` = `eventType.description`, `desc` = `eventType.name`, `types` [`eventType.name`], `src_url` = `eventUrl`, `analytic` {`uid` = `eventType.id`, `name` = `eventType.name`, Rule}}. `message` = "`eventType.description`: app name (version)", else "`eventType.description`: destination name", else `eventType.description`. `evidences` = the app and `remediated`, `src_endpoint`, `dst_endpoint` (the IP only when the value is an IP address). Profile `security_control`. `unmapped`: `location`, `accessPoint`, `accessPointBssid`, account name. |
| `network-traffic` (events with `dns`) | DNS Activity 4003 (Traffic 6) | `time` = `timestamp`; `metadata.logged_time` = `receiptTime`. `query` {`hostname` = `hostName`, `type` = `dns.recordType`}. `answers` = one per `destination.ips` value, with `dns.recordType` and `dns.ttl` (Code function). `rcode` from `dns.responseStatus` (NOERROR 0 … REFUSED 5, else Other 99). `src_endpoint.ip` = `source.ip`. `blocked` true → Denied/Blocked, else Allowed/Allowed. Profiles `host`, `security_control`. `unmapped`: `signatureId`, `domain`, `tld`, `dns_category` = `dns.category`, `threat`. |
| `device-data` | Device Inventory Info 5001 (Collect 2) | `time` = `trigger.triggerTimeUtcMs`; `metadata.logged_time` = `lastUpdatedUtcMs`. `device` {`ip` = `publicIp`, `mac`, `model`, `is_managed` = `mdmId` is set, `last_seen_time` = `lastNetworkTrafficUtcMs`, `hw_info.vendor_name` Apple for Apple OS types, `network_interfaces` [Wireless with `mac`], `owner.uid` = `user.id`}. `unmapped`: `triggerType`, `mdmId`, `lastMdmCheckInUtcMs`, `state`, `hwPlatform`, `wanderaApp_version`. |
| `app-insights` | Software Inventory Info 5020 (Collect 2) | One event per `appInventory.apps` item (Unroll function). `time` = `trigger.triggerTimeUtcMs`. `package` {`name` = `appName`, `uid` = `packageName`, `version` = `appVersion`}. `unmapped.app` {`system`, `installation_time`, `threats`, `permissions`}. |
| `vulnerability-data` | Vulnerability Finding 2002 | `time` = `eventTimeUtcMs`. `eventType` NEW → Create 1, New; UPDATED or SAME → Update 2, New; REMEDIATED → Close 3, Resolved; else Other 99. `severity_id` from `cve.severity` (NONE 1 … CRITICAL 5). `finding_info.uid` = `<deviceId>:<cve.id>`; `types` ["Vulnerability", `eventType`]. `vulnerabilities` [{`cve` {`uid`, `desc`, `references`}, `severity`, `is_exploit_available`, `vendor_name` = `cve.attribution`}]. `device.os.version` = the scanned version. `unmapped`: `consoleUrl`, `cve_base_score`, the reported OS version, `purchasedComponents`. |
| `ztna-events` | Network Activity 4001 | ALLOW → Open 1, action Allowed, disposition Allowed. DENY → Refuse 5, action Denied, disposition Blocked, `status_detail` = `blockReason`. `app_name` = `application`; `dst_endpoint.ip` = `destinationIp`. Profiles `host`, `security_control`. `unmapped`: `signatureId`, `routeName`, `riskDetails`, `blockReason`. |

Every stream adds `observables` for the host name, IP addresses and the email address where they are present.

## Differences from the candidate OCSF files

The first OCSF candidates for each stream (supplied with the real events, not kept in this repository) differ from the pack output as follows.

| Stream | Candidate | Pack |
|---|---|---|
| Threat events | `action` Allowed for `Detected`; `severity_id` = Jamf value | `action` Observed (3), `disposition` Detected (15); `severity_id` = Jamf value ÷ 2 |
| Network traffic | No `host` profile (the `device` object is not valid without it). `connection_info` (udp), `query.class` and `answers[].class` (IN), and a `dst_endpoint` from the first answer | `profiles` [`host`, `security_control`]. No values that the event does not hold |
| Device data | `device.hw_info.model` (not an OCSF attribute); the public IP in `network_interfaces` | `device.model`; the interface has only the Wi-Fi MAC; the public IP is `device.ip` |
| App insights | `applications` list (not an OCSF attribute) | One Software Inventory Info event per app |
| Vulnerability data | `finding_info.uid` not in the event; `cvss` version 3.1 (the event has no CVSS version) | `finding_info.uid` = `<deviceId>:<cve.id>`; no `cvss`; the base score is `unmapped.cve_base_score` |
