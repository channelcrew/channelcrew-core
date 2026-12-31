from channelcrew_core.support import DAY, message, snooze

LINKS = {"Tips": "https://example.com/tip"}
T = 1_800_000_000


def posts(db, count, start=0):
    for n in range(start, count):
        db.add_post("clips", n, "main", "youtube")


def test_nothing_without_links_or_posts(db):
    assert message(db, T, LINKS) == ""
    posts(db, 1)
    assert message(db, T, {}) == ""


def test_once_per_milestone_and_once_a_week(db):
    posts(db, 1)
    assert "first post" in message(db, T, LINKS)
    assert message(db, T + 30 * DAY, LINKS) == ""
    posts(db, 25, start=1)
    assert "25 posts" in message(db, T + 31 * DAY, LINKS)
    db.x("UPDATE posts SET views=1500 WHERE id=1")
    assert message(db, T + 37 * DAY, LINKS) == ""
    assert "1,000 views" in message(db, T + 38 * DAY, LINKS)


def test_switched_off_for_30_days_then_back(db):
    posts(db, 1)
    assert snooze(db, T) == T + 30 * DAY
    assert message(db, T + 29 * DAY, LINKS) == ""
    assert "first post" in message(db, T + 30 * DAY, LINKS)
