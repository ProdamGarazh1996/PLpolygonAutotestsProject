from playwright.sync_api import Locator, Page, Response


class BasePage:
    def __init__(self, page: Page) -> None:
        self.page = page

    def open(self, path: str = "/") -> Response | None:
        return self.page.goto(path)

    def open_in_new_tab(self, link: Locator) -> Page:
        with self.page.expect_popup() as popup:
            link.click()
        return popup.value
