# channelcrew-core

The shared foundation of the ChannelCrew projects. It does not make videos: it prepares YouTube uploads
and posts Reels you already have.

**Status: early development, not released.**

| Works today (covered by tests) | Planned |
|---|---|
| Settings from `config.yaml`, keys from `.env` | YouTube upload through the official API |
| Local SQLite database | |
| Safety helpers (allowed hosts, safe file names, hidden secrets) | Setup guides for the other keys |
| Daily limits, spacing and posting windows per account | Opt-in YouTube Studio upload |
| Locks, so two runs never post at once | |
| Desktop notifications (best effort) | |
| Support message (can be switched off for 30 days) | |
| YouTube upload kit: one folder with the video, title, description and tags, for you to upload by hand | |
| Instagram Reels through the official Graph API (tested with simulated replies only, not yet with a real account) | |

Your files live in one folder, `~/channelcrew` by default. Set `CHANNELCREW_HOME` to move it.

## Commands

| Command | What it does |
|---|---|
| `channelcrew init` | Creates `config.yaml` and `.env` in your folder; never overwrites them |
| `channelcrew kit ID VIDEO --title "..."` | Makes a YouTube upload kit |
| `channelcrew posted ID LINK` | Saves the link after you upload to YouTube |
| `channelcrew instagram-connect` | Connects Instagram through your own Meta app |
| `channelcrew reel ID VIDEO --caption "..."` | Posts a Reel; shows it and asks first |
| `channelcrew reel-clear ID` | Allows a new try after an interrupted Reel |
| `channelcrew support-off` | Hides the support message for 30 days |

`ID` is your own short name for the video. Add `--help` to any command for its options.

Guide: [connect Instagram](docs/keys/instagram.md).

Built on the shared core; add the other projects any time.

## Development

    python -m venv .venv
    .venv/bin/pip install -e ".[dev]"      # Windows: .venv\Scripts\pip
    .venv/bin/python -m pytest

Licence: MIT.
