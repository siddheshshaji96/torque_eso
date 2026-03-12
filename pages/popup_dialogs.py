from playwright.sync_api import Page
from utils.logger import Logger

class PopupDialogs:
    def __init__(self, page: Page):
        self.page = page
        self.logger = Logger.get_logger(__name__)

    def close_popups(self):
        """
        Close all known popup types, whether CSS locators or Playwright role-based selectors.
        """
  
        try:
            dialog = self.page.get_by_role("button", name="Close Dialog")
            # wait up to 3 seconds for it to be visible
            dialog.wait_for(state="visible", timeout=3000)
            dialog.click()
            self.logger.info("❌ Closed a pop-up dialog.")
        except:
            # if it doesn't appear, just ignore
            pass


        try:
            dialog = self.page.get_by_role("button", name="Help")
            # wait up to 3 seconds for it to be visible
            dialog.wait_for(state="visible", timeout=3000)
            dialog.press("Escape")
            self.logger.info("❌ Closed a pop-up dialog.")
        except:
            # if it doesn't appear, just ignore
            pass


        try:
            dialog = self.page.get_by_role("button", name="Close")
            # wait up to 3 seconds for it to be visible
            dialog.wait_for(state="visible", timeout=3000)
            dialog.click()
            self.logger.info("❌ Closed a pop-up dialog.")
        except:
            # if it doesn't appear, just ignore
            pass
    
        
        try:
            dialog = self.page.locator("cb-notice e-icon[icon='close']")
            dialog.wait_for(state="visible", timeout=3000)
            dialog.click()
            self.logger.info("❌ Closed a pop-up dialog.")
        except:
            # if it doesn't appear, just ignore
            pass

        try:
            for popup in [
                "cb-triggered-email-senders-notice",
                "cb-campaign-update-pull-notice"
            ]:
                icon = self.page.locator(f"{popup} e-icon").filter(has_text="")
                if icon.is_visible():
                    icon.click()
        except:
            # if it doesn't appear, just ignore
            pass


