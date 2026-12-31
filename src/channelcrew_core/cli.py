"""The `channelcrew` command."""

from __future__ import annotations

import argparse
import getpass
import sqlite3
import sys
from pathlib import Path

from . import __version__, instagram, publish, support, youtube_kit
from .config import home, load_config, resolve
from .db import DB
from .safety import redact

PROJECT = "manual"      # posts made by hand with this command; other projects use their own name

CONFIG = """\
# ChannelCrew settings. Never put keys or passwords here: they go in .env

channels:
  main:
    youtube: {max_posts_per_day: 4}
    instagram: {max_posts_per_day: 4}
    # posting_window_utc: [16, 4]     # only post between 16:00 and 04:00 UTC

limits:
  min_minutes_between_posts: 150
"""
ENV = """\
# Private: never share this file or put it on GitHub.
# Instagram: developers.facebook.com > your app > App settings > Basic
META_APP_ID=
META_APP_SECRET=
# Only for AI drafts in channelcrew-lessons: aistudio.google.com/api-keys
GEMINI_API_KEY=
"""


def _ask(question: str) -> bool:
    return input(f"{question} [y/N] ").strip().lower() in ("y", "yes")


def _text(value: str | None, file: str | None) -> str:
    return Path(file).read_text(encoding="utf-8-sig").strip() if file else value or ""


def _need_channel(cfg: dict, name: str) -> None:
    if name not in cfg["channels"]:
        known = ", ".join(cfg["channels"]) or "none yet: run `channelcrew init`"
        raise ValueError(f"channel '{name}' is not in config.yaml (channels: {known})")


def _init(args, cfg, db) -> None:
    root = Path(cfg["_root"])
    for name, text in {"config.yaml": CONFIG, ".env": ENV}.items():
        if (root / name).exists():
            print(f"kept     {root / name}")
        elif name == ".env":
            # owner-only before anything is written to it
            (root / name).touch(mode=0o600)
            (root / name).write_text(text, encoding="utf-8")
            print(f"created  {root / name}")
        else:
            (root / name).write_text(text, encoding="utf-8")
            print(f"created  {root / name}")


def _connect(args, cfg, db) -> None:
    token = getpass.getpass("Paste the access token from Meta (it stays hidden): ").strip()
    if not token:
        raise ValueError("no token was pasted")
    name = instagram.connect(cfg, args.account, token, args.username)
    print(f"Connected @{name} as '{args.account}'.")


def _kit(args, cfg, db) -> None:
    tags = [tag.strip() for tag in args.tags.split(",") if tag.strip()]
    folder = youtube_kit.build(cfg, PROJECT, args.id, Path(args.video), args.title,
                               _text(args.description, args.description_file), tags)
    print(f"Upload kit ready: {folder}\nFollow STEPS.txt, then run:\n"
          f"  channelcrew posted {args.id} VIDEO_LINK --channel {args.channel}")


def _posted(args, cfg, db) -> None:
    _need_channel(cfg, args.channel)
    try:
        youtube_kit.record(db, PROJECT, args.id, args.channel, args.url)
    except sqlite3.IntegrityError:
        raise ValueError(f"'{args.id}' is already saved as posted on YouTube") from None
    print("Saved. It counts towards today's YouTube limit.")


def _reel(args, cfg, db) -> None:
    _need_channel(cfg, args.channel)
    caption = _text(args.caption, args.caption_file)
    instagram.check_caption(caption)
    if not Path(args.video).is_file():
        raise ValueError(f"video not found: {args.video}")
    print(f"Video:    {args.video}\nChannel:  {args.channel}\nAI label: {'yes' if args.ai else 'no'}\n"
          f"Caption:\n{caption}\n")
    if not args.yes and not _ask("Post this publicly on Instagram now?"):
        print("Nothing was posted.")
        return
    print("Posting. This can take a few minutes...")
    _, link = publish.post_reel(db, cfg, PROJECT, args.id, args.channel, Path(args.video), caption, args.ai)
    print(f"Posted: {link or 'live, but Instagram did not return the link'}")


def _reel_clear(args, cfg, db) -> None:
    if _ask(f"Have you checked Instagram, and '{args.id}' is NOT there?"):
        publish.clear_unfinished(db, PROJECT, args.id, args.channel)
        print("Cleared. You can post it again.")
    else:
        print("Nothing was changed.")


def _support_off(args, cfg, db) -> None:
    support.snooze(db)
    print(f"The support message is off for {support.SNOOZE_DAYS} days.")


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="channelcrew", description=f"Your files: {home()}")
    parser.add_argument("--version", action="version", version=__version__)
    sub = parser.add_subparsers(required=True, metavar="command")

    def command(name, func, text):
        item = sub.add_parser(name, help=text, description=text)
        item.set_defaults(func=func)
        return item

    def text_option(item, name):
        group = item.add_mutually_exclusive_group()
        group.add_argument(f"--{name}", default="")
        group.add_argument(f"--{name}-file", help="read it from a text file")

    command("init", _init, "create your settings files")

    item = command("instagram-connect", _connect, "connect an Instagram account through your own Meta app")
    item.add_argument("account", nargs="?", default="main", help="channel or account name in config.yaml")
    item.add_argument("--username", default="", help="needed if your Meta login has several accounts")

    item = command("kit", _kit, "make a YouTube upload kit")
    item.add_argument("id", help="your own short name for this video")
    item.add_argument("video")
    item.add_argument("--title", required=True)
    text_option(item, "description")
    item.add_argument("--tags", default="", help="separated by commas")
    item.add_argument("--channel", default="main")

    item = command("posted", _posted, "save the link after you upload to YouTube")
    item.add_argument("id")
    item.add_argument("url")
    item.add_argument("--channel", default="main")

    item = command("reel", _reel, "post a Reel to Instagram (asks first)")
    item.add_argument("id", help="your own short name for this video")
    item.add_argument("video")
    text_option(item, "caption")
    item.add_argument("--channel", default="main")
    item.add_argument("--ai", action="store_true", help="add Instagram's AI-generated label")
    item.add_argument("--yes", action="store_true", help="do not ask before posting")

    item = command("reel-clear", _reel_clear, "allow a new try after an interrupted Reel")
    item.add_argument("id")
    item.add_argument("--channel", default="main")

    command("support-off", _support_off, "hide the support message for 30 days")
    return parser


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(errors="replace")        # older Windows terminals cannot show emoji
    args = _parser().parse_args(argv)
    try:
        cfg = load_config()
        with DB(resolve(cfg, cfg["paths"]["db"])) as db:
            args.func(args, cfg, db)
            if args.func in (_posted, _reel):
                line = support.message(db)
                if line:
                    print(f"\n{line}")
        return 0
    except (KeyboardInterrupt, EOFError):
        print("\nStopped.", file=sys.stderr)
        return 130
    except (RuntimeError, ValueError, OSError) as exc:
        print(f"Error: {redact(str(exc))}", file=sys.stderr)
        return 1
