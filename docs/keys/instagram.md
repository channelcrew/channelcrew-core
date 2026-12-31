# Connect Instagram

This lets ChannelCrew post Reels to **your own** account through Instagram's official API, using your own
free Meta app. It never uses a browser or your Instagram password.

Checked against Meta's documentation on 31 December 2026. Meta renames its menus often: if a name differs,
look for the closest match. Steps 2 to 5 were tested with a real account and an existing
Meta app; step 1 has not been tried with a new app yet.

## Before you start

- A **professional** Instagram account (Creator or Business). Change it in the Instagram app's settings.
- A **Facebook Page connected** to that Instagram account, which you can manage.
- If Meta asks for Page Publishing Authorization, complete it. Posting fails until you do.

## 1. Create your Meta app

Already have an app that can post to Instagram? Go to step 2.

1. Open https://developers.facebook.com/apps/creation/ and register as a developer if asked.
2. Enter an app name and a contact email.
3. Choose the use case for **managing messaging and content on Instagram**.
4. Finish the steps and open the app dashboard.
5. In that use case, choose **Customize**, then the API setup with **Facebook login** (it may be called
   "Unified login"). Do not choose the setup with *Instagram* login: ChannelCrew does not support it.

You do **not** need App Review while the app only posts to accounts you own or manage.

## 2. Save the app ID and secret

1. Run `channelcrew init`. It shows where your `.env` file is and never overwrites it.
2. In the app dashboard, open **App settings > Basic**.
3. Copy the **App ID** and **App secret** into `.env`:

       META_APP_ID=YOUR_APP_ID
       META_APP_SECRET=YOUR_APP_SECRET

Never share this file or show it in a screenshot. If the app secret leaks, reset it on the same page.

## 3. Get an access token

1. Open https://developers.facebook.com/tools/explorer/
2. Choose your app, and choose to get a **User** token.
3. Add these permissions:
   - `instagram_basic`
   - `instagram_content_publish`
   - `pages_show_list`
   - `pages_read_engagement`
   - `ads_management` and `ads_read`, only if your access to the Page comes through a Meta business account
4. Generate the token. Approve the Page **and** the Instagram account you want to post to.
5. Copy the token. It works for a short time only, so do step 4 now. Never paste it into a chat, an issue or an AI assistant.

To check a token first, use Meta's own page: https://developers.facebook.com/tools/debug/accesstoken/

## 4. Connect

    channelcrew instagram-connect

Paste the token and press Enter. Nothing appears while you paste: that is on purpose. You should see
`Connected @your_channel`. If you have several accounts, add `--username your_channel`.

ChannelCrew swaps the token for one that lasts about 60 days and renews it when you post in its last
10 days. If you don't post for a long time, repeat steps 3 and 4.

## 5. Post one Reel

    channelcrew reel my-first-test video.mp4 --caption "My first test"

Add `--ai` if the video needs Instagram's AI label. You see the details and must answer `y` before anything
is posted. **The Reel is public.** You can delete it in the Instagram app.

## If something goes wrong

| Message | What to do |
|---|---|
| `no professional Instagram account is linked to your Facebook Pages` | Check "Before you start", then make a new token and approve both the Page and the Instagram account |
| `choose which Instagram account to use` | Add `--username` with one of the names shown |
| `Missing META_APP_ID in .env` | Repeat step 2 |
| `the Instagram sign-in ... has expired` | Repeat steps 3 and 4 |
| `It may still be live: check Instagram first` | Look at your profile. Only if the Reel is **not** there: `channelcrew reel-clear my-first-test` |
