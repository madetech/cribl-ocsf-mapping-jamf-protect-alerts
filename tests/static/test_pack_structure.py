"""Guard tests for the pack configuration. They need no Docker."""

import re

import pytest

from tests.harness import config, wiring
from tests.harness.pack_config import PackConfigGateway

PACK = PackConfigGateway(config.PACK_DIR)
FUNCTIONS = PACK.functions()
EVALS = [f for f in FUNCTIONS if f.function_id == "eval"]
BUILT_IN_PIPELINES = {"main", "passthru", "devnull"}

# The only pipelines that may contain a Code function: Eval cannot search or loop over arrays.
CODE_ALLOWED_IN = {"jamf_common_select_records", "jamf_common_mitre_attack"}

# A computed member access with a bare field name, for example map[severity_id].
# Cribl 4.21 Eval returns undefined for it. Use a dotted path (map[jamf.match.severity]).
BARE_COMPUTED_KEY = re.compile(r"(?<=[\w)\]])\[\s*[A-Za-z_$][\w$]*\s*\]")

# Syntax that the Cribl 4.21 expression parser rejects in Eval values and filters.
UNSUPPORTED_EVAL_SYNTAX = {"=>": "arrow function", "?.": "optional chaining", "??": "nullish coalescing", "...": "spread"}
UNSUPPORTED_CODE_SYNTAX = {"?.": "optional chaining", "??": "nullish coalescing"}


def eval_expressions():
    for function in EVALS:
        for row in function.conf.get("add", []):
            yield f"{function.label} {row['name']}", str(row["value"])
    for function in FUNCTIONS:
        yield f"{function.label} filter", function.filter


def test_every_route_pipeline_exists():
    missing = set(PACK.route_pipeline_ids()) - PACK.pipeline_ids() - BUILT_IN_PIPELINES

    assert missing == set()


def test_every_chain_processor_exists():
    targets = {f.conf["processor"] for f in FUNCTIONS if f.function_id == "chain"}

    assert targets - PACK.pipeline_ids() == set()


def test_every_case_event_type_has_a_dispatcher_chain():
    dispatch_filters = [
        f.filter for f in FUNCTIONS if f.pipeline_id == "jamf_protect_dispatch" and f.function_id == "chain"
    ]
    event_types = {case.event_type for case in wiring.case_gateway().all()}

    unrouted = {t for t in event_types if not any(f"jamf.eventType == '{t}'" in f for f in dispatch_filters)}

    assert unrouted == set()


def test_code_functions_are_only_in_the_allowed_pipelines():
    code_pipelines = {f.pipeline_id for f in FUNCTIONS if f.function_id == "code"}

    assert code_pipelines <= CODE_ALLOWED_IN


@pytest.mark.parametrize("label, expression", list(eval_expressions()))
def test_eval_expression_uses_only_supported_syntax(label, expression):
    found = [name for token, name in UNSUPPORTED_EVAL_SYNTAX.items() if token in expression]
    found += [f"bare computed key {m.group()}" for m in BARE_COMPUTED_KEY.finditer(expression)]

    assert found == [], f"{label}: {expression}"


@pytest.mark.parametrize("function", [f for f in FUNCTIONS if f.function_id == "code"], ids=lambda f: f.label)
def test_code_uses_only_supported_syntax(function):
    found = [name for token, name in UNSUPPORTED_CODE_SYNTAX.items() if token in function.conf["code"]]

    assert found == []


def test_every_eval_chain_and_code_function_has_a_description():
    undocumented = [f.label for f in FUNCTIONS if f.function_id in {"eval", "chain", "code"} and not f.description]

    assert undocumented == []


def test_no_function_uses_c_lookup():
    # In Cribl 4.21 any C.Lookup() call makes every Data Preview wait for its full timeout
    # (about 10 seconds). Use a pack global variable (C.vars) or the Lookup function.
    users = [f.label for f in FUNCTIONS if "C.Lookup" in str(f.conf) or "C.Lookup" in f.filter]

    assert users == []


def test_no_function_sets_final():
    # A function with final: true sets __final on the event. That stops every remaining function in
    # every pipeline the event is in: the rest of the pack, and the rest of a customer pipeline that
    # chains into the pack. The pack output stays correct, so no golden case would show the damage.
    # route.yml final: true is allowed; it only ends the pack's own route table.
    finals = [f.label for f in FUNCTIONS if f.final]

    assert finals == []
