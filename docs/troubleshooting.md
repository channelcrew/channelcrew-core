# Troubleshooting

| Message or problem | What to do |
|---|---|
| `channelcrew: command not found` | Switch the environment on, or use the full path. See [setup](setup.md) |
| `channel 'main' is not in config.yaml` | Run `channelcrew init`, or add the channel to your own `config.yaml` |
| `daily limit reached` or `too soon after the last post` | Wait, or change the limits in `config.yaml` |
| `outside the posting window` | Wait, or change `posting_window_utc` |
| `another run is already using 'publish'` | Another ChannelCrew program is posting. Try again when it finishes |
| `already posted` | That short name was used before. Pick a new one for a different video |
| `an earlier try was interrupted` | Look at your Instagram profile. Only if the Reel is **not** there, run `channelcrew reel-clear NAME` |
| `use at most 5 hashtags on Instagram` | Remove some hashtags |
| No desktop alerts | On Linux install `libnotify-bin`. Check that your system allows notifications |

Instagram sign-in problems are in the [Instagram guide](keys/instagram.md#if-something-goes-wrong).

Still stuck? Open an issue with the command and the message. **Never include your `.env`, a token, or a
screenshot that shows one.**
