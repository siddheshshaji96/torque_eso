import threading

from playwright.sync_api import Page

from model.content_block import ContentBlock
from utils.logger import Logger

threading.current_thread().pydev_do_not_trace = True


class ContentEditor:
    def __init__(self, page: Page):
        self.page = page
        self.logger = Logger.get_logger(__name__)


    def edit_text_in_frame_by_element(self, ele: str, new_text: str):
        """
        Edits the text of a specified element within an iframe-based editor.

        Args:
            ele (str): The selector for the target element inside the iframe whose text should be edited.
            new_text (str): The new text to input into the target element.

        Steps:
            1. Locates the iframe and brings the editor into focus by hovering and clicking on the editor container.
            2. Finds the target element using the provided selector, selects all existing text, and replaces it with the new text.
            3. Optionally removes focus from the editor by pressing the Tab key.

        Note:
            Adjust the editor container selector if the structure of the iframe changes.
        """
        frame = self.page.frame_locator("vce-iframe iframe")

        # First bring the editor into focus/hover
        editor_container = frame.locator("body")  # adjust selector if needed
        editor_container.hover()                  # simulate mouse hover
        editor_container.click(force=True)                  # optional: focus editor

        # Now interact with the dynamic element
        target = frame.locator(ele)
        target.click(force=True)  # Ensure the element is focused
        target.press("ControlOrMeta+a")
        target.fill(new_text)

        # Lose focus
        self.page.keyboard.press("Tab")


    def edit_text_in_frame(self, old_text: str, new_text: str):
        """
        Edits text within an iframe by locating the specified old text and replacing it with new text.

        Args:
            old_text (str): The text to be found and replaced within the iframe.
            new_text (str): The new text to replace the old text with.

        Raises:
            Exception: If the iframe is not yet loaded.

        Steps:
            1. Locates the iframe using the selector "vce-iframe iframe".
            2. Finds the element containing `old_text` and clicks it.
            3. Selects all text in the element and fills it with `new_text`.
            4. Presses "Tab" to move focus away from the edited element.
        """

        frame = self.page.frame_locator("vce-iframe iframe")

        if frame is None:
            raise Exception("Iframe not yet loaded")

        frame.get_by_text(old_text).click()

        frame.get_by_text(old_text).press("ControlOrMeta+a")
        frame.get_by_text(old_text).fill(new_text)
        self.page.keyboard.press("Tab")  # lose focus



    def edit_textbox_by_element(self, ele: str, new_text: str):
        """
        Edits the text of a textbox element identified by a selector.

        Args:
            ele (str): The selector or locator string used to identify the element containing the textbox.
            new_text (str): The new text to fill into the textbox.

        Raises:
            playwright.sync_api.Error: If the element or textbox cannot be found or interacted with.

        Example:
            edit_textbox_by_element("#username-container", "new_username")
        """
        self.page.locator(ele).get_by_role("textbox").press("ControlOrMeta+a")
        self.page.locator(ele).get_by_role("textbox").fill(new_text)
        self.page.keyboard.press("Tab")


    def edit_textarea_by_element(self, ele: str, new_text: str):
        """
        Edits the text of a textbox element identified by a selector.

        Args:
            ele (str): The selector or locator string used to identify the element containing the textbox.
            new_text (str): The new text to fill into the textbox.

        Raises:
            playwright.sync_api.Error: If the element or textbox cannot be found or interacted with.

        Example:
            edit_textbox_by_element("#username-container", "new_username")
        """
        self.page.locator(ele).press("ControlOrMeta+a")
        self.page.locator(ele).type(new_text)
        self.page.keyboard.press("Tab")



    def edit_content_block(self, content_block: ContentBlock):
        """
        find and update content block
        """
        frame =  self.page.locator("vce-iframe iframe").content_frame
        selector = f'[e-block-id="{content_block.block_id}"][e-editable="{content_block.block_ref}"]' \
            if content_block.block_ref \
            else f'[e-block-id="{content_block.block_id}"]'
        blocks = frame.locator(selector)
        count = blocks.count()
        if not blocks or count == 0:
            self.logger.warning(f"Content block {content_block.block_id} not found")
            return

        for i in range(count):
            self.logger.info(
            f"Updating content block: {content_block.block_id}")
            blocks.nth(i).hover(force=True)
            blocks.nth(i).click(force=True)
            blocks.nth(i).press("ControlOrMeta+a")
            blocks.nth(i).evaluate("(el, html) => el.innerHTML = html", content_block.content)
        self.page.keyboard.press("Tab")
