import pytest

from channelcrew_core.limits import why_not
from channelcrew_core.youtube_kit import build, check, record, video_id


def test_kit_has_everything(cfg, tmp_path):
    video = tmp_path / "in.MP4"
    video.write_bytes(b"video")
    folder = build(cfg, "clips", "../7", video, "Title 😂", "Line 1\nLine 2", ["one", "two words"])
    assert folder.parent == tmp_path / "outbox"
    assert {f.name for f in folder.iterdir()} == {"video.mp4", "title.txt", "description.txt", "tags.txt", "STEPS.txt"}
    assert (folder / "video.mp4").read_bytes() == b"video"
    assert (folder / "title.txt").read_text(encoding="utf-8") == "Title 😂"
    assert (folder / "tags.txt").read_text(encoding="utf-8") == "one, two words"


@pytest.mark.parametrize("args", [("", "", []), ("x" * 101, "", []), ("ok", "é" * 2501, []), ("a <b>", "", []),
                                  ("ok", "", ["x" * 501]), ("ok", "", ["a,b"])])
def test_youtube_limits(args):
    with pytest.raises(ValueError):
        check(*args)


def test_links():
    for url in ("https://youtu.be/abcdefghijk?si=1", "https://www.youtube.com/shorts/abcdefghijk",
                "https://youtube.com/watch?v=abcdefghijk&t=1"):
        assert video_id(url) == "abcdefghijk"
    for url in ("https://example.com/watch?v=abcdefghijk", "https://youtube.com/@name", "nonsense"):
        with pytest.raises(ValueError):
            video_id(url)


def test_manual_upload_counts_towards_limits(db, cfg):
    cfg["channels"] = {"main": {}}
    record(db, "clips", 1, "main", "https://youtu.be/abcdefghijk")
    assert "too soon" in why_not(db, cfg, "main", "youtube")
