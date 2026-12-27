"""Checks on the build step and on the compiled files in dist/."""

import pytest

from build import DIST, BuildError, fill_slots, read_meta, tag_links
from conftest import BUILT, MANIFEST

GMAIL_CLIP_BYTES = 102 * 1024
CAMPAIGN = "flow_welcome_e1"


@pytest.mark.parametrize("name", sorted(BUILT))
def test_dist_matches_source(name):
    """Fails if someone edited src/ and forgot to rebuild, or edited dist/ by hand."""
    assert (DIST / f"{name}.html").read_text() == BUILT[name]


@pytest.mark.parametrize("name", sorted(BUILT))
def test_small_enough_that_gmail_wont_clip(name):
    assert len(BUILT[name].encode()) < GMAIL_CLIP_BYTES


@pytest.mark.parametrize("name", sorted(BUILT))
def test_has_what_every_send_needs(name):
    html = BUILT[name]
    assert "{% unsubscribe_link %}" in html
    assert "{% manage_preferences_link %}" in html
    assert "{{ organization.full_address }}" in html
    assert 'name="color-scheme" content="light dark"' in html
    assert "prefers-color-scheme: dark" in html
    assert 40 <= len(MANIFEST[name]["preheader"]) <= 110
    assert MANIFEST[name]["preheader"] in html


def test_store_link_gets_all_four_utms():
    out = tag_links('<a href="https://www.fernhollow.example/quiz" data-utm="hero_cta">', CAMPAIGN, "t")
    assert out == (
        '<a href="https://www.fernhollow.example/quiz?utm_source=klaviyo&amp;utm_medium=email'
        '&amp;utm_campaign=flow_welcome_e1&amp;utm_content=hero_cta">'
    )


def test_existing_query_string_is_kept():
    out = tag_links('<a href="https://www.fernhollow.example/a?action=skip" data-utm="actions_skip">', CAMPAIGN, "t")
    assert "?action=skip&amp;utm_source=klaviyo" in out
    assert out.count("?") == 1


@pytest.mark.parametrize("href", ["{% unsubscribe_link %}", "mailto:pro@fernhollow.example", "tel:+15035550142"])
def test_klaviyo_and_contact_links_are_left_alone(href):
    anchor = f'<a href="{href}">'
    assert tag_links(anchor, CAMPAIGN, "t") == anchor


def test_untagged_store_link_fails_the_build():
    with pytest.raises(BuildError, match="no data-utm"):
        tag_links('<a href="https://www.fernhollow.example/quiz">', CAMPAIGN, "t")


@pytest.mark.parametrize("value", ["Hero CTA", "hero", "hero_CTA", "hero cta"])
def test_sloppy_utm_content_fails_the_build(value):
    with pytest.raises(BuildError, match="module_element"):
        tag_links(f'<a href="https://www.fernhollow.example/" data-utm="{value}">', CAMPAIGN, "t")


@pytest.mark.parametrize("campaign", ["Welcome Flow", "flow_welcome", "cmp_b2b_launch", "cmp_b2b_launch_2027"])
def test_campaign_name_has_to_fit_the_pattern(campaign):
    source = f"<!-- @meta\ntitle: t\nsubject: s\npreheader: p\nutm_campaign: {campaign}\n-->"
    with pytest.raises(BuildError, match="naming convention"):
        read_meta(source, "t")


def test_module_slot_without_a_value_fails_the_build():
    with pytest.raises(BuildError, match="missing param 'label'"):
        fill_slots("<a>[[label]]</a>", {}, "t")


def test_module_slot_can_carry_a_default():
    assert fill_slots("[[utm|help_help-center]]", {}, "t") == "help_help-center"
    assert fill_slots("[[utm|help_help-center]]", {"utm": "help_faq"}, "t") == "help_faq"
