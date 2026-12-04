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
    """Returns a function that gives the pack output events for a golden case.

    The first call runs every golden case through Cribl in one preview (one preview takes about
    1.7 seconds). Each case input gives exactly one output event, in input order.
    """
    import json

    cases = wiring.case_gateway().all()
    outputs = cribl_with_pack.run_through_pack(
        config.PACK_ID, [{"_raw": json.dumps(case.input_alert)} for case in cases]
    )
    assert len(outputs) == len(cases), f"{len(cases)} cases gave {len(outputs)} output events"
    by_case = {case.id: [output] for case, output in zip(cases, outputs)}

    def run(case):
        return by_case[case.id]

    return run
