import re
from typing import List
from mapper.language_mapper import LanguageMapper
from model.campaign import Campaign
from model.csv_data import CSVData
from model.locale_content import LocaleContent
from pages.campaign_page import CampaignPage
from pages.dashboard_page import DashboardPage
from pages.popup_dialogs import PopupDialogs
from pages.translation_page import TranslationPage
from pages.vertical_menu import VerticalMenu
from pages.wrapper_campaign import WrapperCampaign
from repository.event_repository import EventRepository
from utils.config_manager import get_config
from utils.logger import Logger
from utils.parameter_extractor import ParameterExtractor
from utils.progress import Progress


class WorkflowService:
    def __init__(self, page, data_source: List[CSVData], language_mapper: LanguageMapper, translation_page: TranslationPage, popup_guard: PopupDialogs, dashboard: DashboardPage, vertical_menu: VerticalMenu):
        self.page = page
        self.data_source = data_source
        self.logger = Logger.get_logger(__name__)
        self.language_mapper = language_mapper
        self.repository = EventRepository()
        self.translation_page = translation_page
        self.popup_guard = popup_guard
        self.dashboard = dashboard
        self.vertical_menu = vertical_menu
        self.config = get_config()

    def go_to_master_campaign(self, campaign_id: int):
        self.logger.info(f"🔄 Navigating to the master campaign")
        if campaign_id:
            campaign_url= get_config().campaign_page_url
            if not campaign_url:
                raise Exception("❌ Campaign page URL not found in configuration")
            session_id = ParameterExtractor.extract_param(self.page.url, "session_id")
            base_url = self.config.base_url
            campaign_url = campaign_url.format(session_id, campaign_id)
            self.page.goto(f"{base_url}{campaign_url}")
            notification = self.page.locator("div.e-fixed_notification_container e-notification-content")
            if notification.is_visible():
                # campaign not found
                return None
            return Campaign(id=campaign_id)
        return None

    def open_master_campaign(self, campaign_name: str):
        self.logger.info(f"🔄 Navigating to the master campaign")
        self.popup_guard.close_popups()
        if campaign_name:
            dashboard = DashboardPage(self.page)
            popup_guard = PopupDialogs(self.page)

            dashboard.go_to_campaigns()
            popup_guard.close_popups()

            self.page.get_by_role("searchbox", name="Search").fill(campaign_name)

            self.page.get_by_role("button", name=re.compile(r"^(10|25|50|100)$")).first.click()
            self.page.get_by_role("option", name="100").first.click()

            rows = self.page.locator(f"tr:has(td:has-text('{campaign_name}'))")
            #rows = rows.filter(has_not_text="admin")  # <-- negation
            count = rows.count()
            if count == 0:
                # search returned no results
                return None

            for i in range(count):
                text = rows.nth(i).locator("td.e-table__col").nth(1).inner_text().strip()
                if text == campaign_name:
                    hidden_td = rows.nth(i).locator("td.e-table__col.e-hidden").nth(0)
                    campaign_id = hidden_td.inner_text()
                    rows.nth(i).get_by_role("link", name="Edit").click()
                    return Campaign(id=campaign_id, name=campaign_name)

        return None

    def translate_campaign(self, data: CSVData, master_campaign:Campaign):
        #get translations from DB
        campaign = CampaignPage(self.page,
                                self.language_mapper,
                                str(master_campaign.id),
                                master_campaign.id,
                                "en",
                                master_campaign.name)
        for locale_content in data.locale_contents:
            self.popup_guard.close_popups()
            locale_code = locale_content.locale.locale_code if locale_content.locale else locale_content.locale_code
            locale_name = locale_content.locale.language_name if locale_content.locale else locale_code
            self.logger.info(f"Starting processing language version {locale_name} [{locale_code}]")
            self.vertical_menu.select_item_from_menu("locales")

            exists = campaign.is_language_version_present(locale_content.locale.locale_code)
            if exists and not self.config.overwrite_existing_translations:
                self.logger.info(f"Skipping existing language version (overwrite disabled): {locale_content.locale.locale_code}")
                continue

            if not exists:
                # create language version
                created = campaign.create_language_version(locale_content)
                if not created:
                    continue

            self.update_campaign_content(campaign, locale_content)


    def update_campaign_content(self, campaign, locale_content: LocaleContent):
        self.popup_guard.close_popups()
        # switch the language
        self.logger.info(f"Selecting context language, starting content update...")
        selected = campaign.select_language_version(locale_content)
        if not selected:
            locale_code = locale_content.locale.locale_code if locale_content.locale else locale_content.locale_code
            self.logger.warning(f"Skipping content update because locale switch failed: [{locale_code}]")
            return

        # configure content
        wrapper = WrapperCampaign(self.page, campaign, self.vertical_menu,
                                  self.popup_guard, locale_content)
        wrapper.workflow()
        self.logger.info(f"✅ Finished processing language version {locale_content.locale.language_name}")



    def trigger_translations(self, data, master_campaign: Campaign):
        # get already translated languages
        self.logger.info(f"Starting translation...")
        self.translation_page.select_translation()
        rows = self.repository.get_all_translations_by_master_campaign_id(master_campaign.id)
        existing_locales = {row["locale_code"] for row in rows}

        locales = {k: v for k, v in data.locales.items() if k not in existing_locales}
        translated_langs = []

        if len(locales) > 0:
            translated_langs = self.translation_page.add_translations(locales)

        if len(translated_langs) > 0:
            self.logger.info(f"✅ Languages selected for translation: {translated_langs}")
            self.translation_page.request_translation()

        if len(existing_locales) > 0:
            translated_langs = translated_langs + list(existing_locales)

        if not translated_langs:
            return None

        for lang_code in translated_langs:
            self.repository.create_translation(
                master_campaign_id=master_campaign.id,
                locale_code=lang_code,
                status="Requested"
            )
            self.logger.info(f"✅ Inserted translation record for language '{lang_code}' into the database.")

        return translated_langs


    def configure_campaigns(self, master_campaign: Campaign, translated_langs: list, csv_data: CSVData):
        self.logger.info(f"Starting campaigns configuration...")
        max_attempts = self.config.retry_attempts  # Threshold to stop refreshing if no progress attempt = 0
        attempt = 0
        processed = set()
        failed = set()
        skipped = set()
        while attempt < max_attempts:
            if len(processed) >= len(translated_langs):
                break

            self.logger.info(f"🔄 [{master_campaign.name}]-[{master_campaign.id}] Checking translation status... Attempt {attempt + 1} of {max_attempts}")
            Progress.countdown_with_spinner("Waiting before next status check...", self.config.timeouts.refresh_wait)
            self.translation_page.refresh_page()

            translation_rows = self.translation_page.get_translation_rows()

            for row in translation_rows:
                cols = row.query_selector_all("td")
                locale = LanguageMapper.extract_language_country_code(cols[1].inner_text())

                if not locale:
                    self.logger.warning(f"⚠️ Invalid language code: {cols[1].inner_text()}")
                    continue

                code = locale.locale_code
                if not code in skipped and code not in list(item for item in translated_langs):
                    self.logger.info(f"🔄 Skipping editing campaign for the language :'{code}', content is not provided is the csv")
                    skipped.add(code)
                    processed.add(code)
                    continue

                status = cols[2].inner_text().strip()
                if "Failed Translation" in status:
                    processed.add(code)
                    failed.add(code)
                    continue

                if status == "Full Translation" and code not in processed and code not in skipped:
                    self.logger.info(f"🔄 Start editing campaign for the language :'{code}'")
                    locale_content = next((item for item in csv_data.locale_contents if
                                           item is not None and item.locale.locale_code == code.replace("_", "-")), None)
                    if not locale_content:
                        self.logger.error(f"❌ Locale content not found for language: {code}")
                        skipped.add(code)
                        processed.add(code)
                        continue

                    button_handle = cols[3].query_selector('button[aria-label="Open Translated Campaign"]')
                    with self.page.context.expect_page() as new_page_info:
                        button_handle.click()
                        try:
                            new_page = new_page_info.value
                            new_page.wait_for_load_state()

                            # handle account confirmation
                            button = new_page.locator("div[role='listbox'] button[role='option']").first
                            try:
                                button.wait_for(state="visible", timeout=100)
                                button.click()
                                self.logger.info("✅ Login confirmed")
                            except:
                                self.logger.info("🔒 'button not shown, confirmation not needed.")

                            translation_campaign = CampaignPage(new_page,
                                                                self.language_mapper,
                                                                ParameterExtractor.extract_param(new_page.url, 'id'),
                                                                master_campaign.id,
                                                                locale_content.locale_code,
                                                                locale_content.delivery_id)
                            translation_vertical_menu = VerticalMenu(new_page)
                            translation_popup_guard = PopupDialogs(new_page)

                            wrapper = WrapperCampaign(new_page, translation_campaign, translation_vertical_menu,
                                                      translation_popup_guard, locale_content)
                            wrapper.workflow()
                        except Exception as e:
                            self.logger.error(
                                f"❌ An error occurred while processing translation for language '{code}': {e}")

                        self.logger.info(f"✅ Finished configuring campaign for the language: {code}")
                        processed.add(code)

            attempt += 1
            self.page.bring_to_front()
        self.popup_guard.close_popups()
        self.logger.info(f"Campaign {master_campaign.name} finished processing")
        if len(skipped) > 0:
            self.logger.info(f"Campaign {master_campaign.name}, skipped translations: {skipped}")
        if len(failed) > 0:
            self.logger.info(f"Campaign {master_campaign.name}, failed translations: {failed}")
