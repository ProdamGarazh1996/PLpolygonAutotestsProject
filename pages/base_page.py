import json
from urllib.parse import urlparse

import allure
from playwright.sync_api import Locator, Page, Response, expect

from utils.secrets import mask_secrets


class BasePage:
    path = "/"

    def __init__(self, page: Page):
        self.page = page
        self.push_button = self.page.get_by_role("button", name="-- PUSH TO API -")

    def open(self, path: str | None = None) -> Response | None:
        target = path or self.path
        with allure.step(f"Открыть страницу {target}"):
            return self.page.goto(target, wait_until="domcontentloaded")


    def click_on_specific_dropdown(self, name: str) -> None:
        self.page.locator(f"//a[@id='basic-nav-dropdown' and contains(., '{name}')]").click()

    def click_on_specific_dropdown_item(self, endpoint: str) -> None:
        self.page.locator(f"//a[@href='{endpoint}']").click()

    def open_in_new_tab(self, link: Locator) -> Page:
        with self.page.expect_popup() as popup:
            link.click()
        return popup.value

    def check_successful_message_exists(self, code: int | None = None) -> None:
        text = "Status: Successfully pushed" if code is None else f"Status: Successfully pushed, code: {code}"
        with allure.step(f"Проверить сообщение «{text}»"):
            successful_message = self.page.get_by_role("button", name=text)
            expect(successful_message).to_be_visible()

    @allure.step("Нажать «PUSH TO API»")
    def click_push_to_api(self) -> None:
        self.push_button.click()

    def click_push_to_api_and_wait_response(self, endpoint_suffix: str) -> Response:
        return self.click_and_wait_response(self.click_push_to_api, endpoint_suffix)

    def click_and_wait_response(self, click_action, endpoint_suffix: str) -> Response:
        def is_expected_response(response: Response) -> bool:
            path = urlparse(response.url).path.rstrip("/")
            return response.request.method == "POST" and path.endswith(endpoint_suffix)

        with self.page.expect_response(is_expected_response) as response_info:
            click_action()
        response = response_info.value
        response.finished()
        self._attach_response(response)
        return response

    @staticmethod
    def _attach_response(response: Response) -> None:
        try:
            body = json.dumps(mask_secrets(response.json()), ensure_ascii=False, indent=2)
            attachment_type = allure.attachment_type.JSON
        except Exception:
            body = response.text()
            attachment_type = allure.attachment_type.TEXT
        allure.attach(body, name=f"Ответ API на запрос страницы: {response.status}", attachment_type=attachment_type)

    def refresh_page(self):
        self.page.reload(wait_until="domcontentloaded")
