# Security

**Report a problem privately:** open the **Security** tab of this project on GitHub and choose
**Report a vulnerability**. Please don't open a public issue for it.

If you ever shared a token or app secret by accident, replace it with the service that gave it to you first.

## What is stored, and where

Everything stays in your `channelcrew` folder on your computer: keys in `.env`, the Instagram sign-in in
`tokens/`, and your posts in `data/channelcrew.db`. On Linux and macOS these are readable only by you. On
Windows they have the normal permissions of your user folder. They are not encrypted.

Keys and tokens are sent only to the service they belong to, and are hidden in error messages.

Only the newest version gets fixes.
