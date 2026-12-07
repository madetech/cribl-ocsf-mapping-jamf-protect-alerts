# Source

- File: `schema.json`: the full compiled OCSF schema (every class, object, profile and extension, with the
  dictionary and enum captions), in the OCSF export format. It is not JSON Schema.
- URL: https://schema.ocsf.io/1.10.0/export/v2/schema
- OCSF version: 1.10.0
- Use: `tests/harness/ocsf_schema.py` builds the JSON Schema for one class and the profiles an event declares
  (`metadata.profiles`) with the `ocsf-json-schema` package.
- Licence: Apache-2.0 (OCSF schema)
- Synced by: `scripts/fetch_reference.sh`
