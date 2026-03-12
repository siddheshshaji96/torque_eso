from dataclasses import dataclass, field
from typing import List

from model.locale import Locale
from model.content_block import ContentBlock


@dataclass
class LocaleContent:
    locale: Locale = None
    locale_code: str = ""
    subject: str = ""
    sender: str = ""
    preheader: str = ""
    delivery_id: str = ""
    blocks: List[ContentBlock]= field(default_factory=list) # Only columns with defined target blocks

