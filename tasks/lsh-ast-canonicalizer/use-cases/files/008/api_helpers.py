"""Small helpers for calling the weather API without getting banned.

throttle() keeps us under the per-minute quota, retry() backs off on 429 and 5xx,
and stats() prints what happened at the end of the nightly job.
"""

import functools
import random
import time
import urllib.error
import urllib.request

PER_MINUTE = 50


def throttle(per_minute=PER_MINUTE):
    def wrap(call):
        sent = 0
        window_start = time.monotonic()

        @functools.wraps(call)
        def limited(*args, **kwargs):
            nonlocal window_start, sent
            global waited, requests
            now = time.monotonic()
            if now - window_start >= 60:
                window_start, sent = now, 0
            if sent >= per_minute:
                pause = 60 - (now - window_start)
                time.sleep(pause)
                waited += pause
                window_start, sent = time.monotonic(), 0
            sent += 1
            requests += 1
            return call(*args, **kwargs)

        return limited

    return wrap


def retry(attempts=4, base=0.5, retry_on=(429, 500, 502, 503, 504)):
    def wrap(call):
        @functools.wraps(call)
        def patient(*args, **kwargs):
            global retries
            for attempt in range(attempts):
                try:
                    return call(*args, **kwargs)
                except urllib.error.HTTPError as error:
                    if error.code not in retry_on or attempt == attempts - 1:
                        raise
                    retries += 1
                    delay = base * 2**attempt + random.uniform(0, base)
                    time.sleep(delay)
            return None

        return patient

    return wrap


@retry(attempts=5)
@throttle(per_minute=PER_MINUTE - 5)
def fetch(url, timeout=10):
    with urllib.request.urlopen(url, timeout=timeout) as response:
        return response.read().decode()


def stats():
    print(f"{requests} requests, {retries} retries, {waited:.1f}s spent waiting for the quota")


requests = retries = 0
waited = 0.0
