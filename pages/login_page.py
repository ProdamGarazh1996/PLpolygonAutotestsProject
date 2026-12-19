from playwright.sync_api import Dialog, Page, expect

from pages.base_page import BasePage


class LoginPage(BasePage):
    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.email = page.locator('input[name="email"]')
        self.password = page.locator('input[name="password"]')
        self.submit = page.get_by_role("button", name="GO", exact=True)

    def login(self, username: str, password: str) -> None:
        if not username or not password:
            raise ValueError("Укажите USER_LOGIN и USER_PASSWORD для входа на стенд")

        self.open()
        expect(self.email).to_be_editable()
        self.email.fill(username)
        self.password.fill(password)

        self.page.once("dialog", Dialog.dismiss)
        with self.page.expect_event("dialog") as confirmation:
            self.submit.click()

        dialog = confirmation.value
        assert dialog.message == "Successful authorization", dialog.message
