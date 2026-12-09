import json

import pytest

from tests.harness import config, wiring
from tests.harness.pack_archive import build_pack_archive


@pytest.fixture(scope="session")
def cribl_with_packs():
    """A logged-in Cribl gateway with every pack in packs/ installed from the working tree."""
    cribl = wiring.cribl_gateway()
    cribl.wait_until_healthy()
    cribl.log_in()
    for pack in config.PACKS:
        cribl.install_pack(pack.id, build_pack_archive(pack.dir))
    return cribl


@pytest.fixture(scope="session")
def pack_output(cribl_with_packs):
    """Returns a function that gives the pack output events for a golden case.

    The fixture runs the golden cases of each pack through that pack in one preview (one preview
    takes about 1.7 seconds). Cribl keeps the input order, so the output is cut into one slice per
    case, with as many events as the case's expected.json holds (usually one).
    """
    by_case = {}
    for pack in config.PACKS:
        cases = wiring.case_gateway(pack).all()
        if not cases:
            continue
        outputs = cribl_with_packs.run_through_pack(pack.id, [{"_raw": json.dumps(case.input_alert)} for case in cases])
        counts = [len(case.expected_events) for case in cases]
        assert len(outputs) == sum(counts), (
            f"{pack.name}: {len(cases)} cases expect {sum(counts)} output events in total, got {len(outputs)}. "
            "Run the cases one at a time to find the case that gives a different number."
        )
        start = 0
        for case, count in zip(cases, counts):
            by_case[case.id] = outputs[start : start + count]
            start += count

    def run(case):
        return by_case[case.id]

    return run
