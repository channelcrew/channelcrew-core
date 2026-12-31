import os

import pytest

from channelcrew_core.config import DEFAULTS, home, load_config, load_dotenv, secret


def test_user_settings_win_over_project_and_core(tmp_path):
    (tmp_path / "config.yaml").write_text("limits: {max_posts_per_day: 2}\n", encoding="utf-8")
    cfg = load_config(tmp_path, {"limits": {"max_posts_per_day": 9}, "clips": {"top_n": 6}})
    assert cfg["limits"] == {"max_posts_per_day": 2, "min_minutes_between_posts": 150}
    assert cfg["clips"]["top_n"] == 6
    assert DEFAULTS["limits"]["max_posts_per_day"] == 4
    assert (tmp_path / "logs").is_dir() and (tmp_path / "data").is_dir()


def test_empty_and_wrong_config(tmp_path):
    (tmp_path / "config.yaml").write_text("", encoding="utf-8")
    assert load_config(tmp_path)["channels"] == {}
    (tmp_path / "config.yaml").write_text("- a list\n", encoding="utf-8")
    with pytest.raises(ValueError):
        load_config(tmp_path)


def test_dotenv(tmp_path, monkeypatch):
    monkeypatch.setattr(os, "environ", {"CC_SET": "kept"})
    env = tmp_path / ".env"
    env.write_text("# note\nCC_SET=other\nCC_NEW=\"a=b\"\n", encoding="utf-8-sig")
    load_dotenv(env)
    assert os.environ == {"CC_SET": "kept", "CC_NEW": "a=b"}
    assert secret("CC_NEW") == "a=b"
    with pytest.raises(RuntimeError, match="CC_MISSING"):
        secret("CC_MISSING")


def test_home_can_be_moved(tmp_path, monkeypatch):
    monkeypatch.setenv("CHANNELCREW_HOME", str(tmp_path))
    assert home() == tmp_path.resolve()
