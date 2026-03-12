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

            def _extract_id_from_href(href: str):
                if not href:
                    return None
                for key in ["camp_id", "id"]:
                    value = ParameterExtractor.extract_param(href, key)
                    if value:
                        return value
                return None

            def _click_direct_edit(scope, timeout_ms: int = 500):
                # Prefer the real campaign editor link, not translation actions.
                for locator in [
                    scope.locator("a[aria-label='Edit'][href*='action=content'][href*='camp_id']"),
                    scope.locator("a[href*='action=content'][href*='camp_id']"),
                    scope.get_by_role("link", name="Edit", exact=True),
                    scope.locator("a[aria-label='Edit']"),
                    scope.locator("button[aria-label='Edit']"),
                ]:
                    try:
                        count = min(locator.count(), 5)
                    except Exception:
                        count = 0
                    for i in range(count):
                        try:
                            target = locator.nth(i)
                            label = (
                                target.get_attribute("aria-label")
                                or target.get_attribute("title")
                                or target.inner_text()
                                or ""
                            ).strip().lower()
                            href = target.get_attribute("href") or ""
                            if "translation" in label:
                                continue
                            # If href is present, require campaign content edit URL.
                            if href and ("action=content" not in href or "camp_id=" not in href):
                                continue
                            try:
                                target.click(timeout=timeout_ms)
                            except Exception:
                                target.click(timeout=timeout_ms, force=True)
                            return target
                        except Exception:
                            continue
                return None

            def _click_edit_in_row(row_locator, timeout_ms: int = 300):
                # New UI shows row actions on hover; keep attempts short to avoid long hangs.
                try:
                    row_locator.scroll_into_view_if_needed(timeout=timeout_ms)
                except Exception:
                    pass
                try:
                    row_locator.hover(timeout=timeout_ms)
                except Exception:
                    pass
                for cell in [row_locator.locator("td").first, row_locator.locator("[role='gridcell']").first]:
                    try:
                        cell.hover(timeout=timeout_ms)
                    except Exception:
                        pass

                clicked = _click_direct_edit(row_locator, timeout_ms=timeout_ms)
                if clicked:
                    popup_guard.close_popups()
                    return clicked

                # Some UI variants require opening a row action menu first.
                for menu_btn in [
                    row_locator.locator("button[aria-haspopup='menu']"),
                    row_locator.locator("button[aria-label*='More']"),
                    row_locator.locator("button[aria-label*='Action']"),
                    row_locator.locator("button[aria-label*='Options']"),
                ]:
                    try:
                        if menu_btn.count() == 0:
                            continue
                        menu_btn.first.click(timeout=timeout_ms, force=True)
                        menu_edit = self.page.get_by_role("menuitem", name="Edit", exact=True)
                        if menu_edit.count() > 0:
                            menu_edit.first.click(timeout=timeout_ms, force=True)
                            popup_guard.close_popups()
                            return menu_edit.first
                    except Exception:
                        continue

                # IMPORTANT: target only exact "Edit", never "Edit Translations".
                for locator in [
                    row_locator.get_by_role("link", name="Edit", exact=True),
                    row_locator.get_by_role("button", name="Edit", exact=True),
                    row_locator.locator("a[aria-label='Edit'], button[aria-label='Edit']"),
                    row_locator.locator("[title='Edit']"),
                    row_locator.locator("[data-testid='edit']"),
                ]:
                    try:
                        if locator.count() == 0:
                            continue
                        target = locator.first
                        target.wait_for(state="visible", timeout=timeout_ms)
                        # Skip translation edit actions explicitly.
                        label = (
                            target.get_attribute("aria-label")
                            or target.get_attribute("title")
                            or target.inner_text()
                            or ""
                        ).strip().lower()
                        if "translation" in label:
                            continue
                        try:
                            target.click(timeout=timeout_ms)
                        except Exception:
                            target.click(timeout=timeout_ms, force=True)
                        # Best effort to clear overlays that may immediately re-appear.
                        popup_guard.close_popups()
                        return locator.first
                    except Exception:
                        continue
                return None

            dashboard.go_to_campaigns()
            popup_guard.close_popups()
            try:
                # Wait until campaign table rows are not just skeleton placeholders.
                self.page.wait_for_selector("tr.e-datagrid__row, div.e-datagrid__row, [role='row']", timeout=12000)
                self.page.wait_for_function(
                    """
                    () => {
                        const rows = Array.from(document.querySelectorAll("tr.e-datagrid__row, div.e-datagrid__row, [role='row']"));
                        if (rows.length === 0) return false;
                        return rows.some((r) => (r.textContent || "").trim().length > 0);
                    }
                    """,
                    timeout=4000,
                )
            except Exception:
                pass

            # Prefer campaign table search input; fallback to generic search-like input.
            search = self.page.get_by_role("searchbox", name="Search")
            if search.count() == 0 or not search.first.is_visible():
                search = self.page.get_by_role("textbox", name="Search")
            if search.count() == 0 or not search.first.is_visible():
                search = self.page.locator(
                    "input[type='search'], input[placeholder*='Search'], input[aria-label*='Search']"
                ).first
            search.wait_for(state="visible", timeout=12000)
            search.fill(campaign_name)
            search.press("Enter")
            self.logger.info(f"Search submitted for campaign '{campaign_name}'")

            # Try showing more rows to avoid missing items hidden by pagination.
            try:
                self.page.get_by_role("button", name=re.compile(r"^(10|25|50|100)$")).first.click(timeout=700)
                self.page.get_by_role("option", name="100").first.click(timeout=700)
            except Exception:
                pass

            # Allow table filter to settle.
            try:
                self.page.wait_for_timeout(800)
            except Exception:
                pass

            popup_guard.close_popups()
            self.logger.info("Trying direct edit action from filtered results")
            clicked = _click_direct_edit(self.page, timeout_ms=600)
            if clicked:
                try:
                    self.page.wait_for_load_state("domcontentloaded", timeout=12000)
                except Exception:
                    pass
                campaign_id = None
                try:
                    campaign_id = _extract_id_from_href(clicked.get_attribute("href"))
                except Exception:
                    pass
                if not campaign_id:
                    campaign_id = ParameterExtractor.extract_param(self.page.url, "id")
                return Campaign(id=campaign_id, name=campaign_name)

            row_candidates = None
            matched_count = 0
            for candidate in [
                self.page.locator("tr.e-datagrid__row").filter(has_text=campaign_name),
                self.page.locator("div.e-datagrid__row").filter(has_text=campaign_name),
                self.page.get_by_role("row", name=re.compile(re.escape(campaign_name), re.IGNORECASE)),
            ]:
                try:
                    count = candidate.count()
                    if count > 0:
                        row_candidates = candidate
                        matched_count = min(count, 8)
                        break
                except Exception:
                    continue

            if matched_count > 0 and row_candidates:
                self.logger.info(f"Matched campaign row candidates: {matched_count}")
                for idx in range(matched_count):
                    row = row_candidates.nth(idx)
                    text = campaign_name
                    try:
                        row_text = (row.text_content() or "").strip()
                        if row_text:
                            text = " ".join(row_text.split())
                    except Exception:
                        pass

                    campaign_id = None
                    hidden_td = row.locator("td.e-table__col.e-hidden").first
                    try:
                        if hidden_td.count() > 0:
                            campaign_id = (hidden_td.text_content() or "").strip()
                    except Exception:
                        pass

                    clicked_locator = _click_edit_in_row(row)
                    if clicked_locator:
                        if not campaign_id:
                            try:
                                href = clicked_locator.get_attribute("href")
                                if href:
                                    campaign_id = _extract_id_from_href(href)
                            except Exception:
                                pass
                        if not campaign_id:
                            try:
                                self.page.wait_for_load_state("domcontentloaded", timeout=12000)
                            except Exception:
                                pass
                            campaign_id = ParameterExtractor.extract_param(self.page.url, "id")
                        return Campaign(id=campaign_id, name=text)

            # Fast fallback: go straight to hover scan when row text isn't accessible in current UI.
            sample_names = []
            try:
                sample_names = self.page.locator("tr.e-datagrid__row, div.e-datagrid__row, [role='row']").evaluate_all(
                    """
                    (rows) => rows
                        .slice(0, 5)
                        .map((r) => ((r.textContent || '').replace(/\\s+/g, ' ').trim()))
                    """
                )
            except Exception:
                pass
            self.logger.warning(
                f"No campaign rows matched '{campaign_name}'. Visible sample rows: {sample_names}"
            )

            scan_rows = self.page.locator("tr.e-datagrid__row, div.e-datagrid__row")
            scan_total = scan_rows.count()
            if scan_total == 0:
                scan_rows = self.page.locator("[role='row']")
                scan_total = scan_rows.count()
            scan_limit = min(scan_total, 10)
            self.logger.info(f"Starting hover+edit fallback across {scan_limit} rows")
            for i in range(scan_limit):
                row = scan_rows.nth(i)
                clicked_locator = _click_edit_in_row(row)
                if clicked_locator:
                    self.logger.warning(
                        f"Falling back to first editable row after search for '{campaign_name}'."
                    )
                    try:
                        self.page.wait_for_load_state("domcontentloaded", timeout=12000)
                    except Exception:
                        pass
                    opened_id = ParameterExtractor.extract_param(self.page.url, "id")
                    return Campaign(id=opened_id, name=campaign_name)

            self.logger.warning(
                f"No editable row found after search fallback. Rows scanned: {scan_limit}"
            )
            return None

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
