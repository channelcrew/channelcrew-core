import sys

import pytest

from channelcrew_core.safety import check_url, clean_text, inside, redact, run, safe_id


@pytest.mark.parametrize("url", ["http://youtube.com/x", "https://youtube.com.evil.example/x",
                                 "https://youtube.com@evil.example/", "file:///etc/passwd", ""])
def test_bad_urls_are_refused(url):
    with pytest.raises(ValueError):
        check_url(url)


def test_good_url():
    assert check_url(" https://youtu.be/abc ") == "https://youtu.be/abc"


def test_text_helpers():
    assert clean_text("a\x00b\x1b ", 5) == "ab"
    assert safe_id("../a b") == "___a_b"
    assert redact("x?access_token=abc&y=1") == "x?access_token=***&y=1"
    assert redact("Authorization: Bearer abc.def") == "Authorization: Bearer ***"


def test_inside(tmp_path):
    base = tmp_path / "media"
    assert inside(base, base / "a.mp4")
    for bad in (base / ".." / "x", tmp_path / "media-other" / "x"):
        with pytest.raises(ValueError):
            inside(base, bad)


def test_run():
    assert run([sys.executable, "-c", "print('hi')"]).stdout.strip() == "hi"
    with pytest.raises(TypeError):
        run("echo hi")
    with pytest.raises(RuntimeError) as err:
        run([sys.executable, "-c", "import sys; sys.exit('key=abc123')"])
    assert "abc123" not in str(err.value)
