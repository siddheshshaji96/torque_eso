from playwright.sync_api import Page
from pages.base_page import BasePage

class DashboardPage(BasePage):
    def __init__(self, page: Page):
        super().__init__(__name__)
        self.page = page

    def go_to_campaigns(self):
        self.logger.info("📋 Navigating to campaigns section...")
        
        self.page.get_by_role("button", name="Channels").click()
        self.page.get_by_role("menuitem", name="Email Campaigns").click(force=True)
        try:
            self.page.wait_for_load_state("domcontentloaded", timeout=15000)
        except Exception:
            pass




    def create_new_campaign(self):
        self.logger.info("➕ Initiating new campaign creation...")
        
        self.page.get_by_role("button", name="Create Campaign").click()
        self.page.get_by_role("button", name="Triggered Email", exact=True).click()
        self.page.get_by_role("button", name="Block-Based Email", exact=True).click()
