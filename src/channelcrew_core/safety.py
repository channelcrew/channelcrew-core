"""Security helpers.

  * Never shell=True; every external program gets an argument list.
  * Only download from allowed hosts; never run anything that was downloaded.
  * File names come from our own ids, never from remote titles.
  * Text from the internet or an AI is data: length-limited, control characters removed.
"""

from __future__ import annotations

import hashlib
import os
import re
import subprocess
from pathlib import Path
from urllib.parse import urlparse

ALLOWED_MEDIA_HOSTS = frozenset({
    "youtube.com", "www.youtube.com", "m.youtube.com", "youtu.be",
    "twitch.tv", "www.twitch.tv", "m.twitch.tv", "clips.twitch.tv",
    "kick.com", "www.kick.com",
    "drive.google.com",
})

_CTRL = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")
_SECRETS = re.compile(r"(access_token|fb_exchange_token|client_secret|refresh_token|key)=([^&\s]+)", re.I)
_AUTH = re.compile(r"\b(Bearer|OAuth)\s+[^\s'\",]+", re.I)


def check_url(url: str, hosts: frozenset[str] = ALLOWED_MEDIA_HOSTS) -> str:
    url = url.strip()
    parsed = urlparse(url)
    if parsed.scheme != "https" or (parsed.hostname or "").lower() not in hosts:
        raise ValueError(f"URL not allowed (https and an allowed site only): {redact(url)[:80]}")
    return url


def clean_text(text: str, limit: int = 500) -> str:
    return _CTRL.sub("", text or "").replace("\r", " ").strip()[:limit]


def redact(text: str) -> str:
    """Hide keys and tokens before text is shown or logged."""
    return _AUTH.sub(r"\1 ***", _SECRETS.sub(r"\1=***", text or ""))


def safe_id(text: str) -> str:
    return re.sub(r"[^A-Za-z0-9_-]", "_", text)[:64]


def run(cmd: list[str], timeout: int = 3600) -> subprocess.CompletedProcess:
    if not isinstance(cmd, list) or not all(isinstance(part, str) for part in cmd):
        raise TypeError("cmd must be a list of strings")
    # no stdin: ffmpeg reads the keyboard, and stray key presses can stall it
    res = subprocess.run(cmd, capture_output=True, encoding="utf-8", errors="replace",
                         timeout=timeout, stdin=subprocess.DEVNULL)
    if res.returncode != 0:
        tail = "\n".join(res.stderr.strip().splitlines()[-12:])
        raise RuntimeError(f"{Path(cmd[0]).name} failed: {redact(tail)}")
    return res


def file_hash(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def inside(base: Path, path: Path) -> Path:
    """Make sure path stays inside base (no ../ tricks)."""
    real = Path(path).resolve()
    if not real.is_relative_to(Path(base).resolve()):
        raise ValueError(f"path escapes {base}: {path}")
    return real


def write_private(path: Path, text: str) -> None:
    """Write a token file that is owner-only from the start, replacing the old one in one step."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    make_private(path.parent)
    temp = path.with_name(path.name + ".new")
    temp.unlink(missing_ok=True)
    with open(os.open(temp, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "w", encoding="utf-8") as fh:
        fh.write(text)
    os.replace(temp, path)


def make_private(path: Path) -> None:
    """Owner-only access. Windows has no such mode: the user's own folder permissions apply there."""
    if os.name == "posix":
        Path(path).chmod(0o700 if Path(path).is_dir() else 0o600)
