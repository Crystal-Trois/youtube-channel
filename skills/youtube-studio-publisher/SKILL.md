---
name: youtube-studio-publisher
description: Put videos on a YouTube channel by driving YouTube Studio through the user's own signed-in Chrome (Playwright): inventory of existing videos and playlists, upload as draft or private, title, description, audience, playlist, then end screens, pinned comment and links from the user's websites. Never makes anything public without explicit written approval. Use when the user wants to "upload my videos to YouTube", "create playlists", "fill in YouTube Studio", "add an end screen", "pin a comment", or in French "mets mes vidéos sur YouTube", "crée les playlists", "remplis YouTube Studio", "ajoute un écran de fin", "épingle un commentaire".
---

# YouTube Studio publisher / Publication dans YouTube Studio

Drives YouTube Studio like a person would, in a Chrome the user signs in to themselves. Scripts are in the `scripts/` folder next to this file. To make the videos first, use the youtube-video-maker skill.

Write everything the user reads in their language. In French: capital letter only on the first word of titles and on proper nouns, plain hyphen "-", no emoji.

## Rules that never bend

- **Nothing becomes public (or unlisted) without the user's written approval in the chat**, for the exact list you showed (titles, descriptions, playlists, visibility). Everything is uploaded as a draft or private. Creating or deleting a playlist, deleting a video, switching channel: same rule.
- **Never type a password, a verification code or any credential.** If Google asks to sign in again, stop and ask the user to do it in the window.
- Only one conversation at a time drives this Chrome: two scripts working in the same profile mix up drafts.
- If an unexpected screen appears (copyright notice, verification, upload limit), stop, take a screenshot, explain, do not work around it.

## Setup

1. The user runs `scripts/launch_chrome.ps1` (or starts Chrome with `--remote-debugging-port=9222 --user-data-dir=<a dedicated profile folder>`) and signs in to their channel in that window. The session stays in the profile.
2. Scripts connect with Playwright: `chromium.connect_over_cdp("http://127.0.0.1:9222")` and open a new tab. They never close the user's Chrome.
3. Get the channel ID (starts with `UC`) from the Studio URL. Studio can be in English or French: the scripts handle both.

## Workflow

1. **Inventory, read-only.** In Studio, Content tab: published videos, drafts, Shorts, playlists. Compare with the files to publish. Delete and change nothing. Show a table: file, already online?, draft?, playlist.
2. **Metadata, approved before any upload.** Per video: title (100 characters at most), description (3 to 5 lines in the video's language + link to the site, no promises) in a UTF-8 `.txt` file, playlist (one per project; check whether it exists; otherwise propose its title and description), target visibility. Wait for the user's "ok".
3. **Upload one video at a time**: `python scripts/upload_studio.py VIDEO.mp4 "Title" description.txt UCxxxx "Playlist title"`. It fills title, description, audience ("not made for kids") and playlist, takes a screenshot, and leaves the video as a draft. Exit code 2 means the daily upload limit is reached: stop, tell the user, resume the next day, do not insist (a duplicate upload counts against the limit too). After each upload, check in the Content tab that title, duration and playlist are right; a video still named after its file must be redone via "Edit draft".
4. **Finishing touches**, once YouTube has processed the videos:
   - End screen (last seconds of a 16:9 video): `studio.youtube.com/video/<ID>/editor`, "End screen" tab, apply a template, set the "Video" element to a specific video (the next one in the series), save, then read it back. This is the most fragile step: it depends on window size, so take a screenshot before every click by coordinates.
   - Pinned comment listing the other videos of the series and the site, only on videos the user made public.
   - Check each playlist's order and that no video is in it twice.
5. **Links from the user's websites** (after approval, and once the playlists are public): add the playlist link in the footer or video section of the relevant sites. Only the files concerned, show the diff, publish through the repository's usual procedure.

## Good to know

- Write scripts to files, not on the command line (accents and quotes on Windows), with generous waits: Studio is slow. On error, take a screenshot before retrying; never retry blindly.
- Short or normal video: a Short (vertical, under 3 minutes) lives in the phone feed; 16:9 videos fit demonstrations, playlists and end screens.
- Deleting a draft removes nothing from a playlist that holds another video: identify the video ID before deleting anything, and only delete with approval.
