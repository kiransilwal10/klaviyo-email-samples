"""Screenshot rendered previews at desktop and phone widths, in light and dark.

Image requests to the hosted asset URL are answered from the local assets/
folder, so this works before anything is deployed.

Usage:
  python tools/shots.py                         the scenarios listed in SHOTS
  python tools/shots.py welcome-01 05-email-only  one scenario, all three views
"""

from __future__ import annotations

import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
PREVIEW = ROOT / "preview"
OUT = ROOT / "docs" / "screenshots"
ASSET_URL = "https://kiransilwal10.github.io/klaviyo-email-samples/assets/"

VIEWS = {
    "desktop": {"width": 700, "scheme": "light"},
    "mobile": {"width": 390, "scheme": "light"},
    "dark": {"width": 390, "scheme": "dark"},
}

SHOTS = [
    ("welcome-01", "01-full-profile"),
    ("welcome-01", "05-email-only"),
    ("refill-reminder", "01-two-items"),
    ("refill-reminder", "04-bare-event"),
    ("pro-serum-launch", "01-salon-preferred"),
    ("pro-serum-launch", "03-email-only"),
]


def serve_local(route):
    path = ROOT / "assets" / route.request.url.removeprefix(ASSET_URL)
    if path.exists():
        route.fulfill(path=str(path))
    else:
        route.abort()


def main(shots):
    OUT.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as play:
        browser = play.chromium.launch(channel="chrome")
        for view, spec in VIEWS.items():
            context = browser.new_context(
                viewport={"width": spec["width"], "height": 900},
                device_scale_factor=2,
                color_scheme=spec["scheme"],
            )
            context.route(ASSET_URL + "**", serve_local)
            page = context.new_page()
            for email, scenario in shots:
                page.goto((PREVIEW / email / f"{scenario}.html").as_uri())
                page.wait_for_load_state("networkidle")
                target = OUT / f"{email}--{scenario}--{view}.png"
                page.screenshot(path=str(target), full_page=True)
                print(target.relative_to(ROOT))
            context.close()
        browser.close()


if __name__ == "__main__":
    main([tuple(sys.argv[1:3])] if len(sys.argv) == 3 else SHOTS)
