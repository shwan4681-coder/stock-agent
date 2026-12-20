"""Stale-while-revalidate cache for slow loaders, so loading spinners rarely appear.

- get(): the first call waits for the result (or joins a background computation already running); later calls
  return the last result instantly. Once a result is older than `ttl`, it is refetched in a background thread and
  the old result keeps being served until the new one is ready.
- keep_warm: while anyone used the value within that many seconds, a background loop refreshes it every `ttl`
  (used for the live market data, so active users never wait and still see about 1-minute-fresh prices).
- warm(): run a loader job in the background at most once per interval (fills caches before anyone opens the page).
Values are stored pickled, so every caller gets its own copy (same safety as st.cache_data).
Refreshes call the undecorated function (`__wrapped__`) so an st.cache_data layer cannot hand back the old value.
"""

from __future__ import annotations

import pickle
import threading
import time
from concurrent.futures import Future
from typing import Any, Callable

SWR_REV = "swr_v2"

_LOCK = threading.Lock()
_VALUES: dict[tuple, tuple[bytes, float]] = {}
_INFLIGHT: dict[tuple, Future] = {}
_LAST_USE: dict[tuple, float] = {}
_KEEPERS: set[tuple] = set()
_WARM_LAST: dict[str, float] = {}
_WARMING: set[str] = set()


def _fn_id(fn: Callable) -> tuple[str, str]:
    return getattr(fn, "__module__", ""), getattr(fn, "__qualname__", repr(fn))


def _key(fn: Callable, args: tuple, kwargs: dict) -> tuple:
    return (*_fn_id(fn), args, tuple(sorted(kwargs.items())))


def _submit(key: tuple, fn: Callable, args: tuple, kwargs: dict) -> Future:
    """Start one computation per key in its own daemon thread (never queued behind other slow jobs)."""
    with _LOCK:
        fut = _INFLIGHT.get(key)
        if fut is not None:
            return fut
        fut = Future()
        _INFLIGHT[key] = fut

    def work() -> None:
        try:
            raw = getattr(fn, "__wrapped__", fn)
            blob = pickle.dumps(raw(*args, **kwargs), protocol=pickle.HIGHEST_PROTOCOL)
            with _LOCK:
                _VALUES[key] = (blob, time.time())
                _INFLIGHT.pop(key, None)
            fut.set_result(True)
        except BaseException as exc:  # keep serving the previous value; first-time callers get the error
            with _LOCK:
                _INFLIGHT.pop(key, None)
            fut.set_exception(exc)

    threading.Thread(target=work, daemon=True, name=f"swr-{key[1]}").start()
    return fut


def _ensure_keeper(key: tuple, fn: Callable, args: tuple, kwargs: dict, ttl: float, keep_warm: float) -> None:
    with _LOCK:
        if key in _KEEPERS:
            return
        _KEEPERS.add(key)

    def loop() -> None:
        try:
            while True:
                time.sleep(max(5.0, ttl / 4.0))
                with _LOCK:
                    idle = time.time() - _LAST_USE.get(key, 0.0) > keep_warm
                    hit = _VALUES.get(key)
                if idle:
                    return
                if hit is None or time.time() - hit[1] > ttl:
                    try:
                        _submit(key, fn, args, kwargs).result()
                    except Exception:
                        time.sleep(ttl)  # back off (e.g., rate limit) and keep serving the last value
        finally:
            with _LOCK:
                _KEEPERS.discard(key)

    threading.Thread(target=loop, daemon=True, name=f"swr-keep-{key[1]}").start()


def get(
    fn: Callable,
    *args: Any,
    ttl: float,
    keep_warm: float = 0.0,
    max_stale: float | None = None,
    wait_refresh: bool = False,
    **kwargs: Any,
) -> Any:
    """max_stale: never show a value older than this without waiting for a fresh one (e.g., after a long idle)."""
    key = _key(fn, args, kwargs)
    now = time.time()
    with _LOCK:
        hit = _VALUES.get(key)
        _LAST_USE[key] = now
    too_old = hit is not None and max_stale is not None and now - hit[1] > max_stale
    if hit is None or too_old or (wait_refresh and now - hit[1] > ttl):
        try:
            _submit(key, fn, args, kwargs).result()  # wait (joins an in-flight prewarm/refresh)
        except Exception:
            if hit is None:
                raise
            # refresh failed: an old value beats an error page
        with _LOCK:
            hit = _VALUES.get(key, hit)
    elif now - hit[1] > ttl:
        _submit(key, fn, args, kwargs)  # serve the stale value now, refetch in the background
    if keep_warm > 0:
        _ensure_keeper(key, fn, args, kwargs, ttl, keep_warm)
    return pickle.loads(hit[0])


def age(fn: Callable, *args: Any, **kwargs: Any) -> tuple[float | None, bool]:
    """(seconds since the shown value was fetched or None, whether a refresh is running)."""
    key = _key(fn, args, kwargs)
    with _LOCK:
        hit = _VALUES.get(key)
        busy = key in _INFLIGHT
    return (time.time() - hit[1] if hit else None), busy


def clear(fn: Callable | None = None) -> None:
    """Drop stored values (all, or one function's) so the next get() refetches and waits."""
    with _LOCK:
        if fn is None:
            _VALUES.clear()
            return
        fid = _fn_id(fn)
        for k in [k for k in _VALUES if k[:2] == fid]:
            del _VALUES[k]


def warm(name: str, job: Callable[[], Any], every: float, delay: float = 3.0) -> None:
    """Run job() in a background thread at most once per `every` seconds (skipped while a previous run is going)."""
    now = time.time()
    with _LOCK:
        if name in _WARMING or now - _WARM_LAST.get(name, float("-inf")) < every:
            return
        _WARM_LAST[name] = now
        _WARMING.add(name)

    def run() -> None:
        try:
            time.sleep(delay)
            job()
        except Exception:
            pass
        finally:
            with _LOCK:
                _WARMING.discard(name)

    threading.Thread(target=run, daemon=True, name=f"swr-warm-{name}").start()
