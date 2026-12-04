import pytest

from tests.harness import config, wiring
from tests.harness.pack_archive import build_pack_archive


@pytest.fixture(scope="session")
def cribl_with_pack():
    """A logged-in Cribl gateway with the current pack/ installed."""
    cribl = wiring.cribl_gateway()
    cribl.wait_until_healthy()
    cribl.log_in()
    cribl.install_pack(config.PACK_ID, build_pack_archive(config.PACK_DIR))
    return cribl


@pytest.fixture(scope="session")
def pack_output(cribl_with_pack):
    """Returns a function that gives the pack output events for a golden case. Each case runs through
    Cribl once per test session; the output-equality and OCSF-validity tests share the result."""
    import json

    outputs = {}

    def run(case):
        if case.id not in outputs:
            outputs[case.id] = cribl_with_pack.run_through_pack(config.PACK_ID, [{"_raw": json.dumps(case.input_alert)}])
        return outputs[case.id]

    return run
