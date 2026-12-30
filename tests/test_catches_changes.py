"""
Checks the visual tests themselves: a small change on the page must be noticed, and no change must stay quiet.
These tests compare two pictures from the same machine, so they run everywhere.
"""

import pytest
from compare import ALLOWED_PIXELS, compare
from conftest import REPORT

CHANGES = {
    "a button moves 2 pixels": ("plans.html", ".best .button { position: relative; left: 2px }"),
    "a colour gets a little lighter": ("index.html", ".bars i { background: #2c7f63 !important }"),
    "text grows by half a pixel": ("index.html", "td, th { font-size: 15.5px !important }"),
    "a border disappears": ("plans.html", ".card { border-color: transparent !important }"),
    "the logo is missing": ("index.html", ".brand svg { visibility: hidden }"),
    "a card loses its round corners": ("index.html", ".card { border-radius: 0 !important }"),
    "text runs out of its box": ("plans.html", ".plans ul { white-space: nowrap; font-size: 22px }"),
    "a warning loses its colour": ("index.html", ".tag.late { background: var(--good-soft) !important }"),
}


@pytest.mark.parametrize("change", CHANGES)
def test_notices_that(page, look, change):
    path, css = CHANGES[change]
    page.goto(f"/{path}")
    before = look()
    page.add_style_tag(content=css)
    result = compare(before, look())
    (REPORT / "noticed").mkdir(parents=True, exist_ok=True)
    result.picture.save(REPORT / "noticed" / f"{change}.png")
    assert result.changed_pixels > 10 * ALLOWED_PIXELS, f"It could be missed that {change}: {result.note}"


@pytest.mark.parametrize("path", ["index.html", "plans.html", "settings.html"])
def test_stays_quiet_when_nothing_changed(page, look, path):
    page.goto(f"/{path}")
    before = look()
    page.reload()
    result = compare(before, look())
    assert result.same, result.note


@pytest.mark.parametrize("time", ["00:00:00", "11:11:11"])
def test_the_clock_is_ignored(page, look, time):
    page.goto("/index.html")
    before = look()
    page.evaluate("time => document.getElementById('now').textContent = time", time)
    assert compare(before, look()).same
