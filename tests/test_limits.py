import calendar
import time

from channelcrew_core.limits import in_window, why_not

NOON = time.mktime((2026, 6, 15, 12, 0, 0, 0, 0, -1))


def test_daily_limit_and_spacing(db, cfg):
    cfg["channels"] = {"main": {"youtube": {"max_posts_per_day": 2}}}
    assert why_not(db, cfg, "main", "youtube", NOON) == ""
    db.add_post("clips", 1, "main", "youtube", posted_at=NOON - 86400)
    db.add_post("clips", 2, "main", "youtube", posted_at=NOON - 60 * 60)
    assert "too soon" in why_not(db, cfg, "main", "youtube", NOON)
    assert why_not(db, cfg, "main", "instagram", NOON) == ""
    assert why_not(db, cfg, "main", "youtube", NOON + 90 * 60) == ""
    db.add_post("clips", 3, "main", "youtube", posted_at=NOON + 90 * 60)
    assert "daily limit" in why_not(db, cfg, "main", "youtube", NOON + 8 * 3600)


def test_shared_account_shares_limits(db, cfg):
    cfg["channels"] = {"main": {"youtube": {"max_posts_per_day": 1}}, "second": {"youtube": {"account": "main"}}}
    db.add_post("clips", 1, "main", "youtube", posted_at=NOON - 4 * 3600)
    assert "daily limit (1)" in why_not(db, cfg, "second", "youtube", NOON).replace("reached ", "")
    assert why_not(db, cfg, "second", "instagram", NOON) == ""


def test_window_over_midnight_and_platform_override(cfg):
    cfg["channels"] = {"main": {"posting_window_utc": [16, 4], "youtube": {"posting_window_utc": [9, 12]}}}

    def at(hour):
        return calendar.timegm((2026, 6, 15, hour, 0, 0))
    assert [in_window(cfg, "main", "instagram", at(h)) for h in (3, 4, 15, 16, 23)] == [True, False, False, True, True]
    assert [in_window(cfg, "main", "youtube", at(h)) for h in (8, 9, 11, 12)] == [False, True, True, False]
