"""Render Klaviyo templates locally.

Klaviyo's template language is Django's, so Django's own engine does most
of the work. This file adds the tags and filters that only exist in
Klaviyo, just the ones these emails use, so a template can be rendered
against a JSON fixture before it goes anywhere near an account.

It is a preview, not an emulator. Anything not defined here raises a
TemplateSyntaxError on purpose: better to stop than to guess at what
Klaviyo would do.
"""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

import django
from django.conf import settings
from django.template import Engine, Context, Library, Node, TemplateSyntaxError
from django.utils.html import format_html

if not settings.configured:
    settings.configure(USE_TZ=False, USE_I18N=False)
    django.setup()

ROOT = Path(__file__).resolve().parent.parent
FIXTURES = ROOT / "fixtures"

register = Library()

SYSTEM_LINKS = {
    "unsubscribe": ("https://manage.kmail-lists.example/unsubscribe", "Unsubscribe"),
    "manage_preferences": ("https://manage.kmail-lists.example/preferences", "Manage Preferences"),
    "web_view": ("https://manage.kmail-lists.example/web-view", "View in Your Browser"),
}

DEFAULT_ORGANIZATION = {
    "name": "Fernhollow",
    "url": "https://www.fernhollow.example/",
    "full_address": "418 Alder Street, Suite 2, Portland, OR 97205",
}


class MessageSkipped(Exception):
    """Klaviyo skips the send for a profile when a catalog lookup finds nothing."""


@register.filter
def lookup(value, key):
    """{{ person|lookup:'Hair Goal' }} and {{ items|lookup:0 }}. Missing keys render empty."""
    for candidate in (key, str(key)):
        try:
            return value[candidate]
        except (KeyError, IndexError, TypeError):
            pass
    try:
        return value[int(key)]
    except (KeyError, IndexError, TypeError, ValueError):
        return ""


@register.filter
def format_date_string(value):
    """Turn an ISO date string from event data into a datetime the date filter can format."""
    if isinstance(value, datetime):
        return value
    try:
        return datetime.fromisoformat(str(value).replace("Z", "+00:00")).replace(tzinfo=None)
    except ValueError:
        return ""


@register.simple_tag
def currency_format(value=""):
    """{% currency_format item.price %}. Values that already carry a symbol pass through untouched."""
    try:
        return f"${float(value):,.2f}"
    except (TypeError, ValueError):
        return value


@register.simple_tag(takes_context=True)
def today(context, fmt="%Y-%m-%d"):
    """{% today "%Y" as year %}. Fixtures can pin the date with "_now" so previews don't drift."""
    now = context.get("_now")
    moment = datetime.fromisoformat(now) if now else datetime.now()
    return moment.strftime(fmt)


def _system_link(name):
    url, default_text = SYSTEM_LINKS[name]

    def link(text=default_text):
        return format_html('<a href="{}">{}</a>', url, text)

    def link_url():
        return url

    register.simple_tag(link, name=name)
    register.simple_tag(link_url, name=f"{name}_link")


for _name in SYSTEM_LINKS:
    _system_link(_name)


class CatalogNode(Node):
    def __init__(self, item_id, nodelist):
        self.item_id = item_id
        self.nodelist = nodelist

    def render(self, context):
        item_id = self.item_id.resolve(context, ignore_failures=True)
        item = context.get("_catalog", {}).get(str(item_id))
        if item is None:
            raise MessageSkipped(f"catalog item {item_id!r} not found")
        with context.push(catalog_item=item):
            return self.nodelist.render(context)


@register.tag
def catalog(parser, token):
    """{% catalog item.ProductID %} ... {{ catalog_item.title }} ... {% endcatalog %}"""
    bits = token.split_contents()
    if len(bits) < 2:
        raise TemplateSyntaxError("catalog tag needs an item ID")
    # bits[2:] are options like unpublished="cancel" or integration="api". They
    # change what Klaviyo does at send time, not what the block looks like.
    nodelist = parser.parse(("endcatalog",))
    parser.delete_first_token()
    return CatalogNode(parser.compile_filter(bits[1]), nodelist)


ENGINE = Engine(builtins=[__name__], autoescape=True)


def load_catalog() -> dict:
    return json.loads((FIXTURES / "_catalog.json").read_text())


def build_context(fixture: dict) -> dict:
    person = fixture.get("person", {})
    return {
        "person": person,
        "first_name": person.get("first_name", ""),
        "last_name": person.get("last_name", ""),
        "email": person.get("email", ""),
        "event": fixture.get("event", {}),
        "organization": {**DEFAULT_ORGANIZATION, **fixture.get("organization", {})},
        "_catalog": load_catalog(),
        "_now": fixture.get("_now"),
    }


def render(template: str, fixture: dict) -> str:
    """Render one template against one fixture. Raises MessageSkipped like Klaviyo would."""
    return ENGINE.from_string(template).render(Context(build_context(fixture)))
