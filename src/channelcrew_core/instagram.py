"""Instagram Reels through the official Graph API, with the user's own Meta app. Never a browser.

Needs a professional Instagram account linked to a Facebook Page, and META_APP_ID and META_APP_SECRET in
.env. Tokens are kept in tokens/instagram_<account>.json, readable only by the user.
"""

from __future__ import annotations

import json
import re
import time
from pathlib import Path

import requests

from .config import resolve, secret
from .safety import redact, safe_id, write_private

VERSION = "v25.0"
GRAPH = f"https://graph.facebook.com/{VERSION}"
UPLOAD = f"https://rupload.facebook.com/ig-api-upload/{VERSION}"
DAY = 86400


class InstagramError(RuntimeError):
    def __init__(self, message: str, status: int = 0):
        super().__init__(message)
        self.status = status            # 0 = no usable answer from Instagram


class Uncertain(InstagramError):
    """The Reel may or may not be live. Check Instagram before posting it again."""


def _call(method: str, url: str, what: str, **kwargs) -> dict:
    kwargs.setdefault("timeout", 60)
    try:
        reply = requests.request(method, url, **kwargs)
    except requests.RequestException as exc:
        # requests puts the full address, token included, in its messages: redact and drop the original
        raise InstagramError(f"Instagram {what} failed: {redact(str(exc))[:300]}") from None
    try:
        body = reply.json()
    except ValueError:
        body = None
    if not isinstance(body, dict):
        raise InstagramError(f"Instagram {what} failed: HTTP {reply.status_code}, unreadable answer",
                             reply.status_code if reply.status_code >= 400 else 0)
    if reply.status_code >= 400 or "error" in body:
        error = body.get("error", body)
        text = (error.get("error_user_msg") or error.get("message") or "") if isinstance(error, dict) else str(error)
        code = f" (code {error.get('code')}/{error.get('error_subcode')})" if isinstance(error, dict) else ""
        raise InstagramError(f"Instagram {what} failed: HTTP {reply.status_code}: {redact(text)[:300]}{code}",
                             reply.status_code)
    return body


def _path(cfg: dict, account: str) -> Path:
    return resolve(cfg, "tokens") / f"instagram_{safe_id(account)}.json"


def _long_token(token: str) -> tuple[str, float]:
    body = _call("GET", f"{GRAPH}/oauth/access_token", "token exchange", params={
        "grant_type": "fb_exchange_token", "client_id": secret("META_APP_ID"),
        "client_secret": secret("META_APP_SECRET"), "fb_exchange_token": token})
    return body["access_token"], time.time() + int(body.get("expires_in", 60 * DAY))


def _save(cfg: dict, account: str, token: str, user_id: str, expires_at: float) -> dict:
    saved = {"token": token, "ig_user_id": user_id, "expires_at": expires_at}
    write_private(_path(cfg, account), json.dumps(saved))
    return saved


def connect(cfg: dict, account: str, short_token: str, username: str = "") -> str:
    """Save a sign-in and return the Instagram username it belongs to."""
    token, expires_at = _long_token(short_token)
    pages = _call("GET", f"{GRAPH}/me/accounts", "account lookup", params={
        "fields": "instagram_business_account{id,username}", "limit": 100, "access_token": token})
    found = {page["instagram_business_account"]["username"]: page["instagram_business_account"]["id"]
             for page in pages.get("data", []) if page.get("instagram_business_account")}
    if not found:
        raise InstagramError("no professional Instagram account is linked to your Facebook Pages")
    wanted = username.lstrip("@").lower()
    match = [name for name in found if name.lower() == wanted] if wanted else list(found)
    if len(match) != 1:
        raise InstagramError(f"choose which Instagram account to use: {', '.join(sorted(found))}")
    _save(cfg, account, token, found[match[0]], expires_at)
    return match[0]


def _load(cfg: dict, account: str) -> dict:
    path = _path(cfg, account)
    if not path.exists():
        raise InstagramError(f"Instagram is not connected for '{account}'")
    saved = json.loads(path.read_text(encoding="utf-8"))
    left = saved["expires_at"] - time.time()
    if left < 10 * DAY:
        try:
            saved = _save(cfg, account, *_refresh(saved))
        except (InstagramError, RuntimeError):
            if left <= 0:
                raise InstagramError(f"the Instagram sign-in for '{account}' has expired; connect it again") from None
    return saved


def _refresh(saved: dict) -> tuple[str, str, float]:
    token, expires_at = _long_token(saved["token"])
    return token, saved["ig_user_id"], expires_at


def check_caption(caption: str) -> None:
    if len(caption) > 2200:
        raise ValueError("Instagram captions can be at most 2200 characters")
    if len(re.findall(r"#\w+", caption)) > 5:
        raise ValueError("use at most 5 hashtags on Instagram")


def publish_reel(cfg: dict, account: str, video: Path, caption: str, ai_generated: bool = False,
                 poll_seconds: float = 10) -> tuple[str, str]:
    """Post a Reel. Returns (id, link); the link can be empty if Instagram did not give it in time.

    Raises Uncertain if the last step got no clear answer. Any other error means it was not posted.
    """
    check_caption(caption)
    video = Path(video)
    size = video.stat().st_size
    saved = _load(cfg, account)
    user, token = saved["ig_user_id"], saved["token"]
    data = {"media_type": "REELS", "upload_type": "resumable", "caption": caption,
            "share_to_feed": "true", "access_token": token}
    if ai_generated:
        data["is_ai_generated"] = "true"        # never posted without the label if this is refused
    container = _call("POST", f"{GRAPH}/{user}/media", "preparation", data=data)["id"]
    with open(video, "rb") as fh:
        _call("POST", f"{UPLOAD}/{container}", "video upload", data=fh, timeout=600, headers={
            "Authorization": f"OAuth {token}", "offset": "0", "file_size": str(size)})
    for _ in range(60):
        state = _call("GET", f"{GRAPH}/{container}", "processing check",
                      params={"fields": "status_code,status", "access_token": token})
        if state.get("status_code") == "FINISHED":
            break
        if state.get("status_code") in ("ERROR", "EXPIRED"):
            raise InstagramError(f"Instagram could not process the video: {redact(str(state.get('status')))[:300]}")
        time.sleep(poll_seconds)
    else:
        raise InstagramError("Instagram took too long to process the video")
    try:
        media = _call("POST", f"{GRAPH}/{user}/media_publish", "publishing",
                      data={"creation_id": container, "access_token": token}).get("id")
    except InstagramError as exc:
        if 400 <= exc.status < 500:
            raise
        raise Uncertain(f"{exc}. It may still be live: check Instagram first", exc.status) from None
    if not media:
        raise Uncertain("Instagram gave no post id. It may still be live: check Instagram first")
    try:
        link = _call("GET", f"{GRAPH}/{media}", "link lookup",
                     params={"fields": "permalink", "access_token": token}).get("permalink", "")
    except InstagramError:
        link = ""                               # it is live; a missing link must not look like a failure
    return media, link


def stats(cfg: dict, account: str, media_id: str) -> dict:
    body = _call("GET", f"{GRAPH}/{media_id}", "stats", params={
        "fields": "like_count,comments_count,view_count", "access_token": _load(cfg, account)["token"]})
    # None = Instagram did not say, which is not the same as zero
    return {"views": body.get("view_count"), "likes": body.get("like_count"), "comments": body.get("comments_count")}
