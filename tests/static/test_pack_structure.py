"""Guard tests for the pack configuration. They need no Docker."""

import json
import re

import pytest
import yaml

from tests.harness import config, wiring
from tests.harness.pack_config import PackConfigGateway

GATEWAYS = {pack.name: PackConfigGateway(pack.dir) for pack in config.PACKS}
# (pack name, function) for every function in every pack.
PACK_FUNCTIONS = [(name, f) for name, gateway in GATEWAYS.items() for f in gateway.functions()]
EVALS = [(name, f) for name, f in PACK_FUNCTIONS if f.function_id == "eval"]
BUILT_IN_PIPELINES = {"main", "passthru", "devnull"}

# The only pipelines, per pack, that may contain a Code function: Eval cannot search or loop over arrays.
CODE_ALLOWED_IN = {
    "alerts": {"jamf_common_select_records", "jamf_common_mitre_attack"},
    "security-cloud": {"jamf_sc_network_traffic_to_ocsf_4003"},
    "telemetry-v2": {"jamf_tv2_summary_to_ocsf_0"},
}

# Telemetry V2 sends a summary type for any event type (<type>_summary). One generic Chain routes them all.
SUMMARY_CHAIN_FILTER = "/_summary$/.test(jamf.event_type_name)"

# A computed member access with a bare field name, for example map[severity_id].
# Cribl 4.21 Eval returns undefined for it. Use a dotted path (map[jamf.match.severity]).
BARE_COMPUTED_KEY = re.compile(r"(?<=[\w)\]])\[\s*[A-Za-z_$][\w$]*\s*\]")

# Syntax that the Cribl 4.21 expression parser rejects in Eval values and filters.
UNSUPPORTED_EVAL_SYNTAX = {"=>": "arrow function", "?.": "optional chaining", "??": "nullish coalescing", "...": "spread"}
UNSUPPORTED_CODE_SYNTAX = {"?.": "optional chaining", "??": "nullish coalescing"}


def eval_expressions():
    for name, function in EVALS:
        for row in function.conf.get("add", []):
            yield f"{name}:{function.label} {row['name']}", str(row["value"])
    for name, function in PACK_FUNCTIONS:
        yield f"{name}:{function.label} filter", function.filter


@pytest.mark.parametrize("pack", config.PACKS, ids=lambda p: p.name)
def test_every_route_pipeline_exists(pack):
    gateway = GATEWAYS[pack.name]

    missing = set(gateway.route_pipeline_ids()) - gateway.pipeline_ids() - BUILT_IN_PIPELINES

    assert missing == set()


@pytest.mark.parametrize("pack", config.PACKS, ids=lambda p: p.name)
def test_every_chain_processor_exists(pack):
    gateway = GATEWAYS[pack.name]
    targets = {f.conf["processor"] for f in gateway.functions() if f.function_id == "chain"}

    # A Chain inside a pack can target only pipelines of the same pack.
    assert targets - gateway.pipeline_ids() == set()


@pytest.mark.parametrize("pack", config.PACKS, ids=lambda p: p.name)
def test_every_case_event_type_has_a_dispatcher_chain(pack):
    # The dispatcher is the pipeline that the pack's routes send events to.
    gateway = GATEWAYS[pack.name]
    dispatchers = set(gateway.route_pipeline_ids())
    dispatch_filters = [f.filter for f in gateway.functions() if f.pipeline_id in dispatchers and f.function_id == "chain"]
    event_types = {case.event_type for case in wiring.case_gateway(pack).all()}

    def routed(event_type):
        exact = any(f"== '{event_type}'" in f for f in dispatch_filters)
        summary = event_type.endswith("_summary") and SUMMARY_CHAIN_FILTER in dispatch_filters
        return exact or summary

    unrouted = {t for t in event_types if not routed(t)}

    assert unrouted == set()


