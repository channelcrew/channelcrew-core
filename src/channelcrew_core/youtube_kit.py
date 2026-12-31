"""YouTube upload kit: a folder with everything for a one-minute manual upload.

This is the default because YouTube locks uploads from unaudited API projects to private.
"""

from __future__ import annotations

import re
import shutil
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from .config import resolve
from .db import DB
from .safety import safe_id

_VIDEO_ID = re.compile(r"[A-Za-z0-9_-]{11}")

STEPS = """1. Open https://studio.youtube.com and choose Create > Upload videos.
2. Drop in {video}.
3. Paste title.txt and description.txt. Under "Show more", paste tags.txt.
4. Answer the audience and altered-content questions truthfully.
5. Set the visibility to Public, publish, and copy the video link.
"""


def check(title: str, description: str, tags: list[str]) -> None:
    """YouTube's own limits, checked before you are in the middle of an upload."""
    if not title.strip() or len(title) > 100:
        raise ValueError("YouTube titles need 1 to 100 characters")
    if len(description.encode("utf-8")) > 5000:
        raise ValueError("YouTube descriptions can be at most 5000 bytes")
    if any(char in title + description for char in "<>"):
        raise ValueError("YouTube does not allow < or > in titles and descriptions")
    # a tag with a space counts two extra characters (YouTube adds quotes); commas between tags count too
    if sum(len(tag) + (2 if " " in tag else 0) for tag in tags) + max(0, len(tags) - 1) > 500:
        raise ValueError("YouTube tags can be at most 500 characters in total")
    if any("," in tag for tag in tags):
        raise ValueError("a YouTube tag cannot contain a comma")


def build(cfg: dict, project: str, item_id, video: Path, title: str, description: str,
          tags: list[str]) -> Path:
    """Create (or refresh) the kit and return its folder."""
    check(title, description, tags)
    video = Path(video)
    if not video.is_file():
        raise FileNotFoundError(f"video not found: {video}")
    folder = resolve(cfg, cfg["paths"]["outbox"]) / f"{safe_id(project)}-{safe_id(str(item_id))}"
    folder.mkdir(parents=True, exist_ok=True)
    name = "video" + video.suffix.lower()
    shutil.copyfile(video, folder / name)
    for file, text in {"title.txt": title, "description.txt": description, "tags.txt": ", ".join(tags),
                       "STEPS.txt": STEPS.format(video=name)}.items():
        (folder / file).write_text(text, encoding="utf-8")
    return folder


def video_id(url: str) -> str:
    parsed = urlparse(url.strip())
    host = (parsed.hostname or "").lower()
    parts = [part for part in parsed.path.split("/") if part]
    found = ""
    if parsed.scheme == "https" and host == "youtu.be" and parts:
        found = parts[0]
    elif parsed.scheme == "https" and host in ("youtube.com", "www.youtube.com", "m.youtube.com"):
        if parts[:1] == ["shorts"] and len(parts) > 1:
            found = parts[1]
        elif parts == ["watch"]:
            found = parse_qs(parsed.query).get("v", [""])[0]
    if not _VIDEO_ID.fullmatch(found):
        raise ValueError("that is not a YouTube video link")
    return found


def record(db: DB, project: str, item_id, channel: str, url: str, posted_at: float | None = None) -> int:
    """After the manual upload: save the link, so limits and reports count the post."""
    return db.add_post(project, item_id, channel, "youtube", video_id(url), url.strip(), posted_at)
