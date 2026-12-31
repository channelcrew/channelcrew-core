# Settings

Your files are in `~/channelcrew` (Windows: `C:\Users\YOU\channelcrew`). To move them, set the environment
variable `CHANNELCREW_HOME` to another folder. `channelcrew init` creates the first two files.

| File or folder | What is in it |
|---|---|
| `config.yaml` | Your settings. No keys or passwords |
| `.env` | Your keys. Private |
| `tokens/` | Your Instagram sign-in. Private |
| `data/channelcrew.db` | Your posts and history |
| `outbox/` | YouTube upload kits |
| `logs/`, `reports/` | Used by the projects while they run |

## config.yaml

| Setting | Default | Meaning |
|---|---|---|
| `channels.NAME` | none | One entry per channel. The commands use `main` unless you add `--channel NAME` |
| `channels.NAME.PLATFORM.max_posts_per_day` | 4 | Daily limit on `youtube` or `instagram` |
| `channels.NAME.PLATFORM.account` | the channel's name | Lets two channels share one account, and so its limits |
| `channels.NAME.posting_window_utc` | always | `[16, 4]` = only between 16:00 and 04:00 UTC. Can also be set under a platform |
| `limits.max_posts_per_day` | 4 | Daily limit for channels without their own |
| `limits.min_minutes_between_posts` | 150 | Shortest gap between two posts on one account |

Example: two channels that post to the same Instagram account.

```yaml
channels:
  main:
    posting_window_utc: [16, 4]
    instagram: {max_posts_per_day: 3}
  second:
    instagram: {account: main}
```

The limits stop Reels. For YouTube you upload by hand, so they are only counted, not enforced.
ChannelCrew counts only the posts it knows about, not those you make in the Instagram app.
