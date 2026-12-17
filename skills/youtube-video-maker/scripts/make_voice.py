"""Turn a voice-over script into one audio file per sentence, and measure durations.
Transforme un texte de voix off en un fichier audio par phrase, et mesure les durées.

Usage:
    python make_voice.py VOIX-OFF.md OUT_DIR

Input format (voice-over file) / format du fichier d'entrée:

    ## Video 1 - Title
    1. First sentence, short, describing what is on screen.
    2. Second sentence.

    ## Video 2 - Title
    1. ...

Output in OUT_DIR / sortie dans OUT_DIR:
    <key>_00.wav, <key>_01.wav ...   mono, 16-bit, 24000 Hz
    dur.json                         {"<key>": [seconds, seconds, ...], ...}

<key> is the section title without its "Video N -" prefix and without anything after " (",
lowercased and reduced to letters, digits and hyphens: "## Video 1 - Interface tour" -> interface-tour.
The keys are printed when the script runs.
The audio comes from `synth` in tts.py (same folder), which you must fill in.
"""
import json
import re
import subprocess
import sys
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from tts import synth  # noqa: E402

RATE = 24000


def slug(title):
    title = title.split(" (")[0]
    title = re.sub(r"^\s*(video|vidéo)\s*\d+\s*[-:]\s*", "", title, flags=re.I)
    title = unicodedata.normalize("NFKD", title).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-") or "video"


def duration(path):
    out = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "csv=p=0", str(path)])
    return float(out.decode().strip())


def main(md_path, out_dir):
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    sections, cur = {}, None
    for line in Path(md_path).read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            cur = slug(line[3:])
            sections[cur] = []
            continue
        m = re.match(r"\s*\d+[.)]\s+(.*\S)", line)
        if m and cur:
            sections[cur].append(m.group(1))
    durations = {}
    for key, sentences in sections.items():
        durations[key] = []
        for i, text in enumerate(sentences):
            raw = out_dir / f"{key}_{i:02d}.raw"
            wav = out_dir / f"{key}_{i:02d}.wav"
            synth(text, str(raw))
            subprocess.run([
                "ffmpeg", "-y", "-loglevel", "error", "-i", str(raw),
                "-ac", "1", "-ar", str(RATE), "-sample_fmt", "s16", str(wav)],
                check=True)
            raw.unlink(missing_ok=True)
            durations[key].append(round(duration(wav), 3))
        print(key, len(sentences), "sentences,", round(sum(durations[key]), 1), "s")
    (out_dir / "dur.json").write_text(json.dumps(durations, indent=1), encoding="utf-8")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    main(*sys.argv[1:3])
