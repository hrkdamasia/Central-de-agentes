import json
import sys
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
FIXTURES = Path(__file__).parent / "fixtures"


@pytest.fixture
def fixture_json():
    def carregar(nome: str):
        return json.loads((FIXTURES / nome).read_text())
    return carregar


@pytest.fixture
def config():
    from comite.config import carregar
    return carregar()
