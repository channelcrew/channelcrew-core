"""A one-line thank-you with tip links. It never blocks anything and never goes into videos or captions.

Shown only when a milestone is new (first post, every 25 posts, first video past 1,000 views), at most
once a week. snooze() hides it for 30 days; after that it can appear again.
"""

from __future__ import annotations

import time

from .db import DB

LINKS: dict[str, str] = {}      # e.g. {"GitHub Sponsors": "https://..."}; empty = nothing is ever shown
DAY = 86400
QUIET_DAYS = 7
SNOOZE_DAYS = 30
EVERY_POSTS = 25
VIEWS = 1000


def snooze(db: DB, now: float | None = None) -> float:
    """Hide the message for 30 days. Returns the time it may appear again."""
    until = (time.time() if now is None else now) + SNOOZE_DAYS * DAY
    db.set_state("support.snoozed_until", until)
    return until


def _new_milestones(db: DB) -> dict[str, str]:
    row = db.one("SELECT COUNT(*) n, COALESCE(MAX(views), 0) top FROM posts")
    reached = {}
    if row["n"] >= 1:
        reached["first_post"] = "Your first post is out!"
    if row["n"] >= EVERY_POSTS:
        count = row["n"] // EVERY_POSTS * EVERY_POSTS
        reached[f"posts_{count}"] = f"You have made {count} posts!"
    if row["top"] >= VIEWS:
        reached["views"] = f"A video passed {VIEWS:,} views!"
    seen = db.get_state("support.seen", [])
    return {key: text for key, text in reached.items() if key not in seen}


def message(db: DB, now: float | None = None, links: dict[str, str] | None = None) -> str:
    """The line to show now, or an empty string. Returning it counts as showing it."""
    now = time.time() if now is None else now
    links = LINKS if links is None else links
    if not links or now < db.get_state("support.snoozed_until", 0):
        return ""
    last = db.get_state("support.last_shown")
    if last is not None and now - last < QUIET_DAYS * DAY:
        return ""
    new = _new_milestones(db)
    if not new:
        return ""
    db.set_state("support.seen", db.get_state("support.seen", []) + list(new))
    db.set_state("support.last_shown", now)
    where = " | ".join(f"{name}: {link}" for name, link in links.items())
    return f"{list(new.values())[-1]} ChannelCrew is free; if it helps you, you can support it: {where}"
