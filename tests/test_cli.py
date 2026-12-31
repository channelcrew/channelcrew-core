import builtins
import os
import stat

import pytest

from channelcrew_core import cli, instagram
from channelcrew_core.config import load_config, resolve
from channelcrew_core.db import DB


@pytest.fixture
def folder(tmp_path, monkeypatch):
    monkeypatch.setenv("CHANNELCREW_HOME", str(tmp_path))
    monkeypatch.setattr(os, "environ", os.environ.copy())      # keep .env values out of other tests
    assert cli.main(["init"]) == 0
    (tmp_path / "v.mp4").write_bytes(b"video")
    return tmp_path


@pytest.fixture
def sent(monkeypatch):
    calls = []

    def fake(cfg, account, video, caption, ai_generated=False):
        calls.append((account, caption, ai_generated))
        return "M1", "https://www.instagram.com/reel/x/"
    monkeypatch.setattr(instagram, "publish_reel", fake)
    return calls


def answer(monkeypatch, text):
    monkeypatch.setattr(builtins, "input", lambda question: text)


def test_init_never_overwrites(folder):
    if os.name == "posix":
        assert stat.S_IMODE((folder / ".env").stat().st_mode) == 0o600
    (folder / ".env").write_text("META_APP_ID=mine\n", encoding="utf-8")
    assert cli.main(["init"]) == 0
    assert (folder / ".env").read_text(encoding="utf-8") == "META_APP_ID=mine\n"


def test_kit_then_posted(folder, capsys):
    (folder / "d.txt").write_text("About 😂", encoding="utf-8")
    assert cli.main(["kit", "one", str(folder / "v.mp4"), "--title", "Hi", "--description-file",
                     str(folder / "d.txt"), "--tags", "a, b,"]) == 0
    assert (folder / "outbox/manual-one/tags.txt").read_text(encoding="utf-8") == "a, b"
    link = "https://youtu.be/abcdefghijk"
    assert cli.main(["posted", "one", link]) == 0
    assert cli.main(["posted", "one", link]) == 1
    assert "already saved" in capsys.readouterr().err
    assert cli.main(["posted", "two", link, "--channel", "nope"]) == 1


def test_reel_asks_first(folder, sent, monkeypatch, capsys):
    command = ["reel", "one", str(folder / "v.mp4"), "--caption", "Hi #a", "--ai"]
    answer(monkeypatch, "")
    assert cli.main(command) == 0 and sent == []
    answer(monkeypatch, "y")
    assert cli.main(command) == 0 and sent == [("main", "Hi #a", True)]
    assert "instagram.com/reel/x" in capsys.readouterr().out
    assert cli.main(command) == 1 and len(sent) == 1


def test_unclear_reel_needs_a_check(folder, sent, monkeypatch):
    command = ["reel", "one", str(folder / "v.mp4"), "--yes"]
    good = instagram.publish_reel

    def unclear(*args, **kwargs):
        raise instagram.Uncertain("no answer")
    monkeypatch.setattr(instagram, "publish_reel", unclear)
    assert cli.main(command) == 1
    monkeypatch.setattr(instagram, "publish_reel", good)
    answer(monkeypatch, "n")
    assert cli.main(["reel-clear", "one"]) == 0
    assert cli.main(command) == 1 and sent == []
    answer(monkeypatch, "y")
    assert cli.main(["reel-clear", "one"]) == 0
    assert cli.main(command) == 0 and len(sent) == 1


def test_connect_keeps_the_token_hidden(folder, monkeypatch, capsys):
    monkeypatch.setattr(cli.getpass, "getpass", lambda prompt: "PASTED")
    monkeypatch.setattr(instagram, "connect", lambda cfg, account, token, username: "your_channel")
    assert cli.main(["instagram-connect"]) == 0
    out = capsys.readouterr()
    assert "@your_channel" in out.out and "PASTED" not in out.out + out.err


def test_support_off(folder):
    assert cli.main(["support-off"]) == 0
    cfg = load_config()
    with DB(resolve(cfg, cfg["paths"]["db"])) as db:
        assert db.get_state("support.snoozed_until")
