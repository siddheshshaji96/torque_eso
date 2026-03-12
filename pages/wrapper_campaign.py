from playwright.sync_api import Page
from model.locale_content import LocaleContent
from pages.campaign_page import CampaignPage
from pages.popup_dialogs import PopupDialogs
from pages.vertical_menu import VerticalMenu


class WrapperCampaign:
    def __init__(self, page: Page, campaign:CampaignPage, menu:VerticalMenu,popup_guard:PopupDialogs, content: LocaleContent):
        self.page = page
        self.campaign = campaign
        self.menu = menu
        self.popup_guard = popup_guard
        self.content = content


    def workflow(self):
        # Close any popups that may have appeared
        self.popup_guard.close_popups()

        # Switch to locales
        #self.menu.select_item_from_menu("locales")

        # Configure locales for given language
        #success = self.campaign.configure_locale(self.content)

        # Finish editing and save the campaign
        # if success:
        #     self.campaign.save_as_draft()

        # Switch to email basics
        self.menu.select_item_from_menu("email-basics")

        # Configure email basics for given language
        self.campaign.configure_email_basics(self.content)

        # Finish editing and save the campaign
        #self.campaign.save_as_draft()

        # Switch to content blocks
        self.menu.select_item_from_menu("blocks")

        # Configure content blocks for given language
        self.campaign.update_content_blocks(self.content)

        # Finish editing and save the campaign
        self.campaign.save_as_draft()

        # with self.page.expect_navigation():
        #     # Switch to email settings tab
        #     self.page.get_by_role("button", name="Email Settings").click()
        #
        # # Close any popups that may have appeared
        # self.popup_guard.close_popups()

        #self.campaign.configure_email_settings(self.content)
