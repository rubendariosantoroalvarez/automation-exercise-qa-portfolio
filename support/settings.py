"""Non-production target and deliberately serial request pacing."""
from pathlib import Path
from threading import Lock
from time import monotonic, sleep

BASE_URL = "https://automationexercise.com"
REPORT_DIR = Path("reports")
_MIN_INTERVAL = 1.15
_lock = Lock()
_last = 0.0


def enable_readonly_batch_pacing() -> None:
    """Increase programmatic UI action spacing to at least two seconds."""
    global _MIN_INTERVAL
    with _lock:
        _MIN_INTERVAL=max(_MIN_INTERVAL,2.0)


def pace() -> None:
    """Limit programmatic navigation/actions to approximately one per second."""
    global _last
    with _lock:
        wait = _MIN_INTERVAL - (monotonic() - _last)
        if wait > 0:
            sleep(wait)
        _last = monotonic()
