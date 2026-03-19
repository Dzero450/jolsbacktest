from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)


def reset_rate_limiter_state() -> None:
    candidates = [
        getattr(limiter, "_storage", None),
        getattr(getattr(limiter, "limiter", None), "storage", None),
        getattr(getattr(limiter, "limiter", None), "_storage", None),
    ]
    for storage in candidates:
        if storage is None:
            continue
        if hasattr(storage, "reset"):
            storage.reset()
            return
        if hasattr(storage, "clear"):
            storage.clear()
            return
