from playwright.sync_api import Page

from pages.login_page import LoginPage


class LoginService:
    def __init__(self, page: Page):
        self.page = page

    def login(self):
        login = LoginPage(self.page)
        login.login()
