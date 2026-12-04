"""Builds the pack's Data Preview samples (default/samples.yml, data/samples/*.json) from the golden cases."""

import json

import yaml

from tests.harness.cases import GoldenCase


def sample_id(case: GoldenCase) -> str:
    return f"jamf_{case.event_type}_{case.name}".replace("-", "_")


def sample_files(cases: list[GoldenCase]) -> dict[str, str]:
    """Return {path relative to the pack dir: file text} for every case."""
    files = {}
    index = {}
    for case in cases:
        events = json.dumps([{"_raw": json.dumps(case.input_alert)}], indent=2) + "\n"
        files[f"data/samples/{sample_id(case)}.json"] = events
        index[sample_id(case)] = {
            "sampleName": f"{sample_id(case)}.json",
            "created": 0,
            "size": len(events.encode()),
            "numEvents": 1,
            "isPackOnly": True,
        }
    files["default/samples.yml"] = yaml.safe_dump(index, sort_keys=True)
    return files
