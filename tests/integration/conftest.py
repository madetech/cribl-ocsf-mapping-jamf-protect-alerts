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
