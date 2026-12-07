"""Composition root: builds the harness objects from tests/harness/config.py."""

from tests.harness import config
from tests.harness.cases import CaseFolderGateway
from tests.harness.ocsf_schema import OcsfSchemaFileGateway
from tests.harness.validate_ocsf_event import ValidateOcsfEvent


def case_gateway(pack: config.Pack) -> CaseFolderGateway:
    return CaseFolderGateway(pack.name, pack.cases_dir)


def all_cases() -> list:
    """The golden cases of every pack."""
    return [case for pack in config.PACKS for case in case_gateway(pack).all()]


_OCSF_SCHEMA_GATEWAY = OcsfSchemaFileGateway(config.OCSF_SCHEMA_FILE)


def validate_ocsf_event() -> ValidateOcsfEvent:
    # One gateway for the whole test session: the export is 4.8 MB, and class schemas are cached.
    return ValidateOcsfEvent(_OCSF_SCHEMA_GATEWAY)


def cribl_gateway():
    from tests.harness.cribl_gateway import CriblGateway

    return CriblGateway(config.CRIBL_URL, config.CRIBL_USERNAME, config.CRIBL_PASSWORD)
