"""Settings from config.yaml, keys from .env. Keys never belong in config.yaml."""

from __future__ import annotations

import copy
import os
from pathlib import Path

import yaml

DEFAULTS: dict = {
    "paths": {"db": "data/channelcrew.db", "reports": "reports", "logs": "logs", "outbox": "outbox"},
    "limits": {"max_posts_per_day": 4, "min_minutes_between_posts": 150},
    "channels": {},
}


def home() -> Path:
    """The user's ChannelCrew folder, shared by every project."""
    return Path(os.environ.get("CHANNELCREW_HOME") or "~/channelcrew").expanduser().resolve()


def merge(base: dict, override: dict | None) -> dict:
    out = copy.deepcopy(base)
    for key, value in (override or {}).items():
        both = isinstance(value, dict) and isinstance(out.get(key), dict)
        out[key] = merge(out[key], value) if both else copy.deepcopy(value)
    return out


def load_dotenv(path: Path) -> None:
    """Read KEY=value lines. Variables that are already set win."""
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


def load_config(root: Path | None = None, defaults: dict | None = None) -> dict:
    """Core defaults, then the calling project's `defaults`, then the user's config.yaml."""
    root = Path(root).resolve() if root else home()
    load_dotenv(root / ".env")
    path = root / "config.yaml"
    user = yaml.safe_load(path.read_text(encoding="utf-8")) if path.exists() else {}
    if user is not None and not isinstance(user, dict):
        raise ValueError(f"{path} must contain 'name: value' settings")
    cfg = merge(merge(DEFAULTS, defaults), user)
    cfg["_root"] = str(root)
    for key, rel in cfg["paths"].items():
        target = resolve(cfg, rel)
        (target.parent if key == "db" else target).mkdir(parents=True, exist_ok=True)
    return cfg


def resolve(cfg: dict, rel: str) -> Path:
    path = Path(rel).expanduser()
    return path if path.is_absolute() else Path(cfg["_root"]) / path


def secret(name: str, required: bool = True) -> str:
    value = os.environ.get(name, "")
    if required and not value:
        raise RuntimeError(f"Missing {name} in .env")
    return value
