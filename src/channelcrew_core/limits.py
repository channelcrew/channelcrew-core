"""When may a channel post? Limits count per destination account, so channels sharing one account
share its daily limit and spacing.

    channels:
      main:
        posting_window_utc: [16, 4]       # optional, 16:00-04:00 UTC
        youtube: {max_posts_per_day: 3}
      second:
        youtube: {account: main}          # posts to main's YouTube account
"""

from __future__ import annotations

import time

from .db import DB


def _platform(cfg: dict, channel: str, platform: str) -> dict:
    return (cfg["channels"].get(channel) or {}).get(platform) or {}


def account(cfg: dict, channel: str, platform: str) -> str:
    return _platform(cfg, channel, platform).get("account", channel)


def _owner(cfg: dict, channel: str, platform: str) -> str:
    """The channel entry holding the account's settings (an account need not be a channel)."""
    name = account(cfg, channel, platform)
    return name if name in cfg["channels"] else channel


def in_window(cfg: dict, channel: str, platform: str, now: float | None = None) -> bool:
    owner = _owner(cfg, channel, platform)
    window = (_platform(cfg, channel, platform).get("posting_window_utc")
              or _platform(cfg, owner, platform).get("posting_window_utc")
              or (cfg["channels"].get(owner) or {}).get("posting_window_utc"))
    if not window:
        return True
    start, end = (int(hour) for hour in window)
    hour = time.gmtime(now).tm_hour
    return start <= hour < end if start < end else hour >= start or hour < end


def why_not(db: DB, cfg: dict, channel: str, platform: str, now: float | None = None) -> str:
    """Empty string = may post now; otherwise the reason, in words the user can read."""
    now = time.time() if now is None else now
    name = account(cfg, channel, platform)
    sharing = {c for c in cfg["channels"] if account(cfg, c, platform) == name} | {channel}
    marks = ",".join("?" * len(sharing))
    day = time.localtime(now)
    midnight = time.mktime((day.tm_year, day.tm_mon, day.tm_mday, 0, 0, 0, 0, 0, -1))
    row = db.one(f"SELECT COALESCE(SUM(posted_at>=?), 0) today, MAX(posted_at) last FROM posts "
                 f"WHERE channel IN ({marks}) AND platform=?", (midnight, *sharing, platform))
    limit = _platform(cfg, _owner(cfg, channel, platform), platform).get(
        "max_posts_per_day", cfg["limits"]["max_posts_per_day"])
    if row["today"] >= limit:
        return f"daily limit reached ({limit})"
    if row["last"] is not None:
        wait = cfg["limits"]["min_minutes_between_posts"] - (now - row["last"]) / 60
        if wait > 0:
            return f"too soon after the last post ({int(wait) + 1} min left)"
    if not in_window(cfg, channel, platform, now):
        return "outside the posting window"
    return ""
