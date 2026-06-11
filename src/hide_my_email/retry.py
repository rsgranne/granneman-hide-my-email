from typing import Callable, TypeVar

T = TypeVar("T")


class TransientError(Exception):
    """A failure that is safe to retry exactly once (network blip, 5xx)."""


def with_one_retry(fn: Callable[[], T]) -> T:
    """Call fn; on TransientError retry exactly once, then give up.

    No loops, no backoff. This is the abuse-flag guardrail: at most two calls.
    """
    try:
        return fn()
    except TransientError:
        return fn()
