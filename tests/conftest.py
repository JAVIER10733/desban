from __future__ import annotations

import pytest

from desban.domain.services.clasificador import Clasificador
from desban.domain.services.pricing import Pricing
from desban.domain.services.sla import SLA
from desban.infrastructure.security.crypto import AESGCMCripto


@pytest.fixture
def clasificador() -> Clasificador:
    return Clasificador()


@pytest.fixture
def pricing() -> Pricing:
    return Pricing()


@pytest.fixture
def sla() -> SLA:
    return SLA()


@pytest.fixture
def cripto() -> AESGCMCripto:
    key = "0" * 63 + "1"  # 32 bytes hex
    return AESGCMCripto(key, salt="test-salt")