"""Composition root: builds the harness objects from tests/harness/config.py."""

from tests.harness import config
from tests.harness.cases import CaseFolderGateway
from tests.harness.ocsf_schema import OcsfSchemaFileGateway
from tests.harness.validate_ocsf_event import ValidateOcsfEvent


def case_gateway() -> CaseFolderGateway:
    return CaseFolderGateway(config.CASES_DIR)


def validate_ocsf_event() -> ValidateOcsfEvent:
    return ValidateOcsfEvent(
        OcsfSchemaFileGateway(config.OCSF_SCHEMA_FILE, config.OCSF_VERSION, config.OCSF_PROFILES)
    )


def cribl_gateway():
    from tests.harness.cribl_gateway import CriblGateway

    return CriblGateway(config.CRIBL_URL, config.CRIBL_USERNAME, config.CRIBL_PASSWORD)
