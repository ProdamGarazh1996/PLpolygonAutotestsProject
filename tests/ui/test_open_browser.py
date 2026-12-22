import pytest
from playwright.sync_api import Page, expect


@pytest.mark.ui
@pytest.mark.smoke
def test_open_main_page(page: Page):
    response = page.goto("/", wait_until="domcontentloaded")

    assert response is not None and response.ok
    expect(page).not_to_have_title("")
