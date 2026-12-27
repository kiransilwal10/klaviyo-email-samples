"""Assemble src/emails/*.html into paste-ready Klaviyo templates in dist/.

Klaviyo has no {% include %}, so reuse happens here instead: each email
source pulls in modules from src/modules/, and this script stitches them
into one HTML file per email.

Three small conventions, all resolved at build time:

  <!-- @include button.html href="..." label="..." -->   pull in a module
  [[ label ]]  or  [[ align|left ]]                      module slot (optional default)
  <!--# anything -->                                     source note, stripped from dist

Every link to the store needs a data-utm="module_element" attribute. The
build turns that into the full UTM query string and removes the attribute.
A store link without it fails the build, so an untagged link can't ship.

Usage: python tools/build.py
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EMAILS = ROOT / "src" / "emails"
MODULES = ROOT / "src" / "modules"
DIST = ROOT / "dist"

UTM_SOURCE = "klaviyo"
UTM_MEDIUM = "email"

META = re.compile(r"<!--\s*@meta\b(.*?)-->\s*", re.S)
INCLUDE = re.compile(r"<!--\s*@include\s+(\S+)(.*?)-->", re.S)
PARAM = re.compile(r'([\w-]+)="(.*?)"', re.S)
SLOT = re.compile(r"\[\[\s*([\w-]+)(?:\|(.*?))?\s*\]\]")
NOTE = re.compile(r"[ \t]*<!--#.*?-->[ \t]*\n?", re.S)
ANCHOR = re.compile(r"<a\b[^>]*>", re.S)
HREF = re.compile(r'\bhref="([^"]*)"')
DATA_UTM = re.compile(r'\s+data-utm="([^"]*)"')

# flow_<flow-name>_e<step>  or  cmp_<audience>_<name>_<yyyymmdd>
CAMPAIGN = re.compile(r"^(flow_[a-z0-9-]+_e\d+|cmp_[a-z0-9]+_[a-z0-9-]+_\d{8})$")
# module_element, optionally ending in a loop counter: reorder_item-{{ forloop.counter }}
CONTENT = re.compile(r"^[a-z0-9-]+_[a-z0-9-]+(\{\{ forloop\.counter \}\})?$")

# Links Klaviyo generates, plus anything that isn't a web page. No UTMs on these.
UNTAGGED_PREFIXES = ("{%", "mailto:", "tel:", "#")


class BuildError(Exception):
    pass


def read_meta(source: str, name: str) -> tuple[dict, str]:
    match = META.search(source)
    if not match:
        raise BuildError(f"{name}: missing @meta block")
    meta = {}
    for line in match.group(1).strip().splitlines():
        key, _, value = line.partition(":")
        meta[key.strip()] = value.strip()
    for key in ("title", "subject", "preheader", "utm_campaign"):
        if not meta.get(key):
            raise BuildError(f"{name}: @meta needs '{key}'")
    if not CAMPAIGN.match(meta["utm_campaign"]):
        raise BuildError(f"{name}: utm_campaign '{meta['utm_campaign']}' breaks the naming convention")
    return meta, source[: match.start()] + source[match.end() :]


def fill_slots(module: str, params: dict, where: str) -> str:
    def fill(match: re.Match) -> str:
        key, default = match.group(1), match.group(2)
        if key in params:
            return params[key]
        if default is not None:
            return default
        raise BuildError(f"{where}: missing param '{key}'")

    return SLOT.sub(fill, module)


def resolve_includes(html: str, meta: dict, where: str, depth: int = 0) -> str:
    if depth > 5:
        raise BuildError(f"{where}: includes nested too deep")

    def include(match: re.Match) -> str:
        path = MODULES / match.group(1)
        if not path.exists():
            raise BuildError(f"{where}: no module named {match.group(1)}")
        # Values from the email's @meta block are available to every module.
        params = {**meta, **dict(PARAM.findall(match.group(2)))}
        module = fill_slots(path.read_text(), params, f"{where} > {path.name}")
        return resolve_includes(module, meta, f"{where} > {path.name}", depth + 1).strip("\n")

    return INCLUDE.sub(include, html)


def tag_links(html: str, campaign: str, where: str) -> str:
    def tag(match: re.Match) -> str:
        anchor = match.group(0)
        href = HREF.search(anchor)
        if not href:
            raise BuildError(f"{where}: <a> without href: {anchor[:60]}")
        url = href.group(1)
        utm = DATA_UTM.search(anchor)

        if url.startswith(UNTAGGED_PREFIXES):
            if utm:
                raise BuildError(f"{where}: data-utm on a link that shouldn't be tagged: {url}")
            return anchor
        if not utm:
            raise BuildError(f"{where}: link has no data-utm: {url}")
        if not CONTENT.match(utm.group(1)):
            raise BuildError(f"{where}: data-utm '{utm.group(1)}' should look like module_element")

        joiner = "&amp;" if "?" in url else "?"
        query = "&amp;".join(
            [
                f"utm_source={UTM_SOURCE}",
                f"utm_medium={UTM_MEDIUM}",
                f"utm_campaign={campaign}",
                f"utm_content={utm.group(1)}",
            ]
        )
        anchor = anchor.replace(utm.group(0), "")
        return anchor.replace(href.group(0), f'href="{url}{joiner}{query}"')

    return ANCHOR.sub(tag, html)


def build_one(path: Path) -> tuple[str, dict]:
    name = path.stem
    meta, body = read_meta(path.read_text(), name)
    html = resolve_includes(body, meta, name)
    html = NOTE.sub("", html)
    html = tag_links(html, meta["utm_campaign"], name)
    html = re.sub(r"\n{3,}", "\n\n", html).strip() + "\n"
    return html, meta


def build_all(write: bool = True) -> dict[str, str]:
    built, manifest = {}, {}
    for path in sorted(EMAILS.glob("*.html")):
        html, meta = build_one(path)
        built[path.stem] = html
        manifest[path.stem] = {**meta, "bytes": len(html.encode())}
    if write:
        DIST.mkdir(exist_ok=True)
        for name, html in built.items():
            (DIST / f"{name}.html").write_text(html)
        (DIST / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    return built


if __name__ == "__main__":
    try:
        result = build_all()
    except BuildError as error:
        sys.exit(f"build failed: {error}")
    for name, html in result.items():
        print(f"dist/{name}.html  {len(html.encode()) / 1024:.1f} KB")
