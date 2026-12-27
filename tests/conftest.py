import json
import sys
from pathlib import Path

import pytest
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

from build import build_all  # noqa: E402
from klaviyo_shim import FIXTURES, MessageSkipped, render  # noqa: E402

BUILT = build_all(write=False)
MANIFEST = json.loads((ROOT / "dist" / "manifest.json").read_text())


def all_scenarios():
    for email in sorted(BUILT):
        for path in sorted((FIXTURES / email).glob("*.json")):
            yield email, path.stem, json.loads(path.read_text())


SCENARIOS = list(all_scenarios())
SENDABLE = [s for s in SCENARIOS if not s[2]["expect"].get("skipped")]


def scenario_id(scenario):
    return f"{scenario[0]}/{scenario[1]}"


@pytest.fixture(params=SENDABLE, ids=scenario_id)
def rendered(request):
    """One email rendered against one fixture: (email name, fixture, html, soup)."""
    email, _, fixture = request.param
    html = render(BUILT[email], fixture)
    return email, fixture, html, BeautifulSoup(html, "html.parser")


BLOCK_TAGS = ["p", "h1", "h2", "h3", "td", "th", "div", "br"]


def visible_text(soup):
    """What a reader sees: body text without the hidden preheader, one space between blocks."""
    body = BeautifulSoup(str(soup.body), "html.parser")
    for hidden in body.select('[style*="display:none"]'):
        hidden.decompose()
    for block in body.find_all(BLOCK_TAGS):
        block.insert_after(" ")
    return " ".join(body.get_text("").split())
