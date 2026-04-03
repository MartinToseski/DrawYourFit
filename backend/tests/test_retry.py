import pytest
from backend_api.retry import retry

def test_retry_eventual_success():
    call_count = 0

    def unreliable_func():
        nonlocal call_count
        call_count += 1
        if call_count < 2:
            raise ValueError("Fail")
        return "Success"

    result = retry(unreliable_func, attempts=3, delay=0)
    assert result == "Success"
    assert call_count == 2

def test_retry_max_attempts_reached():
    def always_fails():
        raise ValueError("Constant failure")

    with pytest.raises(ValueError, match="Constant failure"):
        retry(always_fails, attempts=2, delay=0)