@pytest.mark.parametrize("pack", config.PACKS, ids=lambda p: p.name)
def test_code_functions_are_only_in_the_allowed_pipelines(pack):
    code_pipelines = {f.pipeline_id for f in GATEWAYS[pack.name].functions() if f.function_id == "code"}

    assert code_pipelines <= CODE_ALLOWED_IN.get(pack.name, set())


@pytest.mark.parametrize("label, expression", list(eval_expressions()))
def test_eval_expression_uses_only_supported_syntax(label, expression):
    found = [name for token, name in UNSUPPORTED_EVAL_SYNTAX.items() if token in expression]
    found += [f"bare computed key {m.group()}" for m in BARE_COMPUTED_KEY.finditer(expression)]

    assert found == [], f"{label}: {expression}"


@pytest.mark.parametrize(
    "function", [f for _, f in PACK_FUNCTIONS if f.function_id == "code"],
    ids=[f"{n}:{f.label}" for n, f in PACK_FUNCTIONS if f.function_id == "code"],
)
def test_code_uses_only_supported_syntax(function):
    found = [name for token, name in UNSUPPORTED_CODE_SYNTAX.items() if token in function.conf["code"]]

    assert found == []


def test_every_eval_chain_and_code_function_has_a_description():
    undocumented = [f"{n}:{f.label}" for n, f in PACK_FUNCTIONS if f.function_id in {"eval", "chain", "code"} and not f.description]

    assert undocumented == []


def test_no_function_uses_c_lookup():
    # In Cribl 4.21 any C.Lookup() call makes every Data Preview wait for its full timeout
    # (about 10 seconds). Use a pack global variable (C.vars) or the Lookup function.
    users = [f"{n}:{f.label}" for n, f in PACK_FUNCTIONS if "C.Lookup" in str(f.conf) or "C.Lookup" in f.filter]

    assert users == []


def test_no_function_sets_final():
    # A function with final: true sets __final on the event. That stops every remaining function in
    # every pipeline the event is in: the rest of the pack, and the rest of a customer pipeline that
    # chains into the pack. The pack output stays correct, so no golden case would show the damage.
    # route.yml final: true is allowed; it only ends the pack's own route table.
    finals = [f"{n}:{f.label}" for n, f in PACK_FUNCTIONS if f.final]

    assert finals == []


def test_the_release_workflow_offers_every_pack_and_no_other():
    workflow = yaml.safe_load((config.REPO_ROOT / ".github" / "workflows" / "release.yml").read_text())
    # PyYAML reads the bare key `on` as the boolean True.
    triggers = workflow.get("on", workflow.get(True))

    offered = triggers["workflow_dispatch"]["inputs"]["pack"]["options"]

    assert sorted(offered) == sorted(p.name for p in config.PACKS), "update the pack options in .github/workflows/release.yml"


def _workflow(name):
    return yaml.safe_load((config.REPO_ROOT / ".github" / "workflows" / name).read_text())


def _version_key(version):
    return tuple(int(part) for part in version.split("."))


def ci_cribl_versions():
    return _workflow("test.yml")["jobs"]["pack-in-cribl"]["strategy"]["matrix"]["cribl-version"]


@pytest.mark.parametrize("pack", config.PACKS, ids=lambda p: p.name)
def test_each_pack_declares_the_lowest_tested_cribl_version(pack):
    package = json.loads((pack.dir / "package.json").read_text())

    assert package["minLogStreamVersion"] == min(ci_cribl_versions(), key=_version_key), (
        "minLogStreamVersion must be the lowest cribl-version in .github/workflows/test.yml"
    )


def test_the_release_workflow_tests_the_same_cribl_versions_as_ci():
    steps = _workflow("release.yml")["jobs"]["release"]["steps"]
    release_versions = next(s["env"]["CRIBL_VERSIONS"] for s in steps if s.get("id") == "tests").split()

    assert release_versions == ci_cribl_versions(), "CRIBL_VERSIONS in release.yml must equal the cribl-version matrix in test.yml"
