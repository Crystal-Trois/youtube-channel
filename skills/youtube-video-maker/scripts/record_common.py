"""Shared helpers for record_demo.py and record_slideshow.py.
Fonctions communes à record_demo.py et record_slideshow.py.
"""
import json
import subprocess
import time
from pathlib import Path

# Fake cursor (yellow dot that shrinks on click) and caption bar, injected in every page.
# Faux curseur (rond jaune qui se réduit au clic) et bande de sous-titres, injectés dans chaque page.
INIT_JS = """
(() => {
  const add = () => {
    if (document.getElementById('__cur')) return;
    const c = document.createElement('div'); c.id = '__cur';
    c.style.cssText = 'position:fixed;left:-50px;top:-50px;width:22px;height:22px;border-radius:50%;' +
      'background:rgba(255,200,0,.85);border:2px solid #fff;z-index:2147483647;pointer-events:none;' +
      'transform:translate(-50%,-50%);transition:transform .12s';
    document.documentElement.appendChild(c);
    const k = document.createElement('div'); k.id = '__cap';
    k.style.cssText = 'position:fixed;left:0;right:0;bottom:0;padding:16px 40px;background:rgba(10,10,14,.92);' +
      'color:#fff;font:600 24px/1.3 Segoe UI,Arial,sans-serif;text-align:center;z-index:2147483646;' +
      'pointer-events:none;opacity:0;transition:opacity .4s';
    document.documentElement.appendChild(k);
    document.addEventListener('mousemove', e => { c.style.left = e.clientX + 'px'; c.style.top = e.clientY + 'px'; }, true);
    document.addEventListener('mousedown', () => { c.style.transform = 'translate(-50%,-50%) scale(.6)'; }, true);
    document.addEventListener('mouseup', () => { c.style.transform = 'translate(-50%,-50%) scale(1)'; }, true);
  };
  if (document.readyState !== 'loading') add(); else document.addEventListener('DOMContentLoaded', add);
})();
"""


def set_caption(page, text):
    page.evaluate(
        "t => { const k = document.getElementById('__cap'); if (!k) return;"
        " if (!t) { k.style.opacity = 0; return; } k.textContent = t; k.style.opacity = 1; }",
        text or "")


def load_durations(path, key):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if key not in data:
        raise SystemExit(f"key '{key}' not in {path}: {list(data)}")
    return data[key]


def to_mp4(webm, out_mp4):
    """Convert the Playwright .webm into a widely compatible H.264 MP4 (no audio)."""
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error", "-i", str(webm),
        "-c:v", "libx264", "-preset", "slow", "-crf", "20", "-pix_fmt", "yuv420p",
        "-an", "-movflags", "+faststart", str(out_mp4)], check=True)


class Clock:
    """Seconds elapsed since creation; used to note when each sentence starts."""

    def __init__(self):
        self.t0 = time.time()

    def now(self):
        return round(time.time() - self.t0, 2)


def hold(page, clock, started, duration, extra=0.8):
    """Wait so that the sentence lasts `duration` + `extra` seconds from `started`."""
    remaining = (started + duration + extra) - clock.now()
    if remaining > 0:
        page.wait_for_timeout(int(remaining * 1000))
