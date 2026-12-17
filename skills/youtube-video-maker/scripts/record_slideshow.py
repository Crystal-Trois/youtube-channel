"""Build a slideshow video (photos, screenshots, text) in sync with the voice-over.
Fabrique un diaporama vidéo (photos, captures, texte) calé sur la voix off.

Usage:
    python record_slideshow.py SLIDES.json DUR.json KEY OUT.mp4

- SLIDES.json : see ../examples/slides.example.json (one slide per sentence)
- DUR.json    : durations produced by make_voice.py
- KEY         : the section of DUR.json to use
- OUT.mp4     : silent video; sentence start times go to OUT_STARTS.json (input of mux.py)

A slide: {"image": "path or URL", "title": "optional", "text": "the sentence, shown as subtitle"}
Add "full": true for a centered slide without image (title card, end card).
"""
import html
import json
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).parent))
from record_common import Clock, hold, load_durations, to_mp4  # noqa: E402

PAGE = """<!doctype html><meta charset="utf-8"><style>
html,body{margin:0;width:%(w)dpx;height:%(h)dpx;background:%(bg)s;color:#f2f2f2;
  font-family:'Segoe UI',Arial,sans-serif;overflow:hidden}
.s{position:absolute;inset:0;opacity:0;transition:opacity .6s;display:flex;align-items:center;
  padding:0 60px 70px;box-sizing:border-box;gap:50px}
.s.on{opacity:1}
.img{flex:0 0 55%%;height:80%%;display:flex;align-items:center;justify-content:center}
.img img{max-width:100%%;max-height:100%%;border-radius:14px;box-shadow:0 8px 30px #0008}
.t{flex:1}
h1{font-size:50px;line-height:1.15;margin:0 0 22px;color:%(accent)s}
p{font-size:30px;line-height:1.4;margin:8px 0}
.full{justify-content:center;text-align:center;flex-direction:column;gap:20px}
.full .t{flex:none}
.logo{position:fixed;right:30px;top:20px;height:46px;opacity:.9}
.cap{position:fixed;left:0;right:0;bottom:0;padding:16px 40px;background:rgba(10,10,14,.92);
  font:600 24px/1.3 'Segoe UI',Arial,sans-serif;text-align:center}
</style>%(logo)s<div id="root"></div><div class="cap" id="cap"></div>
<script>
const root=document.getElementById('root');
window.show=i=>{[...root.children].forEach((e,j)=>e.classList.toggle('on',j===i));
  document.getElementById('cap').textContent=root.children[i].dataset.text||'';};
</script>"""


def as_url(path_or_url):
    if path_or_url.startswith(("http://", "https://", "file://", "data:")):
        return path_or_url
    return Path(path_or_url).resolve().as_uri()


def slide_html(s):
    img = (f'<div class="img"><img src="{html.escape(as_url(s["image"]))}"></div>'
           if s.get("image") and not s.get("full") else "")
    title = f"<h1>{html.escape(s['title'])}</h1>" if s.get("title") else ""
    body = f"<p>{html.escape(s['text'])}</p>" if s.get("full") and s.get("text") else ""
    cls = "s full" if s.get("full") else "s"
    return (f'<div class="{cls}" data-text="{html.escape(s.get("text", ""))}">'
            f'{img}<div class="t">{title}{body}</div></div>')


def main(slides_path, dur_path, key, out_mp4):
    cfg = json.loads(Path(slides_path).read_text(encoding="utf-8"))
    slides = cfg["slides"]
    durations = load_durations(dur_path, key)
    if len(slides) != len(durations):
        raise SystemExit(f"{len(slides)} slides but {len(durations)} sentences in '{key}': they must match")
    w, h = cfg.get("viewport", [1280, 720])
    logo = f'<img class="logo" src="{html.escape(as_url(cfg["logo"]))}">' if cfg.get("logo") else ""
    page_html = PAGE % {"w": w, "h": h, "bg": cfg.get("background", "#16161b"),
                        "accent": cfg.get("accent", "#4fd1c5"), "logo": logo}
    out = Path(out_mp4)
    tmp = out.parent / (out.stem + "_rec")
    starts = []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        ctx = browser.new_context(viewport={"width": w, "height": h},
                                  record_video_dir=str(tmp), record_video_size={"width": w, "height": h})
        page = ctx.new_page()
        clock = Clock()
        page.set_content(page_html)
        page.evaluate("h => document.getElementById('root').innerHTML = h", "".join(slide_html(s) for s in slides))
        page.wait_for_timeout(1500)  # let images load
        for i in range(len(slides)):
            started = clock.now()
            starts.append(started)
            page.evaluate("i => window.show(i)", i)
            hold(page, clock, started, durations[i])
        page.wait_for_timeout(600)
        video = page.video
        ctx.close()
        webm = Path(video.path())
        browser.close()
    to_mp4(webm, out)
    (out.parent / (out.stem + "_STARTS.json")).write_text(json.dumps(starts), encoding="utf-8")
    print(out, "-", len(starts), "slides")


if __name__ == "__main__":
    if len(sys.argv) != 5:
        raise SystemExit(__doc__)
    main(*sys.argv[1:5])
