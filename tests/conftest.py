import pytest

from utils import RESULT


@pytest.fixture(autouse=True)
def remove_result():
    yield
    RESULT.unlink(missing_ok=True)
