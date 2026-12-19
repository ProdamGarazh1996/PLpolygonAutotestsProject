import re

from playwright.sync_api import Page, expect

from pages.base_page import BasePage


class SwaggerPage(BasePage):
    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.dev_link = page.locator('a[href="#/swagger"]')
        self.master_link = page.get_by_role("link", name="Swagger-master MVC", exact=True)
        self.api_title = page.locator(".swagger-ui .info .title")

        user_path = page.locator(".opblock-summary-path", has_text=re.compile(r"^/user/\{userId}$"))
        operation = page.locator(".opblock-get").filter(has=user_path)
        self.user_summary = operation.locator(".opblock-summary")
        self.try_user = operation.get_by_role("button", name="Try it out")
        self.user_id = operation.locator(".parameters input")
        self.execute_user = operation.get_by_role("button", name="Execute", exact=True)

        server_response = operation.locator(".live-responses-table")
        self.response_code = server_response.locator("td.response-col_status:not(.col_header)")
        self.response_body = server_response.locator(".highlight-code pre")

    def open_from_menu(self) -> None:
        self.dev_link.click()

    def expect_loaded(self) -> None:
        expect(self.page).to_have_url(re.compile(r"/#/swagger$"))
        expect(self.api_title).to_be_visible()

    def open_master_from_menu(self) -> "SwaggerPage":
        return SwaggerPage(self.open_in_new_tab(self.master_link))

    def expect_master_loaded(self) -> None:
        expect(self.page).to_have_url(re.compile(r":4880/swagger-ui/index\.html(?:[?#].*)?$"))
        expect(self.api_title).to_be_visible()
