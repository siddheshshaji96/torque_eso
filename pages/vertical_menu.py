from playwright.sync_api import Page, TimeoutError as PlaywrightTimeoutError
from utils.logger import Logger

class VerticalMenu:
    def __init__(self, page: Page):
        self.page = page
        self.logger = Logger.get_logger(__name__)

    def select_item_from_menu(self, menu_name: str):
        self.logger.info(f"📂 Selecting menu item: {menu_name}")
        target_hash = f"#{menu_name}"
        self.page.evaluate("(hash) => { window.location.hash = hash; }", target_hash)

        try:
            self.page.wait_for_function(
                "(expected) => window.location.hash === expected",
                arg=target_hash,
                timeout=5000,
            )
        except PlaywrightTimeoutError:
            self.logger.warning(f"⚠️ Menu hash was not applied in time: {target_hash}")

        # Wait for a stable landmark in the selected tab to avoid interacting with hidden UI.
        wait_selector_by_menu = {
            "locales": "cb-multilanguage-locale-selector div[role='button']",
            "email-basics": "#subject-line-input",
            "blocks": "vce-iframe iframe",
        }
        selector = wait_selector_by_menu.get(menu_name)
        if selector:
            try:
                self.page.locator(selector).first.wait_for(state="visible", timeout=15000)
            except PlaywrightTimeoutError:
                self.logger.warning(f"⚠️ Menu content did not become visible for: {menu_name}")
        
