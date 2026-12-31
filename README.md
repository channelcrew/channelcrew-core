# channelcrew-core

The shared foundation of the ChannelCrew projects. It is a library: on its own it does not make or
post videos.

**Status: early development, not released.**

| Works today (covered by tests) | Planned |
|---|---|
| Settings from `config.yaml`, keys from `.env` | YouTube upload kit and official API upload |
| Local SQLite database | Instagram publishing (official Graph API) |
| Safety helpers (allowed hosts, safe file names, hidden secrets) | Setup guides for each key |
| Daily limits, spacing and posting windows per account | Opt-in YouTube Studio upload |
| Locks, so two runs never post at once | |
| Desktop notifications (best effort) | |
| Support message (can be switched off for 30 days) | |

Your files live in one folder, `~/channelcrew` by default. Set `CHANNELCREW_HOME` to move it.

Built on the shared core; add the other projects any time.

## Development

    python -m venv .venv
    .venv/bin/pip install -e ".[dev]"      # Windows: .venv\Scripts\pip
    .venv/bin/python -m pytest

Licence: MIT.
