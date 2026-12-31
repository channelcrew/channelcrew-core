"""One run at a time, on Linux, macOS and Windows. The system frees the lock if the program dies."""

from __future__ import annotations

from contextlib import contextmanager

import portalocker

from .config import resolve
from .safety import safe_id


class Busy(RuntimeError):
    """Another run holds this lock."""


@contextmanager
def lock(cfg: dict, name: str):
    """`with lock(cfg, "publish"):` raises Busy at once if another run holds it."""
    path = resolve(cfg, cfg["paths"]["logs"]) / f".{safe_id(name)}.lock"
    with open(path, "a", encoding="utf-8") as fh:
        try:
            portalocker.lock(fh, portalocker.LOCK_EX | portalocker.LOCK_NB)
        except portalocker.LockException as exc:
            raise Busy(f"another run is already using '{name}'") from exc
        try:
            yield
        finally:
            portalocker.unlock(fh)
