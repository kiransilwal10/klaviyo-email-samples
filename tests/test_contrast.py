"""WCAG contrast for every text and background pair the emails use, light and dark."""

import pytest

from conftest import BUILT

AA_BODY_TEXT = 4.5

# (text, background, where it's used)
LIGHT = [
    ("#1E2A22", "#FFFDF8", "body copy on the card"),
    ("#1E2A22", "#E7ECDF", "body copy on a panel"),
    ("#1E2A22", "#F2EEE4", "wordmark on the page"),
    ("#56605A", "#FFFDF8", "secondary text on the card"),
    ("#56605A", "#F2EEE4", "footer on the page"),
    ("#9A4117", "#FFFDF8", "eyebrow on the card"),
    ("#9A4117", "#E7ECDF", "eyebrow on a panel"),
    ("#1F4A33", "#FFFDF8", "link on the card"),
    ("#1F4A33", "#E7ECDF", "link on a panel"),
    ("#FFFFFF", "#1F4A33", "button label"),
]
DARK = [
    ("#EDE9DE", "#18201A", "body copy on the card"),
    ("#EDE9DE", "#223026", "body copy on a panel"),
    ("#EDE9DE", "#101612", "wordmark on the page"),
    ("#B4BCB0", "#18201A", "secondary text on the card"),
    ("#B4BCB0", "#101612", "footer on the page"),
    ("#E9A983", "#18201A", "eyebrow on the card"),
    ("#E9A983", "#223026", "eyebrow on a panel"),
    ("#CFE4C9", "#18201A", "link on the card"),
    ("#CFE4C9", "#223026", "link on a panel"),
    ("#12301F", "#CFE4C9", "button label"),
]


def luminance(hex_color):
    channels = [int(hex_color[i : i + 2], 16) / 255 for i in (1, 3, 5)]
    linear = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
    return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]


def contrast(first, second):
    lighter, darker = sorted((luminance(first), luminance(second)), reverse=True)
    return (lighter + 0.05) / (darker + 0.05)


@pytest.mark.parametrize("text,background,where", LIGHT + DARK, ids=lambda value: value)
def test_pair_meets_aa(text, background, where):
    ratio = contrast(text, background)
    assert ratio >= AA_BODY_TEXT, f"{where}: {text} on {background} is {ratio:.2f}:1"


def test_the_pairs_above_are_the_colors_actually_in_use():
    """If a color changes in the templates, this list has to change with it."""
    everything = "".join(BUILT.values()).upper()
    for text, background, _ in LIGHT + DARK:
        assert text in everything and background in everything
