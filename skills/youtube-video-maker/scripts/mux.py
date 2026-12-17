"""Place each sentence's audio at its start time and merge it with the video.
Place l'audio de chaque phrase à son instant de début et le fusionne avec la vidéo.

Usage:
    python mux.py VIDEO.mp4 KEY STARTS.json OUT.mp4 [WAV_DIR]

- VIDEO.mp4   : silent video from record_demo.py / record_slideshow.py
- KEY         : prefix of the audio files: KEY_00.wav, KEY_01.wav ... (made by make_voice.py)
- STARTS.json : start time (seconds) of each sentence, one per audio file
- WAV_DIR     : folder holding the audio files (default: current folder)
Audio files must be mono, 16-bit, 24000 Hz (make_voice.py guarantees it).
"""
import json
import subprocess
import sys
import wave
from pathlib import Path

RATE = 24000


def mux(video, key, starts_file, out, wav_dir="."):
    starts = json.loads(Path(starts_file).read_text(encoding="utf-8"))
    dur = float(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "csv=p=0", str(video)]).decode())
    buf = bytearray(int((dur + 1) * RATE) * 2)
    for i, start in enumerate(starts):
        with wave.open(str(Path(wav_dir) / f"{key}_{i:02d}.wav")) as w:
            frames = w.readframes(w.getnframes())
        offset = int(start * RATE) * 2
        buf[offset:offset + len(frames)] = frames[:max(0, len(buf) - offset)]
    track = Path(out).with_suffix(".track.wav")
    with wave.open(str(track), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(bytes(buf))
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error", "-i", str(video), "-i", str(track),
        "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest", str(out)], check=True)
    track.unlink(missing_ok=True)
    print(out)


if __name__ == "__main__":
    if len(sys.argv) not in (5, 6):
        raise SystemExit(__doc__)
    mux(*sys.argv[1:6])
