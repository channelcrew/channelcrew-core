# Daily use

## YouTube: upload kit

1. Make the kit:

       channelcrew kit my-video video.mp4 --title "My title" --description-file text.txt --tags "one, two"

2. Open the folder it shows and follow `STEPS.txt`. It takes about a minute.
3. Save the link, so the post is counted:

       channelcrew posted my-video https://youtu.be/VIDEO_ID

Why by hand? YouTube locks videos uploaded through an unaudited API project to private.

## Instagram: Reel

Connect once with [this guide](keys/instagram.md). Then:

    channelcrew reel my-video video.mp4 --caption "My caption #example"

You see the details and answer `y` before anything is posted. Use `--ai` for Instagram's AI label.
Use `--yes` only in your own scripts: it posts without asking.

`my-video` is your own short name. The same name is never posted twice to the same channel.

## Support message

After a milestone you may see one line with tip links, at most once a week. To hide it for 30 days:

    channelcrew support-off
