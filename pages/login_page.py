import time

from playwright.sync_api import Page
from dotenv import load_dotenv
from pages.base_page import BasePage
from utils.config_manager import get_config, Credentials

load_dotenv()

class LoginPage(BasePage):
    def __init__(self, page: Page):
        super().__init__(__name__)
        self.page = page
        self.credentials = Credentials.from_env()
        self.login_url = get_config().login_url
        self.home_url = get_config().base_url

    def _resolve_account_name(self) -> str:
        # Keep compatibility with existing setup while avoiding `fill(None)` runtime errors.
        account_name = (self.credentials.sandbox or "").strip() or "bmw_eso_int"
        if not account_name:
            raise ValueError("Missing account name. Set SANDBOX in environment or .env.")
        return account_name

    def login(self):
        # Use configurable base URL
        self.logger.info("🔐 Logging into the application...")
        self.page.goto(self.login_url)

        # switch UI language to english
        self.switch_to_english()
        account_name = self._resolve_account_name()

        if get_config().sso_enabled:
            self.page.get_by_role("textbox", name="Account Name").fill(account_name)
            self.page.get_by_role("button", name="Continue").click()
            self.logger.warning(f"SSO enabled, please continue with login in the browser..")
            time.sleep(20)

        else:
            self.page.get_by_role("textbox", name="Account Name").fill(account_name)
            self.page.get_by_role("button", name="Continue").click()
            self.page.get_by_role("textbox", name="Username").fill(self.credentials.username)
            self.page.get_by_role("textbox", name="Password").fill(self.credentials.password)
            self.page.get_by_role("button", name="Login").click()

            # Handle "Click here" redirect if already logged in

            locator = self.page.get_by_role("link", name="Click here")
            try:
               locator.wait_for(state="visible", timeout=3000)  # wait up to 3s
               locator.click()
               self.logger.info("🔗 Already logged-in, 'Click here' link found and clicked.")
            except:
               self.logger.info("🔗 'Click here' link not found, assuming fresh login.")

            self.logger.info(f"✅ Login successful")

    def switch_to_english(self):
        self.page.locator("e-dropdown-handler").click()
        self.page.locator("button.e-dropdown__item[onclick*=\"SetCookie('login_language','en'\" ]").click()
