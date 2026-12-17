"""Upload ONE video into YouTube Studio through your own, already signed-in Chrome.
Téléverse UNE vidéo dans YouTube Studio via votre propre Chrome, déjà connecté.

Usage:
    python upload_studio.py VIDEO TITLE DESCRIPTION.txt CHANNEL_ID PLAYLIST [TAG]

- VIDEO         : MP4 file
- TITLE         : title (100 characters at most)
- DESCRIPTION   : UTF-8 text file
- CHANNEL_ID    : starts with UC (visible in the Studio URL)
- PLAYLIST      : start of the title of an EXISTING playlist, or "-" for none
- TAG           : suffix of the screenshot file name (default: upload)

Chrome must be running with --remote-debugging-port=9222 (see the skill).
Nothing is published: the video stays a draft / private. Visibility is chosen later,
by you or by a separate step you approve.
Exit code 2 = daily upload limit reached. Works with Studio in English or French.
"""
import re
import sys

from playwright.sync_api import sync_playwright

CDP = "http://127.0.0.1:9222"
RE_CONTINUE = re.compile(r"^(Continue|Continuer)$")
RE_LIMIT = re.compile(r"Daily upload limit|Limite quotidienne", re.I)
RE_NOT_KIDS = re.compile(r"No, it'?s not made for kids|Non, elle n'est pas conçue pour les enfants", re.I)
RE_SELECT = re.compile(r"^(Select|Sélectionner)$")
RE_DONE = re.compile(r"^(Done|OK)$")


def main(video, title, desc_file, channel, playlist, tag="upload"):
    desc = open(desc_file, encoding="utf-8").read()
    if len(title) > 100:
        raise SystemExit("title longer than 100 characters")
    with sync_playwright() as p:
        browser = p.chromium.connect_over_cdp(CDP)
        page = browser.contexts[0].new_page()
        page.set_default_timeout(20000)
        page.goto(f"https://studio.youtube.com/channel/{channel}/videos/upload?d=ud", wait_until="load")
        page.wait_for_url("**filter=**", timeout=30000)
        page.wait_for_timeout(6000)
        try:
            page.get_by_role("button", name=RE_CONTINUE).click(timeout=3000)
            page.wait_for_timeout(1500)
        except Exception:
            pass
        dialog = page.locator("ytcp-uploads-dialog")
        if dialog.count() == 0:
            page.screenshot(path=f"{tag}_err.png")
            raise SystemExit("upload dialog not found - are you signed in to the right channel?")
        dialog.locator("input[type=file]").first.set_input_files(video, timeout=60000)
        page.wait_for_timeout(12000)
        if RE_LIMIT.search(dialog.inner_text()):
            print("LIMIT: daily upload limit reached, try again tomorrow")
            page.screenshot(path=f"{tag}_limit.png")
            page.close()
            raise SystemExit(2)
        boxes = dialog.locator("[contenteditable=true]")  # first = title, second = description
        boxes.nth(0).click(force=True)
        page.keyboard.press("Control+A")
        page.keyboard.insert_text(title)
        boxes.nth(1).click(force=True)
        page.keyboard.insert_text(desc)
        page.wait_for_timeout(800)
        print("title:", boxes.nth(0).inner_text()[:80])
        print("description length:", len(boxes.nth(1).inner_text()))
        try:
            kids = dialog.get_by_text(RE_NOT_KIDS).first
            kids.scroll_into_view_if_needed()
            kids.click(force=True)
            page.wait_for_timeout(600)
            print("audience: ok")
        except Exception as e:
            print("audience: FAILED", str(e)[:80])
        if playlist != "-":
            try:
                select = dialog.get_by_text(RE_SELECT).first
                select.scroll_into_view_if_needed()
                select.click(force=True)
                page.wait_for_timeout(1500)
                page.get_by_text(playlist, exact=False).last.click()
                page.wait_for_timeout(700)
                page.get_by_role("button", name=RE_DONE).last.click()
                page.wait_for_timeout(1000)
                print("playlist: ok")
            except Exception as e:
                print("playlist: FAILED", str(e)[:120])
        page.screenshot(path=f"{tag}.png", timeout=20000)
        link = dialog.locator("a[href*='youtu']")
        print("URL:", link.first.get_attribute("href") if link.count() else "?")
        # The dialog stays open: check the screenshot, then leave the video as a draft.


if __name__ == "__main__":
    if len(sys.argv) not in (6, 7):
        raise SystemExit(__doc__)
    main(*sys.argv[1:7])
