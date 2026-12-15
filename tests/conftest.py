import pytest

from app import ratelimit


@pytest.fixture(autouse=True)
def _fresh_rate_limits():
    """Each test starts with empty rate-limit counters."""
    ratelimit.reset()
    yield
    ratelimit.reset()
