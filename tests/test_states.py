"""Looks that only appear after the visitor does something."""

import pytest


@pytest.fixture
def buy(page):
    page.goto("/plans.html")
    return page.get_by_role("button", name="Buy month pass")


def test_button_under_the_mouse(buy, matches_baseline):
    buy.hover()
    matches_baseline("button-hover", buy)


def test_button_reached_with_the_keyboard(page, buy, matches_baseline):
    page.get_by_role("button", name="Buy day pass").focus()
    page.keyboard.press("Tab")
    # The ring is drawn outside the button, so the picture shows the whole card
    matches_baseline("button-focus", page.locator(".best"))


def test_disabled_button(buy, matches_baseline):
    buy.evaluate("button => button.disabled = true")
    matches_baseline("button-disabled", buy)


@pytest.mark.parametrize("theme", ["light", "dark"])
def test_form_with_a_mistake(page, matches_baseline, theme):
    page.goto(f"/settings.html?theme={theme}")
    page.get_by_label("Phone").fill("123")
    page.get_by_role("button", name="Save settings").click()
    page.mouse.move(0, 0)
    matches_baseline(f"form-error-{theme}", page.locator("form"))


def test_form_after_saving(page, matches_baseline):
    page.goto("/settings.html")
    page.get_by_label("Phone").fill("03000000000")
    page.get_by_role("button", name="Save settings").click()
    page.mouse.move(0, 0)
    matches_baseline("form-saved", page.locator("form"))
