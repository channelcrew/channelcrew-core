import json
import os
import stat
import time

import pytest
import requests

from channelcrew_core import instagram as ig
from channelcrew_core.publish import NotNow, clear_unfinished, post_reel

DAY = 86400


class Reply:
    def __init__(self, body, status=200):
        self.body, self.status_code = body, status

    def json(self):
        if self.body is None:
            raise ValueError
        return self.body


class Fake:
    """Answers by the end of the address. No test here reaches the internet."""

    def __init__(self):
        self.calls = []
        self.answers = {
            "/oauth/access_token": Reply({"access_token": "LONG", "expires_in": 60 * DAY}),
            "/me/accounts": Reply({"data": [{"instagram_business_account": {"id": "U1", "username": "Your_Channel"}}, {}]}),
            "/U1/media": Reply({"id": "C1"}),
            "graph.facebook.com/v25.0/C1": Reply({"status_code": "FINISHED"}),
            "ig-api-upload/v25.0/C1": Reply({"success": True}),
            "/media_publish": Reply({"id": "M1"}),
            "/M1": Reply({"permalink": "https://www.instagram.com/reel/x/"}),
        }

    def __call__(self, method, url, **kwargs):
        self.calls.append((method, url, kwargs))
        answer = next(value for end, value in self.answers.items() if url.endswith(end))
        if isinstance(answer, Exception):
            raise answer
        return answer

    def count(self, end):
        return sum(url.endswith(end) for _, url, _ in self.calls)


@pytest.fixture
def fake(monkeypatch):
    server = Fake()
    monkeypatch.setattr(ig.requests, "request", server)
    monkeypatch.setenv("META_APP_ID", "app")
    monkeypatch.setenv("META_APP_SECRET", "app-secret")
    return server


@pytest.fixture
def ready(cfg, fake, tmp_path):
    cfg["channels"] = {"main": {}}
    ig.connect(cfg, "main", "SHORT")
    video = tmp_path / "v.mp4"
    video.write_bytes(b"video")
    return video


def test_connect_saves_a_private_token(cfg, fake):
    assert ig.connect(cfg, "main", "SHORT", "@your_channel") == "Your_Channel"
    path = ig._path(cfg, "main")
    assert json.loads(path.read_text())["token"] == "LONG"
    if os.name == "posix":
        assert stat.S_IMODE(path.stat().st_mode) == 0o600
    with pytest.raises(ig.InstagramError, match="Your_Channel"):
        ig.connect(cfg, "main", "SHORT", "someone_else")


def test_post_is_recorded_and_never_repeated(db, cfg, fake, ready):
    assert post_reel(db, cfg, "clips", 1, "main", ready, "Hi", ai_generated=True)[0] == "M1"
    prepared = next(kw["data"] for _, url, kw in fake.calls if url.endswith("/U1/media"))
    assert prepared["is_ai_generated"] == "true"
    assert db.one("SELECT url FROM posts")["url"].endswith("/reel/x/")
    with pytest.raises(NotNow, match="already posted"):
        post_reel(db, cfg, "clips", 1, "main", ready, "Hi")
    with pytest.raises(NotNow, match="too soon"):
        post_reel(db, cfg, "clips", 2, "main", ready, "Hi")
    assert fake.count("/media_publish") == 1


@pytest.mark.parametrize("answer", [requests.Timeout("slow"), Reply({"error": {"message": "oops"}}, 500),
                                    Reply(None), Reply({})])
def test_unclear_answer_blocks_a_second_post(db, cfg, fake, ready, answer):
    fake.answers["/media_publish"] = answer
    with pytest.raises(ig.Uncertain):
        post_reel(db, cfg, "clips", 1, "main", ready, "Hi")
    with pytest.raises(NotNow, match="check Instagram"):
        post_reel(db, cfg, "clips", 1, "main", ready, "Hi")
    assert fake.count("/media_publish") == 1
    fake.answers["/media_publish"] = Reply({"id": "M1"})
    clear_unfinished(db, "clips", 1, "main")
    assert post_reel(db, cfg, "clips", 1, "main", ready, "Hi")[0] == "M1"


def test_clear_refusal_can_be_retried(db, cfg, fake, ready):
    fake.answers["/media_publish"] = Reply({"error": {"message": "not allowed", "code": 10}}, 400)
    with pytest.raises(ig.InstagramError, match="not allowed") as err:
        post_reel(db, cfg, "clips", 1, "main", ready, "Hi")
    assert not isinstance(err.value, ig.Uncertain)
    fake.answers["/media_publish"] = Reply({"id": "M1"})
    assert post_reel(db, cfg, "clips", 1, "main", ready, "Hi")[0] == "M1"


def test_missing_link_is_still_a_success(db, cfg, fake, ready):
    fake.answers["/M1"] = requests.ConnectionError("down")
    assert post_reel(db, cfg, "clips", 1, "main", ready, "Hi") == ("M1", "")


def test_tokens_stay_out_of_errors(cfg, fake):
    fake.answers["/oauth/access_token"] = requests.ConnectionError(
        "url: /x?client_secret=app-secret&fb_exchange_token=SHORT")
    with pytest.raises(ig.InstagramError) as err:
        ig.connect(cfg, "main", "SHORT")
    assert "SHORT" not in str(err.value) and "app-secret" not in str(err.value)
    assert err.value.__cause__ is None and err.value.__suppress_context__


def test_token_refresh(cfg, fake):
    ig._save(cfg, "main", "OLD", "U1", time.time() + 5 * DAY)
    fake.answers["/oauth/access_token"] = requests.ConnectionError("down")
    assert ig._load(cfg, "main")["token"] == "OLD"
    ig._save(cfg, "main", "OLD", "U1", time.time() - 1)
    with pytest.raises(ig.InstagramError, match="expired"):
        ig._load(cfg, "main")
    fake.answers["/oauth/access_token"] = Reply({"access_token": "NEW"})
    assert ig._load(cfg, "main")["token"] == "NEW"


def test_caption_limits_and_unknown_views(cfg, fake, ready):
    ig.check_caption("#a #b #c #d #e")
    for bad in ("#a #b #c #d #e #f", "x" * 2201):
        with pytest.raises(ValueError):
            ig.check_caption(bad)
    fake.answers["/M1"] = Reply({"like_count": 3, "comments_count": 0})
    assert ig.stats(cfg, "main", "M1") == {"views": None, "likes": 3, "comments": 0}
