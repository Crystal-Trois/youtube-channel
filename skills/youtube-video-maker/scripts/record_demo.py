"""Record a web interface demo, step by step, in sync with the voice-over.
Enregistre la démonstration d'une interface web, étape par étape, calée sur la voix off.

Usage:
    python record_demo.py SCENARIO.json DUR.json KEY OUT.mp4

- SCENARIO.json : see ../examples/scenario.example.json
- DUR.json      : durations produced by make_voice.py
- KEY           : the section of DUR.json to use (one duration per scenario step)
- OUT.mp4       : silent video; the start time of each sentence is written to
                  OUT_STARTS.json next to it (input of mux.py)

Always record DEMO data on a local or test server: no real accounts, no real data.
Toujours enregistrer des données de DÉMONSTRATION sur un serveur local ou de test.

Actions available in a step's "do" list / actions disponibles:
    {"goto": "http://..."}   {"move": "css selector"}   {"click": "css selector"}
    {"fill": ["css selector", "text"]}   {"press": "Enter"}   {"scroll": 600}   {"wait": 500}
"""
import json
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).parent))
from record_common import INIT_JS, Clock, hold, load_durations, set_caption, to_mp4  # noqa: E402


def move_to(page, selector):
    el = page.locator(selector).first
    try:
        el.scroll_into_view_if_needed(timeout=4000)
        box = el.bounding_box()
    except Exception:
        print("SKIP (not found):", selector)
        return None
    page.mouse.move(box["x"] + min(box["width"] / 2, 120), box["y"] + box["height"] / 2, steps=25)
    return el


def run_action(page, action):
    if "goto" in action:
        page.goto(action["goto"], wait_until="load")
    elif "move" in action:
        move_to(page, action["move"])
    elif "click" in action:
        el = move_to(page, action["click"])
        if el:
            page.wait_for_timeout(300)
            el.click()
    elif "fill" in action:
        sel, text = action["fill"]
        el = move_to(page, sel)
        if el:
            el.fill(text)
    elif "press" in action:
        page.keyboard.press(action["press"])
    elif "scroll" in action:
        page.evaluate("y => window.scrollTo({top: y, behavior: 'smooth'})", action["scroll"])
        page.wait_for_timeout(1800)
    elif "wait" in action:
        page.wait_for_timeout(int(action["wait"]))
    else:
        print("Unknown action:", action)


def main(scenario_path, dur_path, key, out_mp4):
    sc = json.loads(Path(scenario_path).read_text(encoding="utf-8"))
    durations = load_durations(dur_path, key)
    steps = sc["steps"]
    if len(steps) != len(durations):
        raise SystemExit(f"{len(steps)} steps but {len(durations)} sentences in '{key}': they must match")
    w, h = sc.get("viewport", [1280, 720])
    out = Path(out_mp4)
    tmp = out.parent / (out.stem + "_rec")
    starts = []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        ctx_args = {"viewport": {"width": w, "height": h},
                    "record_video_dir": str(tmp), "record_video_size": {"width": w, "height": h}}
        if sc.get("storage_state"):
            ctx_args["storage_state"] = sc["storage_state"]
        ctx = browser.new_context(**ctx_args)
        ctx.add_init_script(INIT_JS)
        page = ctx.new_page()
        clock = Clock()
        page.goto(sc["url"], wait_until="load")
        page.wait_for_timeout(1000)
        for i, step in enumerate(steps):
            started = clock.now()
            starts.append(started)
            set_caption(page, step.get("say", ""))
            for action in step.get("do", []):
                run_action(page, action)
            hold(page, clock, started, durations[i])
        set_caption(page, "")
        page.wait_for_timeout(600)
        video = page.video
        ctx.close()
        webm = Path(video.path())
        browser.close()
    to_mp4(webm, out)
    (out.parent / (out.stem + "_STARTS.json")).write_text(json.dumps(starts), encoding="utf-8")
    print(out, "-", len(starts), "sentences")


if __name__ == "__main__":
    if len(sys.argv) != 5:
        raise SystemExit(__doc__)
    main(*sys.argv[1:5])
