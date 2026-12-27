"""Every email, rendered against every fixture, has to pass all of these."""

import re
from urllib.parse import parse_qs, urlsplit

import pytest

from conftest import BUILT, MANIFEST, SCENARIOS, MessageSkipped, render, scenario_id, visible_text

SYSTEM_LINK = "https://manage.kmail-lists.example/"
UTM_CONTENT = re.compile(r"^[a-z0-9-]+_[a-z0-9-]+$")
VAGUE_LINK_TEXT = {"click here", "here", "learn more", "read more", "link"}


@pytest.mark.parametrize("scenario", SCENARIOS, ids=scenario_id)
def test_sends_or_skips_as_the_fixture_says(scenario):
    email, _, fixture = scenario
    if fixture["expect"].get("skipped"):
        with pytest.raises(MessageSkipped):
            render(BUILT[email], fixture)
    else:
        render(BUILT[email], fixture)


def test_copy_matches_the_fixture(rendered):
    _, fixture, html, soup = rendered
    haystack = visible_text(soup) + html
    for phrase in fixture["expect"].get("contains", []):
        assert phrase in haystack, f"expected to find: {phrase}"
    for phrase in fixture["expect"].get("excludes", []):
        assert phrase not in haystack, f"should not appear: {phrase}"


def test_nothing_left_unrendered(rendered):
    _, _, html, _ = rendered
    for leftover in ("{{", "}}", "{%", "%}", "[[", "]]", "@include", "@meta", "data-utm", "<!--#"):
        assert leftover not in html


def test_missing_data_never_shows(rendered):
    _, _, _, soup = rendered
    text = visible_text(soup)
    assert not re.search(r"\b(None|null|undefined|NaN)\b", text)
    # A blank variable usually leaves punctuation stranded: "Hi ,", "to , NC", "$ ".
    assert not re.search(r"\s[,.;:!?](\s|$)", text), text
    assert not re.search(r"[,;:]\s*[,.;:]", text), text
    assert not re.search(r"\$(\s|$)", text), text
    for element in soup.find_all(["p", "h1", "h2", "h3", "a", "th"]):
        assert element.get_text(strip=True) or element.find("img"), f"empty <{element.name}>"


def test_every_link_is_tagged_to_convention(rendered):
    email, _, _, soup = rendered
    campaign = MANIFEST[email]["utm_campaign"]
    links = soup.find_all("a")
    assert links
    for link in links:
        href = link.get("href", "")
        assert href and " " not in href, f"bad href: {href!r}"
        if href.startswith((SYSTEM_LINK, "mailto:")):
            assert "utm_" not in href
            continue
        url = urlsplit(href)
        assert url.scheme == "https" and url.netloc.endswith("fernhollow.example"), href
        assert href.count("?") == 1, f"query string broken: {href}"
        query = parse_qs(url.query)
        assert query.get("utm_source") == ["klaviyo"], href
        assert query.get("utm_medium") == ["email"], href
        assert query.get("utm_campaign") == [campaign], href
        assert len(query.get("utm_content", [])) == 1, href
        assert UTM_CONTENT.match(query["utm_content"][0]), href


def test_images_are_sized_and_described(rendered):
    _, _, _, soup = rendered
    for image in soup.find_all("img"):
        assert image.get("src", "").startswith("https://"), image
        assert image.has_attr("alt"), f"no alt attribute: {image['src']}"
        assert image.get("width") and image.get("height"), f"no dimensions: {image['src']}"


def test_structure_reads_well_without_sight(rendered):
    _, _, _, soup = rendered
    assert soup.html.get("lang") == "en"
    assert soup.title and soup.title.get_text(strip=True)
    assert len(soup.find_all("h1")) == 1

    levels = [int(h.name[1]) for h in soup.find_all(["h1", "h2", "h3", "h4"])]
    assert levels[0] == 1
    for previous, current in zip(levels, levels[1:]):
        assert current <= previous + 1, f"heading jumps from h{previous} to h{current}"

    for table in soup.find_all("table"):
        if table.get("role") == "presentation":
            assert not table.find("th", recursive=False) and not table.select(":scope > tr > th")
        else:
            headers = table.find_all("th")
            assert headers and all(th.get("scope") in ("col", "row") for th in headers)

    for link in soup.find_all("a"):
        text = link.get_text(" ", strip=True).lower()
        assert text and text not in VAGUE_LINK_TEXT, f"link text says nothing: {text!r}"
