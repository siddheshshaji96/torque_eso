from playwright.sync_api import Playwright
from playwright._impl._page import Page

class WebDriverService:
    """Factory for creating WebDriver instances."""

    def __init__(self, playwright: Playwright, headless: bool = False):
        self.browser = playwright.chromium.launch(headless=headless)
        self.context = self.browser.new_context()

    def create_page(self) -> Page:
        return self.context.new_page()
    
    def close(self):
        self.context.close()
        self.browser.close()

    def capture_screenshot(self, page: Page, path:str):
        try:
            if page and not page.is_closed():
                page.screenshot(path=path)
        except Exception:
            # Best-effort diagnostics only; never mask original error.
            pass
