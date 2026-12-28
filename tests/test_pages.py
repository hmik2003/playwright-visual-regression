"""Every page, on three screen sizes, in the light and the dark theme."""

import pytest

SCREENS = {"desktop": (1280, 800), "tablet": (768, 1024), "phone": (390, 844)}
PAGES = {"today": "index.html", "passes": "plans.html", "settings": "settings.html"}


@pytest.mark.parametrize("theme", ["light", "dark"])
@pytest.mark.parametrize("screen", SCREENS)
@pytest.mark.parametrize("name", PAGES)
def test_page(page, matches_baseline, name, screen, theme):
    width, height = SCREENS[screen]
    page.set_viewport_size({"width": width, "height": height})
    page.goto(f"/{PAGES[name]}?theme={theme}")
    matches_baseline(f"{name}-{screen}-{theme}")
