"""Post one item to Instagram safely: one run at a time, within the limits, never twice."""

from __future__ import annotations

import time
from pathlib import Path

from . import instagram
from .db import DB
from .limits import account, why_not
from .locks import lock


class NotNow(RuntimeError):
    """Not posted, and nothing was sent. The message says why."""


def _key(project: str, item_id, channel: str) -> str:
    return f"posting:{project}:{item_id}:{channel}:instagram"


def clear_unfinished(db: DB, project: str, item_id, channel: str) -> None:
    """Call only after the user has checked that the Reel is NOT on Instagram."""
    db.set_state(_key(project, item_id, channel), None)


def post_reel(db: DB, cfg: dict, project: str, item_id, channel: str, video: Path, caption: str,
              ai_generated: bool = False) -> tuple[str, str]:
    if channel not in cfg["channels"]:
        raise NotNow(f"channel '{channel}' is not in config.yaml")
    key = _key(project, item_id, channel)
    with lock(cfg, "publish"):
        if db.one("SELECT 1 FROM posts WHERE project=? AND item_id=? AND channel=? AND platform='instagram'",
                  (project, str(item_id), channel)):
            raise NotNow("already posted")
        if db.get_state(key):
            raise NotNow("an earlier try was interrupted: check Instagram for this Reel first")
        reason = why_not(db, cfg, channel, "instagram")
        if reason:
            raise NotNow(reason)
        db.set_state(key, time.time())          # survives a crash, so a restart cannot post it again
        try:
            media, link = instagram.publish_reel(cfg, account(cfg, channel, "instagram"), video, caption,
                                                 ai_generated)
        except instagram.Uncertain as exc:
            db.log(project, "uncertain", item_id, str(exc))
            raise
        except Exception as exc:                # definitely not posted: a later try is safe
            db.set_state(key, None)
            db.log(project, "error", item_id, f"instagram: {exc}")
            raise
        db.add_post(project, item_id, channel, "instagram", media, link)
        db.set_state(key, None)
        return media, link
