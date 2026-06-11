import pytest

from hide_my_email.retry import TransientError, with_one_retry


def test_returns_value_on_first_success():
    calls = []

    def fn():
        calls.append(1)
        return "ok"

    assert with_one_retry(fn) == "ok"
    assert len(calls) == 1


def test_retries_exactly_once_then_succeeds():
    calls = []

    def fn():
        calls.append(1)
        if len(calls) == 1:
            raise TransientError("flaky")
        return "ok"

    assert with_one_retry(fn) == "ok"
    assert len(calls) == 2


def test_stops_after_one_retry_on_persistent_transient_failure():
    calls = []

    def fn():
        calls.append(1)
        raise TransientError("still down")

    with pytest.raises(TransientError):
        with_one_retry(fn)
    assert len(calls) == 2


def test_non_transient_error_is_not_retried():
    calls = []

    def fn():
        calls.append(1)
        raise ValueError("hard failure")

    with pytest.raises(ValueError):
        with_one_retry(fn)
    assert len(calls) == 1
