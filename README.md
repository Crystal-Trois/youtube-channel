[Français](README.fr.md)

# YouTube channel

A Claude Code plugin that makes short demo videos for your projects and puts them on your YouTube channel.

Two skills, usable one after the other or separately:

- **youtube-video-maker** makes the videos: it records a web interface or builds a slideshow from your photos and screenshots, adds a synthetic voice-over and subtitles, and gives you MP4 files. It publishes nothing.
- **youtube-studio-publisher** puts them online: it drives YouTube Studio through your own signed-in Chrome (inventory, upload as draft, title, description, playlist, end screen, pinned comment), then adds the playlist links to your websites. Nothing becomes public without your written approval.

Built by [Crystal Trois](https://crystal-trois.com), an AI transformation advisory firm working with investment funds, business leaders and executive committees.

Our other work:

- [Ideat-IA](https://ideat-ia.com): decision support from a panel of experts played by several AI models
- [Partie Adverse](https://partie-adverse.com): prepares an out-of-court settlement, with AI models confronting both sides of a dispute
- [Accessibility Sentinel](https://accessibility-sentinel.com): digital accessibility research and audits (RGAA and WCAG)
- [Tradeshow Video Player](https://video-player.crystal-trois.com): stand-alone video player for trade shows, museums and lobbies
- [Listen AI Pro](https://listen-ai-pro.com): meeting transcription with the AI of your choice

## Requirements

- Claude Code (desktop app or terminal).
- Python 3 with Playwright: `pip install playwright`, then `playwright install chromium`.
- `ffmpeg` and `ffprobe` in your PATH.
- A text-to-speech service of your choice. The plugin ships with none: you fill in one small function (see below).
- Google Chrome, and a YouTube channel you can manage.

## Install

```bash
claude plugin marketplace add Crystal-Trois/youtube-channel
```

```bash
claude plugin install youtube-channel@youtube-channel
```

Then open a new session and ask, for example:

> Make a 1-minute demo video of my web interface with a voice-over

> Upload my videos to my YouTube channel and put them in a playlist

## The voice

Open `skills/youtube-video-maker/scripts/tts.py` and write the body of `synth(text, outfile)` for the voice service you use (cloud API, local engine, command-line tool). Read any key from an environment variable. Never write a key in a file or in a repository. Claude can do it with you the first time.

## How it works

1. You approve the list of videos, then the voice-over text (one short sentence per line, describing what is on screen).
2. One audio file per sentence is generated and measured; the recording waits for each sentence, so picture and voice stay in sync.
3. The audio is placed on the video at each sentence's start time. Subtitles are drawn into the picture.
4. For the upload, you start a dedicated Chrome with the script `skills/youtube-studio-publisher/scripts/launch_chrome.ps1` and sign in to your channel yourself. Claude then drives that window.

## Good to know

- **Public content is yours to decide.** Uploads are drafts or private. The plugin never makes anything public, and never deletes anything, without your explicit written approval for the exact list shown.
- **Credentials.** Claude never types your password or verification code. You sign in yourself in the Chrome window.
- **Demo data only.** Record on a local or test server with fictitious data. Check the frames before publishing.
- YouTube limits the number of uploads per day. If the limit is reached, the script stops; resume the next day.
- Automating Studio depends on its page structure, which YouTube changes from time to time. The end screen editor is the most fragile step. If a button cannot be found, Claude takes a screenshot and tells you.
- You are responsible for the content you publish and for complying with YouTube's terms and your voice service's terms.

## Update

```bash
claude plugin marketplace update youtube-channel
```

```bash
claude plugin update youtube-channel@youtube-channel
```

## Privacy

The plugin contains no personal data, no keys and no list of services. Your files stay on your machine. The only text that leaves it is what you send to the voice service you configured, and what Chrome sends to YouTube.

## License

MIT
