from abc import ABC, abstractmethod
from repository.event_repository import EventRepository
from utils.logger import Logger

class BasePage(ABC):
    """Abstract base class for page objects."""
    def __init__(self, class_name: str = __name__, campaign_id: int = None, master_campaign_id: int=None, locale: str = None, delivery_id:str=None):
        self.logger = Logger.get_logger(class_name)
        self.campaign_id = campaign_id
        self.master_campaign_id = master_campaign_id
        self.locale = locale
        self.delivery_id = delivery_id
        self.repo = EventRepository()

        
    def set_campaign_id(self, campaign_id: str):
        """
        Sets the campaign ID for the current instance and logs the action.

        Args:
            campaign_id (str): The campaign ID to be set.
        """
        self.campaign_id = campaign_id
        self.logger.info(f"🏷️ Campaign ID set to: {self.campaign_id}")


    def save_block_status(self, block:str, status:int, reason:str=None):

        rows = self.repo.get_events_by_delivery_id(self.delivery_id)

        match = next((row for row in (rows or []) if row.get("block") == block), None)

        if match:
            self.repo.update_event_status(match.get("id"), 
                new_status=status, 
                reason=reason)
        else:
            self.repo.add_event(campaign_id=self.campaign_id, 
                block=block, 
                master_campaign_id=self.master_campaign_id, 
                locale=self.locale, 
                status=status, 
                reason=reason, 
                delivery_id=self.delivery_id)