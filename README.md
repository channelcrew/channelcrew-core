# channelcrew-core

The shared foundation of the ChannelCrew projects. It does not make videos: it prepares YouTube uploads
and posts Reels you already have.

**Read [WARNINGS.md](WARNINGS.md) first.** Status: early version. It works, but expect rough edges.

Start here: [set it up](docs/setup.md), then [daily use](docs/daily-use.md).

| Works today (covered by tests) | Planned |
|---|---|
| Settings from `config.yaml`, keys from `.env` | YouTube upload through the official API |
| Local SQLite database | |
| Safety helpers (allowed hosts, safe file names, hidden secrets) | |
| Daily limits, spacing and posting windows per account | |
| Locks, so two runs never post at once | |
| Desktop notifications (best effort) | |
| Support message (can be switched off for 30 days) | |
| YouTube upload kit: one folder with the video, title, description and tags, for you to upload by hand | |
| Instagram Reels through the official Graph API (tested with a real account) | |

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

## Guides

[Set up](docs/setup.md) | [Which keys you need](docs/keys/README.md) | [Connect Instagram](docs/keys/instagram.md) | [Daily use](docs/daily-use.md) |
[Settings](docs/config.md) | [Troubleshooting](docs/troubleshooting.md) | [Questions](FAQ.md) |
[Limitations](LIMITATIONS.md) | [Security](SECURITY.md) | [Contributing](CONTRIBUTING.md)

## The ChannelCrew family

| Project | Status |
|---|---|
| channelcrew-core (this one) | Works today |
| [channelcrew-campaigns](https://github.com/channelcrew/channelcrew-campaigns): find and track clipping campaigns | Works today |
| [channelcrew-clips](https://github.com/channelcrew/channelcrew-clips): gaming clips from videos you have permission to use | Works today |
| [channelcrew-lessons](https://github.com/channelcrew/channelcrew-lessons): coding lesson videos whose code is really run | Works today |
| [channelcrew-insights](https://github.com/channelcrew/channelcrew-insights): learn from your own channel's numbers | Works today |

Built on the shared core; add the other projects any time.

Licence: MIT.
