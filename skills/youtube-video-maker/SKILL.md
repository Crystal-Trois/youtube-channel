---
name: youtube-video-maker
description: Make short demo videos for a project - recording of a web interface or slideshow of photos and screenshots, with a synthetic voice-over, burned-in subtitles and an optional end card - as MP4 files on disk, without publishing anything. Use when the user wants to "make a demo video", "record my interface with a voice-over", "make a slideshow video from my photos", "add subtitles and a voice to a video", or in French "fais une vidéo de démo", "enregistre mon interface avec une voix off", "fais un diaporama vidéo", "ajoute une voix off et des sous-titres". To upload the result to YouTube, use the youtube-studio-publisher skill.
---

# YouTube video maker / Fabrication de vidéos

Produces MP4 files in a folder of the user's choice. **Publishes and uploads nothing.** Scripts are in the `scripts/` folder next to this file, examples in `examples/`.

Write everything the user reads in their language. In French: capital letter only on the first word of titles and on proper nouns, plain hyphen "-" (no long dash), no emoji.

## Requirements

- Python 3 with `playwright` (`pip install playwright` then `playwright install chromium`).
- `ffmpeg` and `ffprobe` in the PATH.
- A voice service of the user's choice: `scripts/tts.py` has an empty `synth(text, outfile)` function that the user (or you, with them) fills in once. Keys are read from environment variables, never written in a file or a repository.

## Rules

- Never record real accounts or real data. Run the interface on a local or test server with demo data, and check frames for personal information before handing files over.
- Nothing leaves the machine except the text sent to the user's own voice service.
- Do not invent figures, results or promises in the voice-over.

## Workflow

1. **Frame it** (ask before producing). For each video: topic, target length (30 s to 2 min), format. 16:9 for a demonstration watched on a computer or TV (and compatible with end screens); vertical 9:16 under 3 minutes only if the user wants a Short for phones. Source: (a) an existing video file, (b) a web interface to record, (c) a slideshow of photos and screenshots. Get the list approved.
2. **Write the voice-over first**, in a `voice-over.md` (format in `examples/voice-over.example.md`): one section per video, one short numbered sentence per line. Each sentence describes what is on screen at that moment: the voice follows the screen. The user reviews it before you go on.
3. **Generate the voice**: `python scripts/make_voice.py voice-over.md OUT_DIR`. It makes one WAV per sentence (mono, 16-bit, 24000 Hz) and a `dur.json` with each duration. Everything else is timed from it.
4. **Make the picture**:
   - Interface: write a `scenario.json` (format in `examples/scenario.example.json`, one step per sentence), then `python scripts/record_demo.py scenario.json OUT_DIR/dur.json KEY demo_silent.mp4`. A visible fake cursor and a subtitle bar are added; each step waits for its sentence's duration plus 0.8 s.
   - Slideshow: write a `slides.json` (format in `examples/slides.example.json`, one slide per sentence, the last one can be an end card with the site and source repository), then `python scripts/record_slideshow.py slides.json OUT_DIR/dur.json KEY slideshow_silent.mp4`.
   - Existing file: re-encode only if needed.
   Both scripts also write `<video>_STARTS.json`, the start time of every sentence.
5. **Assemble**: `python scripts/mux.py demo_silent.mp4 KEY demo_silent_STARTS.json final.mp4 OUT_DIR`. Each sentence's audio is placed at its start time.
6. **Check before handing over**: extract 4 to 6 frames per video (`ffmpeg -i final.mp4 -vf fps=1/10 f_%02d.png`) and look at them: cut-off text, subtitle overflow, missing cursor, personal data. Check duration, resolution and audio track. Give a recap: file, proposed title, proposed description (3 to 5 lines + site link), proposed playlist.

## Good to know

- A sentence and its step or slide must match one to one: the scripts stop if the counts differ.
- The first sentence starts about a second after the page loads; this is on purpose.
- A Short is vertical (under 3 minutes) and shown in a phone feed. For demonstrations aimed at professionals, 16:9 is usually better.
- Keep the scripts of a project in its own folder so a video can be redone by changing only the text.
