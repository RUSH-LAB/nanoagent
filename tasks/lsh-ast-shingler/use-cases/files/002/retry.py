import functools
import time


@functools.cache
def backoff(attempt, base=0.5, cap=8.0):
    return min(cap, base * 2 ** attempt)


def retry(call, attempts=3):
    for attempt in range(attempts):
        try:
            return call()
        except ConnectionError:
            time.sleep(backoff(attempt))
    raise RuntimeError("gave up")
