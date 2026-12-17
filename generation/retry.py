import time
from typing import Callable, TypeVar

T = TypeVar("T")


def run_with_retry(
    fn: Callable[[int], T],
    attempts: int = 3,
    delay_seconds: float = 1.0,
    label: str = "step",
) -> T:
    """Bounded retry helper with clear error reporting."""
    last_err: Exception | None = None
    for i in range(1, attempts + 1):
        try:
            return fn(i)
        except Exception as exc:
            last_err = exc
            print(f"[{label}] attempt {i}/{attempts} failed: {exc}")
            if i < attempts and delay_seconds > 0:
                time.sleep(delay_seconds)
    raise RuntimeError(f"[{label}] failed after {attempts} attempts: {last_err}") from last_err
