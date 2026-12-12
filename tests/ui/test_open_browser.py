import pytest
from playwright.sync_api import Page, expect


@pytest.mark.smoke
def test_open_main_page(page: Page):
    response = page.goto("/")

    assert response is not None and response.ok
    expect(page).not_to_have_title("")
