import re
from typing import List, Set
from playwright.sync_api import Page
from mapper.language_mapper import LanguageMapper
from pages.base_page import BasePage
from playwright.sync_api import expect

from pages.vertical_menu import VerticalMenu
from utils.config_manager import get_config


class TranslationPage(BasePage):
    def __init__(self, page: Page):
        super().__init__(__name__)
        self.page = page
        self.vertical_menu = VerticalMenu(self.page)
        self.languageMapper = LanguageMapper()

    def select_translation(self):
        self.logger.info("🌍 Selecting translation locales...")
        self.vertical_menu.select_item_from_menu("/customtab/ai-translation")
        return

    def request_translation(self):
        self.logger.info("✉️ Requesting translation...")
        button = self.page.get_by_role("button", name="Save and Translate")
        expect(button).to_be_enabled()
        button.click()
        expect(button).to_be_disabled()
        self.logger.info(f"Waiting for translation to be triggered")
        expect(button).to_be_enabled(timeout=10000)
        return



    def filter_content_blocks(self, filter_text: List[str]):
        self.logger.info(f"🔍 Filtering content blocks with text: {filter_text}")
        self.page.get_by_role("button", name="Blocks to Translate").click()
        self.logger.info("📄 Configuring content blocks for translation...")
        self.page.get_by_role("button", name="Clear Selection").click()

        for translation_block in filter_text:
            self.page.locator("e-checkbox").filter(has_text=translation_block).locator("div").nth(1).click()

        self.page.get_by_role("button", name="Blocks to Translate").click()


    def add_translations(self, locales: dict) -> List[str]:
        self.page.locator("#profile_id").get_by_role("button").click()
        self.page.get_by_role("option", name=get_config().default_language_profile).click()
        self.page.locator('button.e-tagselector__clear').click()
        self.page.locator('e-multiselect >> div[role="button"]').click()
        translated = []

        for key, locale in locales.items():
            self.logger.info(f"➕ Adding language for translation: {locale.language_name} - {locale.country_name}")
            try:

                pattern = re.compile(f"{locale.language_name}.*{locale.country_name}", re.IGNORECASE)
                option = self.page.get_by_role("option", name=pattern)
                option.click(timeout=200)

                translated.append(key)
            except Exception as e:
                self.logger.warning(f"⚠️ Language '{locale.language_name} - {locale.country_name}' not found in translation profile")

        self.filter_content_blocks(["111_000_PREHEADER", "111_001_HEADER"])
       
        return translated
    

    def refresh_page(self):
        self.logger.info("🔄 Refreshing the page to check translation status...")
        self.page.reload()



    def show_items(self, page_size: int = 100):
        self.logger.info("👁️ Showing all items in the translation page...")
        try:
            self.page.locator('.e-datagrid__page_size e-select .e-selectnew').click()
            self.page.locator(f'.e-actionlist__itemscontainer > button:has-text("{page_size}")').click()
            selected_value_locator = self.page.locator(".e-datagrid__page_size e-select .e-selectnew__value")
            expect(selected_value_locator).to_have_text(str(page_size), timeout=5000)
        except Exception as e:
            self.logger.warning(f"⚠️ Could not set language items per page: {e}")

    def get_translation_rows(self)-> List:
        try:
            self.page.wait_for_selector("table.e-datagrid__table tbody tr.e-datagrid__row", timeout=10000)
            rows = self.page.query_selector_all("table.e-datagrid__table tbody tr.e-datagrid__row")
            return rows
        except:
            return []
    
          