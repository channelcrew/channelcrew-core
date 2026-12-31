# Keys: which ones you need, for every project

Most of ChannelCrew works **without any key**. Get one only when you want what it is for.

| You want to | Project | You need | Guide |
|---|---|---|---|
| Prepare YouTube uploads | all | Nothing: you upload the kit in YouTube Studio | [Daily use](../daily-use.md) |
| Post Reels to Instagram | core, clips, lessons | Your own free Meta app | [Connect Instagram](instagram.md) |
| Read the numbers of your Reels | insights | The same Meta app | [Connect Instagram](instagram.md) |
| Get AI drafts of lessons | lessons | A Google Gemini key | [Get a Gemini key](https://github.com/channelcrew/channelcrew-lessons/blob/main/docs/keys/gemini.md) |
| Find campaigns | campaigns | Nothing | |
| Make clips with captions | clips | Nothing | |
| Read your YouTube numbers | insights | Nothing: you export a file from YouTube Studio | [Daily use](https://github.com/channelcrew/channelcrew-insights/blob/main/docs/daily-use.md) |

No project uses a YouTube, Twitch, OpenAI or Claude key.

## Keep them safe

- Run `channelcrew init`. Keys belong in the `.env` file it makes in your `channelcrew` folder, and nowhere else.
- Never put a key in `config.yaml`, a screenshot, a chat, an issue or on GitHub.
- Nobody from ChannelCrew will ever ask for your keys or your password.
- **If a key leaks,** replace it at once on the page where you made it. Deleting the message or commit is not enough.
