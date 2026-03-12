from datetime import datetime
import inspect
import re
from typing import Optional

from playwright.sync_api import Page, expect
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError

from mapper.language_mapper import LanguageMapper
from model.locale import Locale
from model.locale_content import LocaleContent
from pages.base_page import BasePage
from pages.content_editor import ContentEditor


class CampaignPage(BasePage):
    def __init__(
        self,
        page: Page,
        languageMapper: LanguageMapper,
        campaign_id: str = None,
        master_campaign_id: int = None,
        locale: str = None,
        delivery_id: str = None,
    ):
        super().__init__(
            class_name=__name__,
            campaign_id=campaign_id,
            master_campaign_id=master_campaign_id,
            locale=locale,
            delivery_id=delivery_id,
        )
        self.page = page
        self.editor = ContentEditor(self.page)
        self.languageMapper = languageMapper

    # ----------------------------
    # Robust interaction helpers
    # ----------------------------
    def _scroll_wait_click(
        self,
        locator,
        timeout: int = 15000,
        force_fallback: bool = True,
        stable_visible_timeout: int = 15000,
    ):
        """
        Reliable click helper for flaky UI:
        - wait attached
        - scroll into view
        - wait visible + enabled
        - click (fallback to force)
        """
        locator.wait_for(state="attached", timeout=timeout)

        try:
            locator.scroll_into_view_if_needed(timeout=5000)
        except Exception:
            pass

        expect(locator).to_be_visible(timeout=stable_visible_timeout)
        expect(locator).to_be_enabled(timeout=stable_visible_timeout)

        try:
            locator.click(timeout=timeout)
            return
        except PlaywrightTimeoutError:
            if not force_fallback:
                raise

        # trial click helps detect obstructions; if it fails, force click is last resort
        try:
            locator.click(timeout=timeout, trial=True)
            locator.click(timeout=timeout)
        except Exception:
            locator.click(timeout=timeout, force=True)

    def _debug_locator_state(self, locator, name: str):
        try:
            box = locator.bounding_box()
        except Exception:
            box = None
        try:
            visible = locator.is_visible()
        except Exception:
            visible = None
        try:
            enabled = locator.is_enabled()
        except Exception:
            enabled = None

        self.logger.info(
            f"[debug] {name}: box={box} visible={visible} enabled={enabled} "
            f"aria-disabled={locator.get_attribute('aria-disabled')} "
            f"aria-expanded={locator.get_attribute('aria-expanded')}"
        )

    # ----------------------------
    # Page actions
    # ----------------------------
    def create_campaign_from_template(self, template_name: str):
        """
        Creates a new campaign using a specified template.
        """
        self.logger.info(f"🆕 Creating campaign using template: {template_name}")

        search = self.page.get_by_role("textbox", name="Search")
        search.wait_for(state="visible", timeout=15000)
        search.fill(template_name)

        btn = self.page.get_by_role("button", name="Create Campaign").first
        self._scroll_wait_click(btn)

    def configure_email_settings(self, data: LocaleContent):
        """
        Configures the email settings for the campaign page.
        Sets campaign name + selects automation radio + saves.
        """
        success = True
        reason = None
        self.logger.info("⚙️ attempting to configuring email settings...")

        input_locator = self.page.locator("input#camp_name")
        try:
            input_locator.wait_for(state="visible", timeout=15000)

            ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S %f")
            email_name = f"{data.delivery_id} | {ts}"

            input_locator.click()
            input_locator.press("ControlOrMeta+a")
            input_locator.type(email_name)

            automation_radio = self.page.get_by_role("radio", name=re.compile(".*Automation.*"))
            self._scroll_wait_click(automation_radio)

            save_btn = self.page.get_by_role("button", name="Save")
            with self.page.expect_response(lambda r: "campaignmanager" in r.url, timeout=30000):
                self._scroll_wait_click(save_btn)

            # re-check saved value
            input_locator.wait_for(state="visible", timeout=10000)
            saved_value = input_locator.input_value()
            if saved_value != email_name:
                raise RuntimeError(f"Value not saved! Expected '{email_name}', got '{saved_value}'")

        except Exception as e:
            self.logger.warning(f"⚠️ [{self.campaign_id}] something went wrong: {e}")
            success = False
            reason = str(e)
        finally:
            self.save_block_status(
                block=inspect.currentframe().f_code.co_name,
                status=success,
                reason=reason,
            )

    def finish_editing(self):
        """
        Completes the editing process for the current campaign.
        """
        self.logger.info(f"✅ [{self.campaign_id}] attempting to finishing editing...")

        success = True
        reason = None

        try:
            button = self.page.get_by_role("button", name="Finish Editing")
            expect(button).to_be_enabled(timeout=15000)
            self._scroll_wait_click(button, timeout=15000)

            # After clicking, it should disable while processing
            expect(button).to_be_disabled(timeout=30000)

        except Exception as e:
            self.logger.warning(f"⚠️ [{self.campaign_id}] something went wrong: {e}")
            success = False
            reason = str(e)
        finally:
            self.save_block_status(
                block=inspect.currentframe().f_code.co_name,
                status=success,
                reason=reason,
            )

    def save_as_draft(self, saving_block: str = None):
        """
        Saves the editing process for the current campaign as draft.
        """
        self.logger.info(f"✅ [{self.campaign_id}] attempting to save as draft...")

        success = True
        reason = None

        try:
            button = self.page.get_by_role("button", name="Save as Draft")
            expect(button).to_be_enabled(timeout=15000)

            with self.page.expect_response("**/draft", timeout=30000):
                self._scroll_wait_click(button, timeout=15000)

            expect(button).to_be_disabled(timeout=30000)

        except Exception as e:
            self.logger.warning(f"⚠️ [{self.campaign_id}] no changes were made: {e}")
            success = False
            reason = str(e)
        finally:
            self.save_block_status(
                block=inspect.currentframe().f_code.co_name,
                status=success,
                reason=reason,
            )

    # ----------------------------
    # Locale / language selection
    # ----------------------------
    def select_language_version(self, locale_content: LocaleContent, iframe_selector: Optional[str] = None) -> bool:
        """
        Opens the locale dropdown and selects the locale option.
        Fixes flakiness where Playwright resolves the locator but it isn't visible.

        If the locale selector lives inside an iframe, pass iframe_selector.
        Example: iframe_selector="iframe[name='editor']" (adjust to your app)
        """
        ctx = self.page if not iframe_selector else self.page.frame_locator(iframe_selector)

        # NOTE: keep selector narrow & stable
        dropdown_btn = ctx.locator("cb-multilanguage-locale-selector div[role='button']").first

        try:
            # sometimes the component exists but is hidden by a collapsed panel
            # so we make the click robust
            dropdown_btn.wait_for(state="attached", timeout=15000)

            # log state before click (useful when it fails)
            self._debug_locator_state(dropdown_btn, "locale_dropdown_button")

            self._scroll_wait_click(dropdown_btn, timeout=15000, stable_visible_timeout=20000)

            # Build option pattern safely
            pattern = re.compile(
                rf"{re.escape(locale_content.locale.language_name)}.*{re.escape(locale_content.locale.country_name)}",
                re.IGNORECASE,
            )

            option = ctx.get_by_role("option", name=pattern)

            option.wait_for(state="visible", timeout=40000)
            self._scroll_wait_click(option, timeout=20000, force_fallback=True)
            return True

        except Exception as e:
            self.logger.warning(
                f"⚠️ [{self.campaign_id}] unable to select language [{locale_content.locale.locale_code}]: {e}"
            )
            return False

    def create_language_version(self, data: LocaleContent) -> bool:
        """
        Finds the Master row and creates a copy for the given locale.
        """
        try:
            rows = self.page.locator(
                'tr.e-datagrid__row:has(td.e-table__col span.text-color-shade:text("Master"))'
            )

            if rows.count() == 1:
                self.logger.info(f"Master Language found, adding language copy: {data.locale.locale_code}")
                self._scroll_wait_click(rows.nth(0).get_by_label("Copy"), timeout=20000)

                self.click_button("Select language")
                if self.select_from_searchbox(data.locale.locale_code):
                    self.submit_copy()
                    self.save_as_draft()
                    return True

        except Exception as e:
            self.logger.warning(f"⚠️ [{self.campaign_id}] unable to create language version [{data.locale.locale_code}]: {e}")

        return False

    def configure_email_basics(self, data: LocaleContent) -> bool:
        """
        Configures basic email settings (subject, sender, preheader).
        """
        self.logger.info(f"⚙️ [{self.campaign_id}] attempting to configuring email basics...")

        success = True
        reason = None

        try:
            self.editor.edit_textbox_by_element("#subject-line-input", data.subject)
            self.editor.edit_textbox_by_element("#from-name-input", data.sender)
            self.editor.edit_textarea_by_element("cb-preheader textarea.e-input-textarea", data.preheader)
            self.page.keyboard.press("Tab")
        except Exception as e:
            self.logger.warning(f"⚠️ [{self.campaign_id}] something went wrong: {e}")
            success = False
            reason = str(e)
        finally:
            self.save_block_status(
                block=inspect.currentframe().f_code.co_name,
                status=success,
                reason=reason,
            )

        return success

    def update_content_blocks(self, data: LocaleContent):
        """
        Updates all configured content blocks using ContentEditor.
        (Removed duplicate definition; single source of truth.)
        """
        self.logger.info(f"⚙️ [{self.campaign_id}] attempting to configuring content blocks...")
        success = True
        reason = None
        try:
            for content_block in data.blocks:
                self.editor.edit_content_block(content_block)
        except Exception as e:
            self.logger.warning(f"⚠️ [{self.campaign_id}] something went wrong: {e}")
            success = False
            reason = str(e)
        finally:
            self.save_block_status(
                block=inspect.currentframe().f_code.co_name,
                status=success,
                reason=reason,
            )

    def configure_locale(self, data: LocaleContent):
        """
        Ensures master locale row is set as desired by copying locale, changing master,
        and deleting the previous non-master row.
        """
        self.logger.info(f"🌐 [{self.campaign_id}] attempting to configuring locales...")

        success = True
        reason = None

        try:
            master = self.is_master_row_present(data.locale.locale_code)
            if not master:
                self.click_button("Copy")
                self.click_button("Select language")
                self.select_from_searchbox(data.locale.locale_code)
                self.submit_copy()
                self.change_master_language(data.locale)
                self.delete_item()

        except Exception as e:
            self.logger.warning(f"⚠️ [{self.campaign_id}] something went wrong: {e}")
            success = False
            reason = str(e)
        finally:
            self.save_block_status(
                block=inspect.currentframe().f_code.co_name,
                status=success,
                reason=reason,
            )

    # ----------------------------
    # Small UI utilities
    # ----------------------------
    def click_button(self, name: str, role: str = "button", exact: bool = False, force: bool = True):
        btn = self.page.get_by_role(role, name=name, exact=exact)
        # prefer robust click; fall back to direct click if needed
        try:
            self._scroll_wait_click(btn, timeout=15000, force_fallback=force)
        except Exception:
            btn.click(force=force)

    def select_from_searchbox(self, value: str) -> bool:
        search = self.page.get_by_role("searchbox", name="Search to filter results")
        search.wait_for(state="visible", timeout=15000)
        search.fill(value)

        option = self.page.get_by_role("option", name=value)
        try:
            option.wait_for(state="visible", timeout=10000)
        except PlaywrightTimeoutError:
            self.logger.info(f"Language not found: {value}")
            return False

        if option.get_attribute("aria-selected") != "true":
            self._scroll_wait_click(option, timeout=15000)
            return True

        return False

    def submit_copy(self):
        self.page.locator("div", has_text="Making copy from").first.click(force=True)
        self.page.locator("button[type='submit']:has-text('Copy')").click(force=True)

    def change_master_language(self, locale: Locale):
        self.page.get_by_role("button", name="Change Master Language").click()
        self.page.get_by_role("button", name=re.compile(r"English", re.I)).filter(has_not_text="master").click()
        self.page.locator("button[type='button']").filter(has_text=f"{locale.country_name}").click()

        dialog = self.page.locator("div.e-dialog__container")
        ok_button = dialog.locator('button.e-btn-primary:has-text("OK")')
        expect(ok_button).to_be_enabled(timeout=15000)
        ok_button.click()

    def delete_item(self):
        row_locator = (
            self.page.locator("tr.e-datagrid__row")
            .filter(has_text=re.compile(r"English", re.I))
            .filter(has_not_text="Master")
        )

        delete_btn = row_locator.locator(
            'button[aria-label="Delete"] >> e-icon[icon="trash"]:not([disabled="true"])'
        )
        self._scroll_wait_click(delete_btn, timeout=20000)

        dialog = self.page.locator('div.e-dialog.e-dialog-visible:has(span.e-dialog__title:text("Are you sure?"))')
        confirm_delete = dialog.locator('button.e-btn-primary:has-text("Delete")')
        expect(confirm_delete).to_be_enabled(timeout=15000)
        confirm_delete.click()

    def is_language_version_present(self, locale_code: str) -> bool:
        row = self.page.locator(
            f'tr.e-datagrid__row:has(td.e-table__col:text("{locale_code}"))'
        )
        try:
            row.wait_for(state="visible", timeout=1000)
            return row.count() > 0
        except PlaywrightTimeoutError:
            return False

    def is_master_row_present(self, locale_code: str) -> bool:
        row = self.page.locator(
            f'tr.e-datagrid__row'
            f':has(td.e-table__col:text("{locale_code}"))'
            f':has(td.e-table__col span.text-color-shade:text("Master"))'
        )
        return row.count() > 0
