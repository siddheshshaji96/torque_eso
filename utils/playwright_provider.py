import time
from playwright.sync_api import sync_playwright
from mapper.language_mapper import LanguageMapper
from pages.dashboard_page import DashboardPage
from pages.popup_dialogs import PopupDialogs
from pages.translation_page import TranslationPage
from pages.vertical_menu import VerticalMenu
from services.login_service import LoginService
from services.web_driver_service import WebDriverService
from services.workflow_service import WorkflowService
from utils.config_manager import get_config
from utils.logger import Logger
from utils.provider import Provider


class PlaywrightProvider(Provider):
    def __init__(self):
        self.config = get_config()
        self.logger = Logger.get_logger(__name__)

    def process(self, data_source):
        with sync_playwright() as playwright:
            wds = WebDriverService(playwright, headless=self.config.headless)
            page = wds.create_page()
            LoginService(page).login()
            translation_page = TranslationPage(page)
            dashboard = DashboardPage(page)
            popup_guard = PopupDialogs(page)
            vertical_menu = VerticalMenu(page)
            language_mapper = LanguageMapper()
            service = WorkflowService(page, data_source, language_mapper, translation_page, popup_guard, dashboard,
                                      vertical_menu)

            try:
                popup_guard.close_popups()
                for data in data_source:
                    ##
                    if data.master_template.isdigit():
                        campaign_id = int(data.master_template)  # to adapt in csv parser
                        self.logger.info(f"🚀 Opening master campaign with ID: {campaign_id}")
                        master_campaign = service.go_to_master_campaign(campaign_id)
                    else:
                        self.logger.info(f"🚀 Opening master campaign with name: {data.master_template}")
                        master_campaign = service.open_master_campaign(data.master_template)

                    if not master_campaign:
                        self.logger.error(f"❌ Master campaign not found")
                        continue

                    service.translate_campaign(data, master_campaign)

            except Exception as e:
                self.logger.error(f"❌ An error occurred: {e}")
                wds.capture_screenshot(page, path=f"logs/error_{time.strftime('%Y%m%d_%H%M%S')}.png")
            finally:
                self.logger.info("🔒 Closing browser...")
                wds.close()

